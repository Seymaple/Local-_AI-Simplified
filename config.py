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
    supports_tools: bool = True


MODEL_PRESETS: List[ModelPreset] = [
    # Entry / 6 GB VRAM / 8 GB System RAM Laptops
    ModelPreset(
        id="phi4-mini",
        name="Phi-4 Mini (3.8B)",
        ollama_tag="phi4-mini",
        tier="CPU / 8 GB RAM · 4–6 GB VRAM",
        params="3.8B",
        quantization="Q4_K_M (~2.5 GB)",
        vram_estimate_gb=2.5,
        expected_tok_s="50–70+ tok/s (GPU)",
        strengths="Punches way above its weight in math, logic, and structured output; runs even on older 8 GB RAM laptops.",
        supports_tools=True,
    ),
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
        supports_tools=True,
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
        strengths="Ultra-fast, leaves ~2.7 GB VRAM free for context window or lightweight multimodal.",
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
        supports_tools=True,
    ),
    ModelPreset(
        id="qwen3:8b",
        name="Qwen3 8B",
        ollama_tag="qwen3:8b",
        tier="6 GB VRAM",
        params="8.2B",
        quantization="Q4_K_M (~5.2 GB)",
        vram_estimate_gb=5.2,
        expected_tok_s="30–48 tok/s",
        strengths="Strong coding, <think> reasoning, and tool calling; sits near the 6 GB VRAM ceiling.",
        supports_tools=True,
    ),
    # 8 GB VRAM (and 16 GB Unified Memory Laptops)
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
        supports_tools=True,
    ),
    # 12 GB VRAM (e.g., RTX 5070 Ti Laptop / 12 GB Desktops)
    ModelPreset(
        id="gemma4:12b",
        name="Gemma 4 12B (Q4/QAT)",
        ollama_tag="gemma4:12b",
        tier="12 GB VRAM (tight on 8 GB)",
        params="12B",
        quantization="Q4 / QAT (~7.6 GB)",
        vram_estimate_gb=7.6,
        expected_tok_s="35–55 tok/s (12 GB)",
        strengths="Google multimodal model; great for analyzing images, documents, and analytical writing (squeezes onto 8 GB, smooth on 12 GB).",
        supports_tools=True,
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
        strengths="Microsoft 14B powerhouse for reasoning, STEM, and structured logic; fits 12 GB GPUs with room for history.",
        supports_tools=True,
    ),
]


def get_presets_dict():
    return [asdict(p) for p in MODEL_PRESETS]


DEFAULT_OLLAMA_URL = "http://127.0.0.1:11434"
DEFAULT_OPENAI_COMPAT_URL = "http://127.0.0.1:1234/v1"  # LM Studio / llama-server default
