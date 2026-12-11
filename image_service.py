"""Local Image Generation service supporting ComfyUI (127.0.0.1:8188) and Python Diffusers."""

from datetime import datetime
import importlib.util
from pathlib import Path
import random
import time
from typing import Any, Dict, List, Optional
import httpx

from config import DEFAULT_COMFYUI_URL, IMAGE_MODEL_PRESETS

IMAGES_DIR = (Path(__file__).resolve().parent / "playground" / "images").resolve()
IMAGES_DIR.mkdir(parents=True, exist_ok=True)


async def check_comfyui_status(base_url: str = DEFAULT_COMFYUI_URL) -> Dict[str, Any]:
    """Check if a local ComfyUI server is running on port 8188."""
    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            r = await client.get(f"{base_url.rstrip('/')}/system_stats")
            r.raise_for_status()
            return {"running": True, "url": base_url}
    except Exception as exc:
        return {"running": False, "url": base_url, "error": str(exc)}


def is_diffusers_available() -> bool:
    return (
        importlib.util.find_spec("diffusers") is not None
        and importlib.util.find_spec("torch") is not None
    )


def list_generated_images() -> List[Dict[str, Any]]:
    items = []
    for p in sorted(IMAGES_DIR.glob("*.png"), key=lambda x: x.stat().st_mtime, reverse=True)[:24]:
        items.append({
            "filename": p.name,
            "url": f"/api/image/file/{p.name}",
            "size_kb": round(p.stat().st_size / 1024, 1),
        })
    return items


def _generate_with_diffusers_sync(
    hf_repo: str,
    prompt: str,
    negative_prompt: str,
    width: int,
    height: int,
    steps: int,
    cfg: float,
    seed: int,
) -> Dict[str, Any]:
    import torch
    from diffusers import AutoPipelineForText2Image

    t0 = time.perf_counter()
    device = "cuda" if torch.cuda.is_available() else "cpu"
    dtype = torch.float16 if device == "cuda" else torch.float32

    pipe = AutoPipelineForText2Image.from_pretrained(hf_repo, torch_dtype=dtype)
    if device == "cuda":
        try:
            pipe.enable_model_cpu_offload()
        except Exception:
            pipe = pipe.to("cuda")

    gen = torch.Generator(device=device).manual_seed(seed)
    kwargs: Dict[str, Any] = {
        "prompt": prompt,
        "width": width,
        "height": height,
        "num_inference_steps": steps,
        "guidance_scale": cfg,
        "generator": gen,
    }
    if negative_prompt and cfg > 1.0:
        kwargs["negative_prompt"] = negative_prompt

    img = pipe(**kwargs).images[0]
    fname = f"sail_img_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{seed}.png"
    out_path = IMAGES_DIR / fname
    img.save(out_path)
    elapsed_s = round(time.perf_counter() - t0, 2)
    return {
        "ok": True,
        "filename": fname,
        "url": f"/api/image/file/{fname}",
        "seed": seed,
        "elapsed_s": elapsed_s,
        "backend": f"diffusers ({device})",
    }


async def generate_image(
    model_id: str,
    backend: str,
    prompt: str,
    negative_prompt: str = "",
    width: int = 512,
    height: int = 512,
    steps: int = 4,
    cfg: float = 1.0,
    seed: int = -1,
    comfyui_url: str = DEFAULT_COMFYUI_URL,
) -> Dict[str, Any]:
    import asyncio

    preset = next((p for p in IMAGE_MODEL_PRESETS if p.id == model_id), None)
    if not preset:
        return {"ok": False, "error": f"Unknown image model preset: {model_id}"}

    actual_seed = seed if seed >= 0 else random.randint(1, 2_147_483_647)

    if backend == "comfyui":
        status = await check_comfyui_status(comfyui_url)
        if not status["running"]:
            return {
                "ok": False,
                "error": (
                    f"ComfyUI is not running at {comfyui_url}. "
                    f"Start ComfyUI locally (default port 8188) with {preset.hf_repo} installed.\n"
                    f"Setup: {preset.setup_note}"
                ),
            }
        return {
            "ok": False,
            "error": (
                f"ComfyUI is online at {comfyui_url}! For {preset.name}, load the official workflow JSON from "
                f"{preset.hf_url} inside ComfyUI (or switch backend to Local Diffusers for SDXL Turbo / SD 1.5)."
            ),
        }

    if backend == "diffusers":
        if preset.backend == "comfyui":
            return {
                "ok": False,
                "error": (
                    f"{preset.name} is packaged for ComfyUI ({preset.hf_repo}). "
                    f"Switch Backend to ComfyUI (127.0.0.1:8188), or pick SDXL Turbo / SD 1.5 for direct Python Diffusers."
                ),
            }
        if not is_diffusers_available():
            return {
                "ok": False,
                "error": "Python diffusers + torch are not installed yet. Run: pip install diffusers torch accelerate transformers",
            }
        try:
            return await asyncio.to_thread(
                _generate_with_diffusers_sync,
                preset.hf_repo,
                prompt,
                negative_prompt,
                width,
                height,
                steps,
                cfg,
                actual_seed,
            )
        except Exception as exc:
            return {"ok": False, "error": f"Diffusers generation failed: {exc}"}

    return {"ok": False, "error": f"Unknown image backend: {backend}"}
