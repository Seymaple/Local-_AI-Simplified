"""Configuration and VRAM-tiered model presets for SAIL Local AI Lab."""

from dataclasses import dataclass, asdict
from typing import List


@dataclass(frozen=True)
class ModelPreset:
    id: str
    name: str
    ollama_tag: str
    tier: str
    params: str
    quantization: str
    vram_estimate_gb: float
    expected_tok_s: str
    strengths: str
    quality_score: int
    supports_tools: bool = True
    warning: str = ""


MODEL_PRESETS: List[ModelPreset] = [
    # 24–32 GB VRAM (RTX 4090 / 5090 / High-RAM Workstations)
    ModelPreset(
        id="qwen3:32b",
        name="Qwen3 32B",
        ollama_tag="qwen3:32b",
        tier="24–32 GB VRAM (RTX 4090 / 5090)",
        params="32.8B",
        quantization="Q4_K_M (~20.0 GB)",
        vram_estimate_gb=20.0,
        expected_tok_s="35–60+ tok/s (5090)",
        strengths="Flagship local reasoning, coding, and tool-calling for 24–32 GB GPUs.",
        quality_score=98,
        supports_tools=True,
    ),
    ModelPreset(
        id="qwen2.5-coder:32b",
        name="Qwen 2.5 Coder 32B",
        ollama_tag="qwen2.5-coder:32b",
        tier="24–32 GB VRAM (RTX 4090 / 5090)",
        params="32.8B",
        quantization="Q4_K_M (~20.0 GB)",
        vram_estimate_gb=20.0,
        expected_tok_s="35–60+ tok/s (5090)",
        strengths="Top-tier local software engineering & architecture model for 24–32 GB GPUs.",
        quality_score=96,
        supports_tools=True,
    ),
    # 12 GB VRAM (e.g., RTX 5070 Ti Laptop / 12 GB Desktops)
    ModelPreset(
        id="qwen3:14b",
        name="Qwen3 14B",
        ollama_tag="qwen3:14b",
        tier="12 GB VRAM",
        params="14.8B",
        quantization="Q4_K_M (~9.3 GB)",
        vram_estimate_gb=9.3,
        expected_tok_s="30–48 tok/s (12 GB)",
        strengths="Major step up over 8B in coding, <think> reasoning, and tool-calling; fits 12 GB GPUs.",
        quality_score=90,
        supports_tools=True,
    ),
    ModelPreset(
        id="phi4",
        name="Phi-4 14B",
        ollama_tag="phi4",
        tier="12 GB VRAM",
        params="14B",
        quantization="Q4_K_M (~8.8 GB)",
        vram_estimate_gb=8.8,
        expected_tok_s="28–45 tok/s (12 GB)",
        strengths="Microsoft 14B powerhouse for reasoning, STEM, and structured logic; fits 12 GB GPUs.",
        quality_score=89,
        supports_tools=True,
    ),
    ModelPreset(
        id="qwen2.5-coder:14b",
        name="Qwen 2.5 Coder 14B",
        ollama_tag="qwen2.5-coder:14b",
        tier="12 GB VRAM",
        params="14.8B",
        quantization="Q4_K_M (~9.0 GB)",
        vram_estimate_gb=9.0,
        expected_tok_s="30–48 tok/s (12 GB)",
        strengths="Dedicated coding powerhouse for Python, C++, and Blender bpy scripts on 12 GB GPUs.",
        quality_score=88,
        supports_tools=True,
    ),
    ModelPreset(
        id="deepseek-r1:14b",
        name="DeepSeek-R1 14B",
        ollama_tag="deepseek-r1:14b",
        tier="12 GB VRAM",
        params="14.8B",
        quantization="Q4_K_M (~9.0 GB)",
        vram_estimate_gb=9.0,
        expected_tok_s="28–45 tok/s (12 GB)",
        strengths="High-accuracy step-by-step reasoning model for STEM, math, and proofs.",
        quality_score=87,
        supports_tools=False,
    ),
    ModelPreset(
        id="ministral-3:14b",
        name="Ministral 3 14B",
        ollama_tag="ministral-3:14b",
        tier="12 GB VRAM",
        params="14B",
        quantization="Q4_K_M (~8.2 GB)",
        vram_estimate_gb=8.2,
        expected_tok_s="30–48 tok/s (12 GB)",
        strengths="Great for agentic workflows, coding assistance, and complex multi-step instructions.",
        quality_score=86,
        supports_tools=True,
    ),
    ModelPreset(
        id="gemma4:12b",
        name="Gemma 4 12B (Q4/QAT)",
        ollama_tag="gemma4:12b",
        tier="12 GB VRAM (tight on 8 GB)",
        params="12B",
        quantization="Q4 / QAT (~7.6 GB)",
        vram_estimate_gb=7.6,
        expected_tok_s="35–55 tok/s (12 GB)",
        strengths="Google multimodal model for images, documents, and analytical writing (squeezes onto 8 GB, smooth on 12 GB).",
        quality_score=84,
        supports_tools=True,
    ),
    # 8 GB VRAM (and 16 GB Unified Memory Laptops)
    ModelPreset(
        id="llama3.2-vision:11b",
        name="Llama 3.2 Vision 11B",
        ollama_tag="llama3.2-vision:11b",
        tier="8–12 GB VRAM",
        params="11B",
        quantization="Q4_K_M (~7.8 GB)",
        vram_estimate_gb=7.8,
        expected_tok_s="30–45 tok/s (12 GB)",
        strengths="Dedicated image, chart, and screenshot reader (tight on 8 GB, comfortable on 12 GB).",
        quality_score=80,
        supports_tools=False,
    ),
    ModelPreset(
        id="mistral-nemo",
        name="Mistral Nemo 12B",
        ollama_tag="mistral-nemo",
        tier="8–12 GB VRAM",
        params="12.2B",
        quantization="Q4_K_M (~7.1 GB)",
        vram_estimate_gb=7.1,
        expected_tok_s="35–50 tok/s (12 GB)",
        strengths="Large context window and strong document/writing performance (tight on 8 GB, smooth on 12 GB).",
        quality_score=79,
        supports_tools=True,
    ),
    ModelPreset(
        id="qwen3.5:9b",
        name="Qwen3.5 9B",
        ollama_tag="qwen3.5:9b",
        tier="8 GB VRAM / 16 GB Unified",
        params="9B",
        quantization="Q4_K_M (~6.6 GB)",
        vram_estimate_gb=6.6,
        expected_tok_s="35–55 tok/s (8 GB+)",
        strengths="Best all-around daily driver for 8 GB cards: native vision (image/video), strong tool-calling, hybrid attention.",
        quality_score=78,
        supports_tools=True,
    ),
    ModelPreset(
        id="ministral-3:8b",
        name="Ministral 3 8B",
        ollama_tag="ministral-3:8b",
        tier="8 GB VRAM / 16 GB Unified",
        params="8B",
        quantization="Q4_K_M (~6.0 GB)",
        vram_estimate_gb=6.0,
        expected_tok_s="40–60 tok/s (8 GB+)",
        strengths="Fast, punchy Mistral model with built-in vision and great instruction-following for agents.",
        quality_score=74,
        supports_tools=True,
    ),
    # 6 GB VRAM Tier
    ModelPreset(
        id="qwen3:8b",
        name="Qwen3 8B",
        ollama_tag="qwen3:8b",
        tier="6 GB VRAM",
        params="8.2B",
        quantization="Q4_K_M (~5.2 GB)",
        vram_estimate_gb=5.2,
        expected_tok_s="30–48 tok/s",
        strengths="Best overall model that fits in 6 GB VRAM: strong coding, <think> reasoning, and tool calling.",
        quality_score=72,
        supports_tools=True,
    ),
    ModelPreset(
        id="deepseek-r1:8b",
        name="DeepSeek-R1 8B",
        ollama_tag="deepseek-r1:8b",
        tier="6 GB VRAM",
        params="8B",
        quantization="Q4_K_M (~5.2 GB)",
        vram_estimate_gb=5.2,
        expected_tok_s="30–48 tok/s",
        strengths="Step-by-step reasoning (<think>) specialist; great for comparing reasoning against Qwen3 8B.",
        quality_score=70,
        supports_tools=False,
    ),
    ModelPreset(
        id="qwen2.5-coder:7b",
        name="Qwen 2.5 Coder 7B",
        ollama_tag="qwen2.5-coder:7b",
        tier="6 GB VRAM",
        params="7.6B",
        quantization="Q4_K_M (~4.7 GB)",
        vram_estimate_gb=4.7,
        expected_tok_s="35–55 tok/s",
        strengths="Dedicated coding specialist that fits 100% in 6 GB VRAM.",
        quality_score=68,
        supports_tools=True,
    ),
    ModelPreset(
        id="llama3.1:8b",
        name="Llama 3.1 8B",
        ollama_tag="llama3.1:8b",
        tier="6 GB VRAM",
        params="8B",
        quantization="Q4_K_M (~4.9 GB)",
        vram_estimate_gb=4.9,
        expected_tok_s="32–50 tok/s",
        strengths="Steady, well-tested 8B general-purpose model with reliable tool-calling.",
        quality_score=66,
        supports_tools=True,
    ),
    # Entry / 6 GB VRAM / 8 GB System RAM Laptops
    ModelPreset(
        id="qwen3.5:4b",
        name="Qwen3.5 4B",
        ollama_tag="qwen3.5:4b",
        tier="CPU / 8 GB RAM · 4–6 GB VRAM",
        params="4B",
        quantization="Q4_K_M (~3.4 GB)",
        vram_estimate_gb=3.4,
        expected_tok_s="45–65+ tok/s (GPU)",
        strengths="Native vision + long context in a tiny file; great for older 8 GB RAM laptops or 4–6 GB GPUs.",
        quality_score=58,
        supports_tools=True,
    ),
    ModelPreset(
        id="qwen3-4b-thinking-heretic",
        name="Qwen3 4B Thinking (Heretic / Abliterated)",
        ollama_tag="hf.co/mradermacher/Qwen3-4B-Thinking-2507-heretic-GGUF:Q4_K_M",
        tier="CPU / 8 GB RAM · 4–6 GB VRAM",
        params="4B",
        quantization="Q4_K_M GGUF (~2.6 GB)",
        vram_estimate_gb=2.8,
        expected_tok_s="45–65+ tok/s (GPU)",
        strengths="Abliterated Qwen3-4B-Thinking-2507 (GGUF conversion of heretic-org/Qwen3-4B-Thinking-2507-heretic). Pure .gguf tensor format (no executable pickle/Python files).",
        quality_score=56,
        supports_tools=True,
        warning="⚠ ABLITERATED MODEL: Safety/refusal guardrails were mathematically removed via Heretic. Can produce unfiltered or sensitive outputs—use responsibly for local testing/research only.",
    ),
    ModelPreset(
        id="gemma3:4b",
        name="Gemma 3 4B",
        ollama_tag="gemma3:4b",
        tier="6 GB VRAM",
        params="4.3B",
        quantization="Q4_K_M (~3.3 GB)",
        vram_estimate_gb=3.3,
        expected_tok_s="45–65+ tok/s",
        strengths="Ultra-fast 4B model leaving ~2.7 GB VRAM headroom.",
        quality_score=55,
        supports_tools=False,
    ),
    ModelPreset(
        id="phi4-mini",
        name="Phi-4 Mini (3.8B)",
        ollama_tag="phi4-mini",
        tier="CPU / 8 GB RAM · 4–6 GB VRAM",
        params="3.8B",
        quantization="Q4_K_M (~2.5 GB)",
        vram_estimate_gb=2.5,
        expected_tok_s="50–70+ tok/s (GPU)",
        strengths="Tiny footprint for older 8 GB RAM / CPU-only laptops; solid math & logic for its size (lighter than 8B models).",
        quality_score=50,
        supports_tools=True,
    ),
    ModelPreset(
        id="llama3.2:3b",
        name="Llama 3.2 3B",
        ollama_tag="llama3.2:3b",
        tier="CPU / 8 GB RAM",
        params="3.2B",
        quantization="Q4_K_M (~2.0 GB)",
        vram_estimate_gb=2.0,
        expected_tok_s="60+ tok/s (GPU)",
        strengths="Meta lightweight 3B model; reliable general chat on CPU-only or 8 GB RAM laptops.",
        quality_score=45,
        supports_tools=True,
    ),
    ModelPreset(
        id="qwen3:1.7b",
        name="Qwen3 1.7B",
        ollama_tag="qwen3:1.7b",
        tier="CPU / 8 GB RAM",
        params="1.7B",
        quantization="Q4_K_M (~1.4 GB)",
        vram_estimate_gb=1.4,
        expected_tok_s="70+ tok/s (GPU)",
        strengths="Ultra-fast on CPU when 4B feels sluggish; great for quick drafting and summaries.",
        quality_score=35,
        supports_tools=True,
    ),
]


def get_presets_dict():
    return [asdict(p) for p in MODEL_PRESETS]


DEFAULT_OLLAMA_URL = "http://127.0.0.1:11434"
DEFAULT_OPENAI_COMPAT_URL = "http://127.0.0.1:1234/v1"  # LM Studio / llama-server default
DEFAULT_COMFYUI_URL = "http://127.0.0.1:8188"


@dataclass(frozen=True)
class ImageModelPreset:
    id: str
    name: str
    hf_repo: str
    hf_url: str
    backend: str  # "comfyui" | "diffusers" | "both"
    tier: str
    size_estimate: str
    vram_estimate_gb: float
    default_steps: int
    default_cfg: float
    strengths: str
    setup_note: str = ""
    license_note: str = ""


IMAGE_MODEL_PRESETS: List[ImageModelPreset] = [
    ImageModelPreset(
        id="ideogram-4.6-dev-comfy",
        name="Ideogram 4.6 Dev (ComfyUI)",
        hf_repo="ideogram-ai/Ideogram-4.6-dev-Comfy",
        hf_url="https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy",
        backend="comfyui",
        tier="12–24+ GB VRAM (ComfyUI)",
        size_estimate="int8: ~17.6 GB (8.93 + 8.71 GB) · bf16: ~33.6 GB",
        vram_estimate_gb=12.0,
        default_steps=28,
        default_cfg=3.5,
        strengths="Top-tier typography, poster/graphic layout, photorealism, and image editing using Qwen3-VL 8B text encoder + Flux2 VAE.",
        setup_note="Place diffusion_models/ideogram_4.6_int8_convrot.safetensors, text_encoders/qwen3vl_8b_int8_convrot.safetensors, and vae/flux2-vae.safetensors in ComfyUI/models/.",
        license_note="Non-Commercial License (LICENSE-IDEOGRAM-4-6-NON-COMMERCIAL)",
    ),
    ImageModelPreset(
        id="sdxl-turbo",
        name="SDXL Turbo (Fast 1–4 Steps)",
        hf_repo="stabilityai/sdxl-turbo",
        hf_url="https://huggingface.co/stabilityai/sdxl-turbo",
        backend="both",
        tier="6+ GB VRAM",
        size_estimate="~5.0 GB (fp16)",
        vram_estimate_gb=5.2,
        default_steps=4,
        default_cfg=1.0,
        strengths="Ultra-fast 1–4 step generation (~2–4s/image on RTX 3060 6 GB once Ollama is unloaded).",
        setup_note="Works in ComfyUI or directly via Python diffusers (pip install diffusers torch accelerate).",
    ),
    ImageModelPreset(
        id="sd-1.5",
        name="Stable Diffusion 1.5",
        hf_repo="stable-diffusion-v1-5/stable-diffusion-v1-5",
        hf_url="https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5",
        backend="both",
        tier="4–6 GB VRAM",
        size_estimate="~2.1–4.0 GB",
        vram_estimate_gb=3.5,
        default_steps=25,
        default_cfg=7.0,
        strengths="Lightest classic model with huge LoRA/ControlNet ecosystem; fits easily on 4–6 GB laptops.",
        setup_note="Works in ComfyUI or Python diffusers.",
    ),
    ImageModelPreset(
        id="flux-schnell",
        name="FLUX.1 Schnell (4-Step)",
        hf_repo="black-forest-labs/FLUX.1-schnell",
        hf_url="https://huggingface.co/black-forest-labs/FLUX.1-schnell",
        backend="comfyui",
        tier="8–12+ GB VRAM (GGUF/NF4)",
        size_estimate="~6.8 GB (Q4/NF4) · ~23 GB (bf16)",
        vram_estimate_gb=8.0,
        default_steps=4,
        default_cfg=1.0,
        strengths="Sharp 4-step photorealism and strong prompt adherence; Apache 2.0 license.",
        setup_note="Recommended via ComfyUI with NF4/GGUF quantized weights on 8–12 GB GPUs.",
    ),
    ImageModelPreset(
        id="sd-3.5-medium",
        name="Stable Diffusion 3.5 Medium",
        hf_repo="stabilityai/stable-diffusion-3.5-medium",
        hf_url="https://huggingface.co/stabilityai/stable-diffusion-3.5-medium",
        backend="both",
        tier="8–12 GB VRAM",
        size_estimate="~5.5–7.5 GB",
        vram_estimate_gb=8.0,
        default_steps=28,
        default_cfg=4.5,
        strengths="Balanced 2.5B MMDiT model with clean text rendering and diverse artistic styles.",
        setup_note="Works in ComfyUI or Python diffusers.",
    ),
]


def get_image_presets_dict():
    return [asdict(p) for p in IMAGE_MODEL_PRESETS]
