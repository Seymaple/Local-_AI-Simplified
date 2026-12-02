# Local AI - Simplified

A lightweight, one-stop local AI workbench, Web UI, offline **Whisper AI** note-taker, and modular **Skills** runner for Windows laptops & desktops. Automatically detects your GPU VRAM and System RAM and flags which models are **Recommended**, **Borderline**, or **Not Recommended** for your hardware.

## Features
- **One-Click Windows Launcher:** Double-click `Launch SAIL Lab.bat` to auto-install dependencies (`.venv`), install/start **Ollama**, and open `http://127.0.0.1:8000`.
- **In-UI Model Downloads:** Select any un-downloaded preset in the dropdown (or in `03 CAPABILITY MATRIX`) and click **`↓ DOWNLOAD MODEL`** with live progress.
- **Hardware-Aware Model Tiers:**
  - **CPU / 8 GB RAM & 4–6 GB VRAM:** `phi4-mini` (3.8B), `qwen3.5:4b`, `gemma3:4b`, `qwen2.5-coder:7b`, `qwen3:8b`
  - **8 GB VRAM / 16 GB Unified:** `qwen3.5:9b`, `ministral-3:8b`
  - **12 GB VRAM (e.g. RTX 5070 Ti):** `gemma4:12b`, `ministral-3:14b`, `phi4` (14B)
- **Offline Whisper AI & Document Export (`04 WHISPER & NOTES`):** Record from mic or upload audio (`.wav`, `.mp3`, `.m4a`, `.webm`), summarize with your local LLM, and export untouched transcripts or structured notes as `.docx`, `.md`, or `.txt`.
- **Default Modular Skills (`skills/`):**
  - `telemetry`: Live GPU VRAM, temperature, and RAM stats (`nvidia-smi` + Windows RAM)
  - `sandbox`: Isolated Python snippet runner
  - `coding`: Safe file read/write inside `./playground/`
  - `blender_3d`: Blender `bpy` script saving & MCP socket check (`localhost:9876`)
  - `notes_export`: Markdown notes & `.docx` export
- **Context Room & Chat History:** Saved locally in your browser (`localStorage`) so your personal notes and chat history never leave your machine.

## Quick Start (Windows)
1. Clone or download this repository.
2. Double-click **`Launch SAIL Lab.bat`**.
3. Wait for first-time setup (`.venv` + Ollama) to finish, then pull a **Recommended** model for your hardware right from the UI.
