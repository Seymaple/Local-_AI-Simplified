@echo off
setlocal
title SAIL Local AI Lab Launcher
cd /d "%~dp0"

echo ==================================================
echo   SAIL // 01 - LOCAL AI LAB ONE-CLICK LAUNCHER
echo ==================================================

:: 1. Check Python
where python >NUL 2>&1
if "%ERRORLEVEL%"=="1" (
    echo [1/4] Python not found. Installing Python 3.10 via winget...
    winget install Python.Python.3.10 --accept-package-agreements --accept-source-agreements
    echo Please close this window and double-click Launch SAIL Lab.bat again.
    pause
    exit /b 1
)

:: 2. Use .venv if present, or check global Python packages; create .venv if missing deps
set "PY_CMD=python"
if exist ".venv\Scripts\python.exe" (
    set "PY_CMD=.venv\Scripts\python.exe"
) else (
    python -c "import fastapi, uvicorn, faster_whisper, docx, av, multipart" >NUL 2>&1
    if "%ERRORLEVEL%"=="1" (
        echo [2/4] First-time setup: creating local .venv and installing dependencies...
        python -m venv .venv
        .venv\Scripts\python.exe -m pip install --upgrade pip
        .venv\Scripts\python.exe -m pip install -r requirements.txt
        set "PY_CMD=.venv\Scripts\python.exe"
    )
)

:: 3. Check & install Ollama if missing, then start ollama serve
set "OLLAMA_EXE="
where ollama >NUL 2>&1
if "%ERRORLEVEL%"=="0" (
    set "OLLAMA_EXE=ollama"
) else if exist "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" (
    set "OLLAMA_EXE=%LOCALAPPDATA%\Programs\Ollama\ollama.exe"
) else (
    echo [3/4] Ollama not found. Installing Ollama via winget...
    winget install Ollama.Ollama --accept-package-agreements --accept-source-agreements
    if exist "%LOCALAPPDATA%\Programs\Ollama\ollama.exe" (
        set "OLLAMA_EXE=%LOCALAPPDATA%\Programs\Ollama\ollama.exe"
    )
)

if not "%OLLAMA_EXE%"=="" (
    tasklist /FI "IMAGENAME eq ollama.exe" 2>NUL | find /I /N "ollama.exe">NUL
    if "%ERRORLEVEL%"=="1" (
        echo [3/4] Starting Ollama server...
        start "" /B "%OLLAMA_EXE%" serve
        timeout /t 2 /nobreak >NUL
    )
)

:: 4. Start SAIL Local AI Lab server on port 8000 if not already running
powershell -NoProfile -Command "try { $c = New-Object System.Net.Sockets.TcpClient('127.0.0.1', 8000); $c.Close(); exit 0 } catch { exit 1 }"
if "%ERRORLEVEL%"=="1" (
    echo [4/4] Starting SAIL Local AI Lab on http://127.0.0.1:8000 ...
    start "SAIL Local AI Lab Server" /MIN cmd /c "%PY_CMD% app.py"
    timeout /t 2 /nobreak >NUL
)

echo Opening http://127.0.0.1:8000 in your browser...
start "" "http://127.0.0.1:8000"
