#!/bin/bash
set -e
cd "$(dirname "$0")"

echo "=================================================="
echo "  SAIL // 01 - LOCAL AI LAB MAC LAUNCHER"
echo "=================================================="

# 1. Check Python 3
if ! command -v python3 >/dev/null 2>&1; then
    echo "[1/4] Python 3 not found."
    if command -v brew >/dev/null 2>&1; then
        echo "Installing Python via Homebrew..."
        brew install python@3.11
    else
        echo "Please install Python 3.10+ (https://www.python.org/downloads/macos/) or Homebrew first."
        read -p "Press Enter to exit..."
        exit 1
    fi
fi

# 2. Create .venv and install dependencies if needed
PY_CMD="python3"
if [ -x ".venv/bin/python" ]; then
    PY_CMD=".venv/bin/python"
elif ! python3 -c "import fastapi, uvicorn, faster_whisper, docx, av, multipart" >/dev/null 2>&1; then
    echo "[2/4] First-time setup: creating local .venv and installing dependencies..."
    python3 -m venv .venv
    .venv/bin/python -m pip install --upgrade pip
    .venv/bin/python -m pip install -r requirements.txt
    PY_CMD=".venv/bin/python"
fi

# 3. Check & install Ollama if missing, then start ollama serve
OLLAMA_BIN=""
if command -v ollama >/dev/null 2>&1; then
    OLLAMA_BIN="$(command -v ollama)"
elif [ -x "/Applications/Ollama.app/Contents/MacOS/Ollama" ]; then
    OLLAMA_BIN="/Applications/Ollama.app/Contents/MacOS/Ollama"
elif command -v brew >/dev/null 2>&1; then
    echo "[3/4] Ollama not found. Installing via Homebrew..."
    brew install ollama
    OLLAMA_BIN="$(command -v ollama || true)"
else
    echo "[3/4] Ollama not found. Download it from https://ollama.com/download/mac"
fi

if [ -n "$OLLAMA_BIN" ]; then
    if ! curl -s http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
        echo "[3/4] Starting Ollama server..."
        nohup "$OLLAMA_BIN" serve >/dev/null 2>&1 &
        sleep 2
    fi
fi

# 4. Start SAIL Local AI Lab server on port 8000 if not already running
if ! lsof -i :8000 >/dev/null 2>&1; then
    echo "[4/4] Starting SAIL Local AI Lab on http://127.0.0.1:8000 ..."
    nohup "$PY_CMD" app.py >/tmp/sail_local_ai.log 2>&1 &
    sleep 2
fi

echo "Opening http://127.0.0.1:8000 in your browser..."
open "http://127.0.0.1:8000"
