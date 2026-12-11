"""Local Image Generation service supporting ComfyUI (127.0.0.1:8188) and Python Diffusers."""

import asyncio
from datetime import datetime
import importlib.util
from pathlib import Path
import random
import sys
import time
from typing import Any, AsyncGenerator, Dict, List
import httpx

from config import DEFAULT_COMFYUI_URL, IMAGE_MODEL_PRESETS
from hardware import get_gpu_stats

IMAGES_DIR = (Path(__file__).resolve().parent / "playground" / "images").resolve()
COMFY_MODELS_DIR = (Path(__file__).resolve().parent / "playground" / "comfy_models").resolve()
IMAGES_DIR.mkdir(parents=True, exist_ok=True)


def is_hf_model_cached(hf_repo: str) -> bool:
    """Check if a Hugging Face model repo has already been downloaded locally."""
    cache_dir = Path.home() / ".cache" / "huggingface" / "hub" / f"models--{hf_repo.replace('/', '--')}"
    if cache_dir.exists() and any((cache_dir / "snapshots").glob("*")) if (cache_dir / "snapshots").exists() else False:
        return True
    # Also check ./playground/comfy_models for ComfyUI downloads
    comfy_sub = COMFY_MODELS_DIR / hf_repo.split("/")[-1]
    if comfy_sub.exists() and any(comfy_sub.rglob("*.safetensors")):
        return True
    return False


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


async def stream_install_diffusers_engine() -> AsyncGenerator[Dict[str, Any], None]:
    """Install PyTorch (CUDA on NVIDIA Windows, standard on Mac/CPU) + diffusers/transformers/accelerate."""
    gpu = get_gpu_stats()
    use_cuda = sys.platform == "win32" and gpu.get("available", False)

    steps = []
    if use_cuda:
        steps.append((
            "Installing PyTorch (CUDA 12.4 for NVIDIA GPU)...",
            [sys.executable, "-m", "pip", "install", "torch", "--index-url", "https://download.pytorch.org/whl/cu124"],
        ))
    else:
        steps.append((
            "Installing PyTorch...",
            [sys.executable, "-m", "pip", "install", "torch"],
        ))
    steps.append((
        "Installing diffusers, transformers, accelerate...",
        [sys.executable, "-m", "pip", "install", "diffusers", "transformers", "accelerate"],
    ))

    for label, cmd in steps:
        yield {"status": label}
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
        assert proc.stdout is not None
        async for raw_line in proc.stdout:
            line = raw_line.decode(errors="replace").strip()
            if line:
                yield {"status": line[:140]}
        rc = await proc.wait()
        if rc != 0:
            yield {"error": f"Install failed (exit {rc}) during: {label}"}
            return

    yield {"done": True, "status": "✓ Local Diffusers engine installed and ready!"}


def _download_model_sync(model_id: str) -> Dict[str, Any]:
    from huggingface_hub import snapshot_download

    preset = next((p for p in IMAGE_MODEL_PRESETS if p.id == model_id), None)
    if not preset:
        return {"ok": False, "error": f"Unknown image model: {model_id}"}

    if preset.id == "ideogram-4.6-dev-comfy":
        out_dir = COMFY_MODELS_DIR / preset.hf_repo.split("/")[-1]
        out_dir.mkdir(parents=True, exist_ok=True)
        snapshot_download(
            repo_id=preset.hf_repo,
            local_dir=str(out_dir),
            allow_patterns=[
                "diffusion_models/*int8*",
                "text_encoders/*int8*",
                "vae/*",
                "README.md",
            ],
        )
        return {"ok": True, "model_id": model_id, "path": str(out_dir)}

    path = snapshot_download(
        repo_id=preset.hf_repo,
        ignore_patterns=["*.ckpt", "*.bin", "*.onnx", "*.onnx_data", "flax_model*", "tf_model*"],
    )
    return {"ok": True, "model_id": model_id, "path": path}


async def download_image_model(model_id: str) -> Dict[str, Any]:
    try:
        return await asyncio.to_thread(_download_model_sync, model_id)
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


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
    device = "cuda" if torch.cuda.is_available() else ("mps" if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available() else "cpu")
    dtype = torch.float16 if device in ("cuda", "mps") else torch.float32

    pipe = AutoPipelineForText2Image.from_pretrained(hf_repo, torch_dtype=dtype)
    if device == "cuda":
        try:
            pipe.enable_model_cpu_offload()
        except Exception:
            pipe = pipe.to("cuda")
    elif device == "mps":
        pipe = pipe.to("mps")

    gen = torch.Generator(device=device if device != "mps" else "cpu").manual_seed(seed)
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
                    f"Start ComfyUI locally (port 8188) for {preset.name}, OR pick SDXL Turbo / SD 1.5 with Local Diffusers (Python)."
                ),
            }
        return {
            "ok": False,
            "error": (
                f"ComfyUI is online at {comfyui_url}! Load the workflow for {preset.name} from {preset.hf_url} inside ComfyUI "
                "(or use Local Diffusers for SDXL Turbo / SD 1.5 directly here)."
            ),
        }

    if backend == "diffusers":
        if preset.backend == "comfyui":
            return {
                "ok": False,
                "error": (
                    f"{preset.name} is packaged for ComfyUI ({preset.hf_repo}). "
                    "Switch to SDXL Turbo or Stable Diffusion 1.5 for direct in-page Local Diffusers generation."
                ),
            }
        if not is_diffusers_available():
            return {
                "ok": False,
                "error": "Local Diffusers engine is not installed yet — click '↓ INSTALL IMAGE ENGINE' in the banner above!",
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
