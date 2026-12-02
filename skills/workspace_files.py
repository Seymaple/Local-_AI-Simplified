"""Skill: Workspace File Tools scoped safely to ./playground/."""

from pathlib import Path
from skills import SkillTool

SKILL_META = {
    "id": "coding",
    "name": "Workspace File Tools",
    "description": "Read, write, and list files inside the isolated ./playground/ folder.",
    "badge": "Files",
    "default_enabled": True,
}

PLAYGROUND_DIR = (Path(__file__).resolve().parent.parent / "playground").resolve()
PLAYGROUND_DIR.mkdir(parents=True, exist_ok=True)


def _safe_path(relative_path: str) -> Path:
    target = (PLAYGROUND_DIR / relative_path).resolve()
    if target != PLAYGROUND_DIR and PLAYGROUND_DIR not in target.parents:
        raise ValueError("Access denied: path escapes ./playground/ directory.")
    return target


def list_playground_files():
    """List files in the playground directory."""
    files = []
    for p in sorted(PLAYGROUND_DIR.rglob("*")):
        if p.is_file():
            files.append(
                {
                    "path": str(p.relative_to(PLAYGROUND_DIR)).replace("\\", "/"),
                    "size_bytes": p.stat().st_size,
                }
            )
    return {"playground_dir": str(PLAYGROUND_DIR), "files": files}


def read_playground_file(path: str):
    """Read a text file from ./playground/."""
    target = _safe_path(path)
    if not target.exists():
        return {"error": f"File not found: {path}"}
    return {"path": path, "content": target.read_text(encoding="utf-8", errors="replace")[:12000]}


def write_playground_file(path: str, content: str):
    """Create or overwrite a text file inside ./playground/."""
    target = _safe_path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return {"status": "written", "path": path, "bytes": len(content.encode("utf-8"))}


TOOLS = [
    SkillTool(
        name="list_playground_files",
        description="List all files inside the safe ./playground/ coding workspace.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=list_playground_files,
        skill_id="coding",
    ),
    SkillTool(
        name="read_playground_file",
        description="Read a file from the ./playground/ directory.",
        parameters={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Relative path inside ./playground/"}
            },
            "required": ["path"],
        },
        handler=read_playground_file,
        skill_id="coding",
    ),
    SkillTool(
        name="write_playground_file",
        description="Write or update a file inside the ./playground/ directory.",
        parameters={
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Relative path inside ./playground/"},
                "content": {"type": "string", "description": "Full text content to write"},
            },
            "required": ["path", "content"],
        },
        handler=write_playground_file,
        skill_id="coding",
    ),
]
