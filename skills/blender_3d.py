"""Skill: Blender (bpy) Script Generator & MCP Socket Bridge Check."""

import socket
from pathlib import Path
from skills import SkillTool

SKILL_META = {
    "id": "blender_3d",
    "name": "Blender 3D & MCP Bridge",
    "description": "Save Blender Python (bpy) scene scripts and check if a local Blender MCP socket (port 9876) is listening.",
    "badge": "3D / MCP",
    "default_enabled": True,
}

PLAYGROUND_DIR = (Path(__file__).resolve().parent.parent / "playground").resolve()


def check_blender_mcp_bridge(host: str = "127.0.0.1", port: int = 9876):
    """Check whether a Blender MCP addon socket is open locally."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1.0)
    try:
        sock.connect((host, port))
        return {
            "connected": True,
            "host": host,
            "port": port,
            "note": "Blender MCP socket is reachable! Local LLMs can drive Blender via lightweight JSON/bpy commands (~0 extra VRAM).",
        }
    except OSError:
        return {
            "connected": False,
            "host": host,
            "port": port,
            "note": (
                "No Blender MCP listener detected on port 9876. "
                "You can still generate bpy scripts into ./playground/ and run them in Blender's Scripting tab."
            ),
        }
    finally:
        sock.close()


def save_blender_script(filename: str, bpy_code: str):
    """Save a Blender Python (bpy) script into ./playground/blender_scripts/."""
    safe_name = Path(filename).name
    if not safe_name.endswith(".py"):
        safe_name += ".py"
    out_dir = PLAYGROUND_DIR / "blender_scripts"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / safe_name
    out_file.write_text(bpy_code, encoding="utf-8")
    return {
        "saved_to": f"blender_scripts/{safe_name}",
        "how_to_run": "Open Blender -> Scripting tab -> Open -> Run Script (or pipe via Blender MCP).",
    }


TOOLS = [
    SkillTool(
        name="check_blender_mcp_bridge",
        description="Check if a local Blender MCP socket server is running on localhost:9876.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=check_blender_mcp_bridge,
        skill_id="blender_3d",
    ),
    SkillTool(
        name="save_blender_script",
        description="Save a generated Blender Python (bpy) script to ./playground/blender_scripts/.",
        parameters={
            "type": "object",
            "properties": {
                "filename": {"type": "string", "description": "Script filename, e.g. sci_fi_crate.py"},
                "bpy_code": {"type": "string", "description": "Valid Blender Python (import bpy) code"},
            },
            "required": ["filename", "bpy_code"],
        },
        handler=save_blender_script,
        skill_id="blender_3d",
    ),
]
