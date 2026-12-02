"""Skill: Safe Python Code Execution Sandbox for Coding & Data Demos."""

import subprocess
import sys
import tempfile
from pathlib import Path
from skills import SkillTool

SKILL_META = {
    "id": "sandbox",
    "name": "Python Code Runner",
    "description": "Execute short Python snippets in a subprocess with a 5-second timeout.",
    "badge": "Coding",
    "default_enabled": True,
}


def run_python_snippet(code: str):
    """Run a Python snippet in a temporary file with a 5s timeout."""
    if not code or not code.strip():
        return {"error": "Empty code snippet"}

    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        tmp.write(code)
        tmp_path = Path(tmp.name)

    try:
        proc = subprocess.run(
            [sys.executable, str(tmp_path)],
            capture_output=True,
            text=True,
            timeout=5,
        )
        return {
            "returncode": proc.returncode,
            "stdout": proc.stdout[:4000],
            "stderr": proc.stderr[:2000],
        }
    except subprocess.TimeoutExpired:
        return {"error": "Execution timed out after 5 seconds."}
    finally:
        tmp_path.unlink(missing_ok=True)


TOOLS = [
    SkillTool(
        name="run_python_snippet",
        description="Execute a Python 3.10 code snippet and return stdout, stderr, and exit code.",
        parameters={
            "type": "object",
            "properties": {
                "code": {
                    "type": "string",
                    "description": "The Python code to execute.",
                }
            },
            "required": ["code"],
        },
        handler=run_python_snippet,
        skill_id="sandbox",
    ),
]
