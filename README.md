# Local AI - Simplified (SAIL Local AI Lab)

**SAIL — Share AI Integration and Learning.**  
*Built in collaboration with Gemini & Antigravity.*

An all-in-one, beginner-friendly interface for running and interacting with AI locally on **Windows** and **macOS (Apple Silicon & Intel)** laptops and desktops. It automatically detects your **GPU VRAM / Unified Memory** and **System RAM**, recommends which local models will run smoothly on your machine (flagging **Recommended**, **Ultra-Fast But Limited**, **Borderline**, or **Not Recommended**), lets you download models right from the browser, and includes offline **Whisper AI** transcription, document export (`.docx`, `.md`, `.txt`), a persistent **Context Room**, and toggleable local **Skills**.

> **Getting Started:** Download or clone this repository, double-click **`Launch SAIL Lab.bat`** (Windows) or **`Launch SAIL Lab (Mac).command`** (macOS), and start using it—first-time setup handles Python dependencies and Ollama automatically, and opens the UI at `http://127.0.0.1:8000`.

---

## Interface Overview

### 01 / Workspace & Skills
![Workspace and Skills](docs/screenshots/01-workspace-skills.png)

The main chat workspace for interacting with your local models (via **Ollama** or any **OpenAI-compatible** server like LM Studio):
- **Top Control Bar:** Switch backends/models, start or stop Ollama, unload VRAM with one click, and monitor live GPU VRAM, temperature, and system RAM.
- **Chat History (`01 / CHAT HISTORY`):** Automatically saves conversations in your browser (`localStorage`) so you can revisit or delete them anytime.
- **Context Room (`02 / CONTEXT ROOM`):** Share your background, role, or project notes once—plus append extra Context Spaces in a pop-out modal and **Export/Import `.json` backups** of your spaces & chat history.
- **Drag-and-Drop Docs & Vision Images:** Drop or paste **`.pdf`, `.docx`, `.txt`, `.md`, `.csv`** files (chunked locally for small-VRAM models) or **images/screenshots** (for vision models like `Qwen3.5`, `Ministral 3`, `Gemma 4`, `Llama 3.2 Vision`) directly into chat.
- **Readable Output & Speed Controls:** Renders **LaTeX math (KaTeX)**, Markdown headings/bold, 1-click **Copy** buttons on code blocks, a **`💭 THINK`** toggle (Fast vs. Deep Think for `Qwen3` / `DeepSeek-R1`), and **Starter Workflows** for everyday tasks.
- **Model Storage & Custom Tags (`03 / CAPABILITY MATRIX`):** View disk size for each installed model, **delete unused models** to reclaim SSD space, or pull **any custom Ollama tag**.
- **Active Skills (`03 / ACTIVE SKILLS`):** Toggle built-in local tools (`GPU & System Telemetry`, `Python Code Runner`, `Workspace File Tools`, `Blender 3D & MCP Bridge`, and `Notes & Document Export`), or install additional integrations from **`+ CATALOG`** (Web Fetch, arXiv, CSV Analyzer, Live Blender MCP, Unreal, After Effects, Unity).
  - **Blender Live MCP Plugin (`docs/blender_mcp_addon.py`):** Includes a lightweight, optional 1-file Blender addon/plugin in `docs/blender_mcp_addon.py` (`Edit → Preferences → Add-ons → Install...`) that opens a local bridge on port `9876` so your local AI can inspect scenes and run `bpy` commands directly—no separate external MCP server needed (compatible with standard port `9876` Blender MCP bridges).
  > **⚠ MCP & Bridge Risk Notice:** MCP/socket integrations (learn more at [modelcontextprotocol.io](https://modelcontextprotocol.io)) allow the local AI to execute scripts or modify open scenes/projects. Save backups and only enable them on trusted files.

---

### 02 / Hardware Benchmark
![Hardware Benchmark](docs/screenshots/02-hardware-benchmark.png)

Detects your exact GPU, free VRAM, and available RAM to show your hardware tier, then runs a 3-prompt benchmark suite (**Python Coding**, **Math Reasoning**, and **Live GPU Skill Calling**) to measure real **tokens/sec**, **Time-To-First-Token (TTFT)**, and **VRAM impact** on your machine.

---

### 03 / Capability Matrix & Model Downloader
![Capability Matrix](docs/screenshots/03-capability-matrix.png)

A hardware-aware catalog covering **CPU / 8 GB RAM**, **6 GB VRAM**, **8 GB VRAM**, **12 GB VRAM** (e.g., RTX 5070 Ti), and **24–32 GB VRAM** (e.g., RTX 4090 / 5090) tiers—including `Phi-4 Mini`, `Qwen3.5 4B/9B`, `Gemma 3 4B`, `Qwen 2.5 Coder 7B/14B/32B`, `Qwen3 8B/14B/32B`, `DeepSeek-R1 8B/14B`, `Ministral 3 8B/14B`, `Gemma 4 12B`, and `Phi-4 14B`. Each card is automatically tagged **Recommended**, **Borderline**, or **Not Recommended** for your detected GPU/RAM and includes a one-click **`↓ PULL`** button.

---

### 04 / Whisper Transcription & Note Taker
![Whisper Transcription and Note Taker](docs/screenshots/04-whisper-notes.png)

100% offline speech-to-text powered by **`faster-whisper`** (runs on **CPU + System RAM** by default so all GPU VRAM stays free for your LLM, or on **CUDA** for faster processing of long recordings):
- Record directly from your microphone or upload `.wav`, `.mp3`, `.m4a`, `.webm`, or `.ogg` audio.
- Export the **untouched raw transcript** as `.docx`, `.md`, or `.txt`.
- Customize the summary prompt and click **`✨ GENERATE NOTES →`** to turn the transcript into clean, structured notes—then export as `.docx` / `.md` / `.txt` or append straight to your **Context Room**.

---

### 05 / Image Studio
Hardware-aware local image generation UI supporting **ComfyUI** (`127.0.0.1:8188`) and **Python Diffusers**:
- Defaults to **[Ideogram 4.6 Dev (ComfyUI)](https://huggingface.co/ideogram-ai/Ideogram-4.6-dev-Comfy)** at the top (`int8` ~17.6 GB / `bf16` ~33.6 GB, ideal for 12–24+ GB GPUs), alongside recommended lower-VRAM models (**SDXL Turbo**, **Stable Diffusion 1.5**, **FLUX.1 Schnell**, and **SD 3.5 Medium**).
- Includes **✨ ENHANCE PROMPT** (powered by your active local Ollama model), automatic Ollama VRAM unloading before generating, resolution/steps/CFG/seed controls, `.png` download, and a local gallery (`./playground/images/`).

---

## Quick Start

### Windows
1. Clone or download this repository.
2. Double-click **`Launch SAIL Lab.bat`**.
3. On first run, it automatically sets up a local `.venv`, installs dependencies from `requirements.txt`, installs/starts **Ollama** if needed, and opens **`http://127.0.0.1:8000`** in your browser.
4. Pick a **Recommended** model for your hardware in the UI and click **`↓ DOWNLOAD MODEL`**.

### macOS (Apple Silicon M1/M2/M3/M4 & Intel)
1. Clone or download this repository.
2. Double-click **`Launch SAIL Lab (Mac).command`** *(if macOS blocks it on first run from a ZIP download, right-click it → **Open**, or run `chmod +x "Launch SAIL Lab (Mac).command"` in Terminal)*.
3. Apple Silicon Unified Memory (~75% of total RAM) is detected automatically as GPU memory so model recommendations match your Mac.

*(Personal chat history, Context Room notes, `.venv/`, and `playground/` outputs stay local on your machine and are excluded via `.gitignore`.)*
