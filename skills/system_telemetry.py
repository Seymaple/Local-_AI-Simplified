"""Skill: Live GPU VRAM & System RAM Telemetry."""

from hardware import get_system_snapshot
from skills import SkillTool

SKILL_META = {
    "id": "telemetry",
    "name": "GPU & System Telemetry",
    "description": "Inspect live RTX 3060 6 GB VRAM usage, temperature, and 64 GB system RAM.",
    "badge": "Hardware",
    "default_enabled": True,
}


def get_gpu_vram_status():
    """Return live NVIDIA GPU VRAM, utilization, temperature, and system RAM."""
    return get_system_snapshot()


def get_laptop_capabilities():
    """Return a capability matrix for a 6 GB VRAM + 64 GB RAM laptop."""
    snap = get_system_snapshot()
    return {
        "hardware": snap,
        "sweet_spot_models": [
            "Qwen3-8B (Q4_K_M, ~5.2 GB VRAM) - 30-48 tok/s",
            "Gemma 3 4B (Q4_K_M, ~3.3 GB VRAM) - 45-65+ tok/s",
            "Phi-4-Mini 3.8B (Q4_K_M, ~2.5 GB VRAM) - 50-70+ tok/s",
        ],
        "what_works_great": [
            "Fast local coding, RAG, and tool-calling agents (3B-9B Q4_K_M)",
            "Whisper speech-to-text (base/small/medium fit easily in 6 GB VRAM)",
            "Blender MCP (uses Python socket + bpy, ~0 extra VRAM for the bridge!)",
            "SD 1.5 / SDXL Turbo with --medvram (1-4s per image, not fast batching)",
        ],
        "what_struggles": [
            "14B-70B LLMs (spill into system RAM -> 2-8 tok/s)",
            "Flux / SDXL full-precision + LLM loaded simultaneously in 6 GB VRAM",
            "Heavy Unreal/Unity editor + local LLM at the same time (VRAM contention)",
        ],
    }


TOOLS = [
    SkillTool(
        name="get_gpu_vram_status",
        description="Get live NVIDIA GPU VRAM usage, GPU utilization %, temperature, and system RAM.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=get_gpu_vram_status,
        skill_id="telemetry",
    ),
    SkillTool(
        name="get_laptop_capabilities",
        description="Summarize what AI workloads run well on this 6 GB VRAM / 64 GB RAM laptop.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=get_laptop_capabilities,
        skill_id="telemetry",
    ),
]
