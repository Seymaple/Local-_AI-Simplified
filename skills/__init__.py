"""Modular Skill Registry for SAIL Local AI Lab.

Supports built-in skills plus dynamically installed skills in ./skills/installed/.
"""

from dataclasses import dataclass
import importlib.util
import json
from pathlib import Path
from typing import Any, Callable, Dict, List


@dataclass
class SkillTool:
    name: str
    description: str
    parameters: Dict[str, Any]
    handler: Callable[..., Any]
    skill_id: str

    def to_openai_schema(self) -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }


from skills import system_telemetry, python_sandbox, workspace_files, blender_3d, notes_export

_BUILTIN_MODULES = [
    system_telemetry,
    python_sandbox,
    workspace_files,
    blender_3d,
    notes_export,
]

INSTALLED_DIR = (Path(__file__).resolve().parent / "installed").resolve()
INSTALLED_DIR.mkdir(parents=True, exist_ok=True)


def _get_all_modules() -> List[Any]:
    mods = list(_BUILTIN_MODULES)
    for py_file in sorted(INSTALLED_DIR.glob("*.py")):
        if py_file.name.startswith("_"):
            continue
        mod_name = f"skills.installed.{py_file.stem}"
        try:
            spec = importlib.util.spec_from_file_location(mod_name, str(py_file))
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                if hasattr(mod, "SKILL_META") and hasattr(mod, "TOOLS"):
                    mods.append(mod)
        except Exception:
            continue
    return mods


def list_skills() -> List[Dict[str, Any]]:
    """Return metadata and tool names for all built-in + installed skills."""
    skills = []
    for mod in _get_all_modules():
        meta = dict(mod.SKILL_META)
        meta["tools"] = [t.name for t in mod.TOOLS]
        meta["installed"] = mod not in _BUILTIN_MODULES
        skills.append(meta)
    return skills


def get_tools_for_skills(enabled_skill_ids: List[str]) -> List[Dict[str, Any]]:
    """Return OpenAI/Ollama tool schemas for the currently enabled skills."""
    enabled = set(enabled_skill_ids)
    schemas: List[Dict[str, Any]] = []
    for mod in _get_all_modules():
        if mod.SKILL_META["id"] in enabled:
            for tool in mod.TOOLS:
                schemas.append(tool.to_openai_schema())
    return schemas


def execute_tool(name: str, arguments: Any) -> str:
    """Execute a registered tool by name and return a JSON string result."""
    if isinstance(arguments, str):
        try:
            arguments = json.loads(arguments) if arguments.strip() else {}
        except json.JSONDecodeError:
            return json.dumps({"error": f"Invalid JSON arguments: {arguments}"})
    if arguments is None:
        arguments = {}

    for mod in _get_all_modules():
        for tool in mod.TOOLS:
            if tool.name == name:
                try:
                    result = tool.handler(**arguments)
                    return json.dumps(result, indent=2, default=str)
                except TypeError as exc:
                    return json.dumps({"error": f"Bad arguments for {name}: {exc}"})
                except Exception as exc:
                    return json.dumps({"error": f"Tool {name} failed: {exc}"})

    return json.dumps({"error": f"Unknown tool: {name}"})
