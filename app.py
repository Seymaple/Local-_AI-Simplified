"""SAIL Local AI Lab — FastAPI backend & Web UI server."""

import asyncio
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import FileResponse, Response, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from config import DEFAULT_COMFYUI_URL, DEFAULT_OLLAMA_URL, DEFAULT_OPENAI_COMPAT_URL, get_image_presets_dict, get_presets_dict
from doc_utils import extract_text_from_upload, select_relevant_chunks
from hardware import get_system_snapshot
from image_service import (
    IMAGES_DIR,
    check_comfyui_status,
    download_image_model,
    generate_image,
    is_diffusers_available,
    is_hf_model_cached,
    list_generated_images,
    stream_install_diffusers_engine,
)
from llm_client import check_ollama_status, check_openai_compat_status, stream_chat
from skills import INSTALLED_DIR, execute_tool, list_skills
from skills.notes_export import create_docx_bytes
from skills_catalog import SKILL_CATALOG
from whisper_service import transcribe_audio_bytes

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="SAIL Local AI Lab", version="1.0.0")
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


class ChatRequest(BaseModel):
    backend: str = "demo"  # "ollama" | "openai_compat" | "demo"
    model: str = "qwen3:8b"
    base_url: Optional[str] = None
    messages: List[Dict[str, Any]]
    enabled_skills: List[str] = ["telemetry", "sandbox", "coding", "blender_3d", "notes_export"]
    temperature: float = 0.6
    context_room: Optional[str] = None
    think: bool = True
    attached_docs: List[Dict[str, str]] = []


class SkillTestRequest(BaseModel):
    tool_name: str
    arguments: Dict[str, Any] = {}


class BenchmarkRequest(BaseModel):
    backend: str = "demo"
    model: str = "qwen3:8b"
    base_url: Optional[str] = None


BENCHMARK_SUITES = [
    {
        "id": "coding",
        "title": "Python Coding",
        "prompt": "Write a concise Python function `merge_intervals(intervals)` with type hints and a 1-line docstring.",
        "skills": [],
    },
    {
        "id": "reasoning",
        "title": "Reasoning & Math",
        "prompt": "A 6 GB GPU holds a 4.8 GB Q4_K_M model plus 0.4 GB KV cache. How many MB of VRAM remain free? Show 2 short steps.",
        "skills": [],
    },
    {
        "id": "tool_use",
        "title": "Skill / Tool Calling",
        "prompt": "Check my live GPU VRAM status using your tool and report the free VRAM in MB.",
        "skills": ["telemetry"],
    },
]


@app.get("/")
async def index():
    return FileResponse(str(STATIC_DIR / "index.html"))


@app.get("/api/hardware")
async def api_hardware():
    return get_system_snapshot()


@app.get("/api/status")
async def api_status(
    ollama_url: str = DEFAULT_OLLAMA_URL,
    openai_url: str = DEFAULT_OPENAI_COMPAT_URL,
):
    ollama = await check_ollama_status(ollama_url)
    openai_compat = await check_openai_compat_status(openai_url)
    return {
        "hardware": get_system_snapshot(),
        "backends": {
            "ollama": ollama,
            "openai_compat": openai_compat,
        },
        "presets": get_presets_dict(),
        "skills": list_skills(),
    }


@app.post("/api/ollama/start")
async def api_ollama_start():
    status = await check_ollama_status(DEFAULT_OLLAMA_URL)
    if status.get("running"):
        return {"started": True, "status": status}

    ollama_exe = shutil.which("ollama")
    if not ollama_exe:
        if sys.platform == "darwin":
            for cand in ("/opt/homebrew/bin/ollama", "/usr/local/bin/ollama", "/Applications/Ollama.app/Contents/MacOS/Ollama"):
                if Path(cand).exists():
                    ollama_exe = cand
                    break
        else:
            candidate = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe"
            if candidate.exists():
                ollama_exe = str(candidate)

    if not ollama_exe:
        return {"started": False, "error": "ollama executable not found."}

    if sys.platform == "win32":
        creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) | getattr(subprocess, "DETACHED_PROCESS", 0)
        subprocess.Popen(
            [ollama_exe, "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creation_flags,
        )
    else:
        subprocess.Popen(
            [ollama_exe, "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )

    for _ in range(10):
        await asyncio.sleep(0.5)
        status = await check_ollama_status(DEFAULT_OLLAMA_URL)
        if status.get("running"):
            return {"started": True, "status": status}

    return {"started": False, "error": "Launched ollama serve, but it did not respond on 127.0.0.1:11434 yet.", "status": status}


class UnloadModelRequest(BaseModel):
    model: str


@app.post("/api/ollama/pull")
async def api_ollama_pull(req: UnloadModelRequest):
    """Stream model pull progress from Ollama's /api/pull endpoint."""
    import httpx

    async def pull_gen():
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(None, connect=10.0)) as client:
                async with client.stream(
                    "POST",
                    f"{DEFAULT_OLLAMA_URL}/api/pull",
                    json={"name": req.model, "stream": True},
                ) as resp:
                    if resp.status_code >= 400:
                        body = await resp.aread()
                        yield f"data: {json.dumps({'error': body.decode(errors='replace')})}\n\n"
                        return
                    async for line in resp.aiter_lines():
                        if line.strip():
                            yield f"data: {line}\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'error': str(exc)})}\n\n"

    return StreamingResponse(pull_gen(), media_type="text/event-stream")


@app.post("/api/ollama/unload")
async def api_ollama_unload(req: UnloadModelRequest):
    """Unload a model from VRAM while keeping Ollama running."""
    import httpx

    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            await client.post(
                f"{DEFAULT_OLLAMA_URL}/api/generate",
                json={"model": req.model, "keep_alive": 0},
            )
        return {"unloaded": True, "model": req.model}
    except Exception as exc:
        return {"unloaded": False, "error": str(exc)}


@app.post("/api/ollama/stop")
async def api_ollama_stop():
    """Stop Ollama server processes to free all VRAM/Unified Memory."""
    if sys.platform == "win32":
        for proc_name in ("ollama_llama_server.exe", "ollama.exe", "ollama app.exe"):
            subprocess.run(
                ["taskkill", "/IM", proc_name, "/F"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
    else:
        subprocess.run(["pkill", "-f", "ollama"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    await asyncio.sleep(0.4)
    status = await check_ollama_status(DEFAULT_OLLAMA_URL)
    return {"stopped": not status.get("running", False), "status": status}


class SkillInstallRequest(BaseModel):
    skill_id: str


@app.get("/api/skills/catalog")
async def api_skills_catalog():
    installed_ids = {s["id"] for s in list_skills()}
    items = []
    for entry in SKILL_CATALOG:
        items.append({
            "id": entry["id"],
            "name": entry["name"],
            "badge": entry["badge"],
            "min_vram_gb": entry["min_vram_gb"],
            "recommended_models": entry["recommended_models"],
            "description": entry["description"],
            "installed": entry["id"] in installed_ids,
        })
    return {"catalog": items}


@app.post("/api/skills/install")
async def api_skills_install(req: SkillInstallRequest):
    entry = next((e for e in SKILL_CATALOG if e["id"] == req.skill_id), None)
    if not entry:
        return {"ok": False, "error": f"Unknown catalog skill: {req.skill_id}"}
    target = INSTALLED_DIR / f"{entry['id']}.py"
    target.write_text(entry["code"], encoding="utf-8")
    return {"ok": True, "installed": entry["id"], "skills": list_skills()}


@app.post("/api/skills/uninstall")
async def api_skills_uninstall(req: SkillInstallRequest):
    target = INSTALLED_DIR / f"{req.skill_id}.py"
    if target.exists():
        target.unlink()
    return {"ok": True, "uninstalled": req.skill_id, "skills": list_skills()}


class ExportRequest(BaseModel):
    title: str = "SAIL Local AI Notes"
    content: str
    fmt: str = "docx"


@app.post("/api/transcribe")
async def api_transcribe(
    file: UploadFile = File(...),
    model_size: str = Form("base"),
    device: str = Form("cpu"),
):
    audio_bytes = await file.read()
    try:
        result = await asyncio.to_thread(transcribe_audio_bytes, audio_bytes, model_size, device)
        return {"ok": True, **result}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


@app.post("/api/export")
async def api_export(req: ExportRequest):
    fmt = req.fmt.lower().lstrip(".")
    safe_title = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in req.title).strip("_") or "sail_notes"
    if fmt == "docx":
        data = create_docx_bytes(req.title, req.content)
        media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    elif fmt == "md":
        data = req.content.encode("utf-8")
        media_type = "text/markdown; charset=utf-8"
    else:
        fmt = "txt"
        data = req.content.encode("utf-8")
        media_type = "text/plain; charset=utf-8"

    return Response(
        content=data,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{safe_title}.{fmt}"'},
    )


@app.post("/api/ollama/delete")
async def api_ollama_delete(req: UnloadModelRequest):
    """Delete an installed Ollama model to free disk space."""
    import httpx

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            resp = await client.request(
                "DELETE",
                f"{DEFAULT_OLLAMA_URL}/api/delete",
                json={"name": req.model},
            )
            if resp.status_code >= 400:
                return {"ok": False, "error": resp.text}
        return {"ok": True, "deleted": req.model}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


@app.post("/api/doc/extract")
async def api_doc_extract(file: UploadFile = File(...)):
    """Extract plain text from uploaded .pdf, .docx, .txt, .md, .csv files."""
    data = await file.read()
    try:
        text = await asyncio.to_thread(extract_text_from_upload, file.filename or "document.txt", data)
        return {"ok": True, "filename": file.filename, "text": text, "chars": len(text)}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


class ImageGenerateRequest(BaseModel):
    model_id: str = "ideogram-4.6-dev-comfy"
    backend: str = "comfyui"  # "comfyui" | "diffusers"
    prompt: str
    negative_prompt: str = ""
    width: int = 1024
    height: int = 1024
    steps: int = 28
    cfg: float = 3.5
    seed: int = -1
    unload_ollama: bool = True
    active_ollama_model: Optional[str] = None
    comfyui_url: str = DEFAULT_COMFYUI_URL


class ImageDownloadRequest(BaseModel):
    model_id: str


@app.get("/api/image/status")
async def api_image_status(comfyui_url: str = DEFAULT_COMFYUI_URL):
    comfy = await check_comfyui_status(comfyui_url)
    presets = []
    for p in get_image_presets_dict():
        p["downloaded"] = is_hf_model_cached(p["hf_repo"])
        presets.append(p)
    return {
        "comfyui": comfy,
        "diffusers_available": is_diffusers_available(),
        "presets": presets,
        "gallery": list_generated_images(),
    }


@app.post("/api/image/install-engine")
async def api_image_install_engine():
    async def gen():
        async for ev in stream_install_diffusers_engine():
            yield f"data: {json.dumps(ev)}\n\n"
    return StreamingResponse(gen(), media_type="text/event-stream")


@app.post("/api/image/download")
async def api_image_download(req: ImageDownloadRequest):
    return await download_image_model(req.model_id)


@app.post("/api/image/generate")
async def api_image_generate(req: ImageGenerateRequest):
    if req.unload_ollama and req.active_ollama_model:
        try:
            import httpx

            async with httpx.AsyncClient(timeout=3.0) as client:
                await client.post(
                    f"{DEFAULT_OLLAMA_URL}/api/generate",
                    json={"model": req.active_ollama_model, "keep_alive": 0},
                )
        except Exception:
            pass

    return await generate_image(
        model_id=req.model_id,
        backend=req.backend,
        prompt=req.prompt,
        negative_prompt=req.negative_prompt,
        width=req.width,
        height=req.height,
        steps=req.steps,
        cfg=req.cfg,
        seed=req.seed,
        comfyui_url=req.comfyui_url,
    )


@app.get("/api/image/file/{filename}")
async def api_image_file(filename: str):
    safe = Path(filename).name
    target = (IMAGES_DIR / safe).resolve()
    if target.parent != IMAGES_DIR or not target.exists():
        return Response(status_code=404)
    return FileResponse(str(target), media_type="image/png")


@app.post("/api/skill/test")
async def api_skill_test(req: SkillTestRequest):
    result = execute_tool(req.tool_name, req.arguments)
    return {"tool": req.tool_name, "result": json.loads(result)}


@app.post("/api/chat")
async def api_chat(req: ChatRequest):
    snap = get_system_snapshot()
    gpu = snap.get("gpu", {})
    ram = snap.get("ram", {})
    hw_desc = (
        f"{gpu.get('name', 'GPU')} ({round(gpu.get('vram_total_mb', 0) / 1024, 1)} GB VRAM)"
        if gpu.get("available")
        else "CPU / Integrated Graphics"
    )
    ram_desc = f"{ram.get('total_gb', '?')} GB RAM"
    system_prompt = (
        f"You are SAIL Local AI, a helpful local assistant running on a machine with "
        f"{hw_desc} and {ram_desc}. Be concise, practical, and accurate. "
        "When tools/skills are available and relevant, ALWAYS invoke the tool call directly rather than only printing code blocks or guessing."
    )
    if req.context_room and req.context_room.strip():
        system_prompt += f"\n\n[Shared Context Room — User Background & Notes]\n{req.context_room.strip()}"

    if req.attached_docs:
        last_user = ""
        for m in reversed(req.messages):
            if m.get("role") == "user":
                last_user = m.get("content", "")
                break
        per_doc_budget = max(2500, 7500 // len(req.attached_docs))
        doc_sections = []
        for d in req.attached_docs:
            fname = d.get("filename", "Document")
            txt = d.get("text", "")
            if txt.strip():
                excerpt = select_relevant_chunks(txt, last_user, max_chars=per_doc_budget)
                doc_sections.append(f"### File: {fname}\n{excerpt}")
        if doc_sections:
            system_prompt += "\n\n[Attached Local Documents — Relevant Excerpts]\n" + "\n\n".join(doc_sections)

    messages = [{"role": "system", "content": system_prompt}] + req.messages

    async def event_generator():
        try:
            async for ev in stream_chat(
                backend=req.backend,
                model=req.model,
                messages=messages,
                enabled_skills=req.enabled_skills,
                base_url=req.base_url,
                temperature=req.temperature,
                think=req.think,
            ):
                yield f"data: {json.dumps(ev)}\n\n"
        except Exception as exc:
            yield f"data: {json.dumps({'type': 'error', 'error': f'Server stream error: {exc}'})}\n\n"
        yield "data: {\"type\": \"done\"}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@app.post("/api/benchmark")
async def api_benchmark(req: BenchmarkRequest):
    results = []
    vram_before = get_system_snapshot().get("gpu", {}).get("vram_used_mb")

    for suite in BENCHMARK_SUITES:
        metrics: Dict[str, Any] = {}
        tool_calls_used: List[str] = []
        output_preview = ""
        error_msg = None

        async for ev in stream_chat(
            backend=req.backend,
            model=req.model,
            messages=[{"role": "user", "content": suite["prompt"]}],
            enabled_skills=suite["skills"],
            base_url=req.base_url,
            temperature=0.2,
        ):
            if ev["type"] == "token":
                output_preview += ev["content"]
            elif ev["type"] == "tool_call":
                tool_calls_used.append(ev["name"])
            elif ev["type"] == "metrics":
                metrics = ev
            elif ev["type"] == "error":
                error_msg = ev["error"]

        results.append(
            {
                "id": suite["id"],
                "title": suite["title"],
                "ttft_ms": metrics.get("ttft_ms"),
                "tok_s": metrics.get("tok_s"),
                "tokens": metrics.get("tokens"),
                "elapsed_s": metrics.get("elapsed_s"),
                "tool_calls": tool_calls_used,
                "preview": output_preview[:240].strip(),
                "error": error_msg,
            }
        )

    vram_after = get_system_snapshot().get("gpu", {}).get("vram_used_mb")
    return {
        "backend": req.backend,
        "model": req.model,
        "vram_before_mb": vram_before,
        "vram_after_mb": vram_after,
        "results": results,
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=False)
