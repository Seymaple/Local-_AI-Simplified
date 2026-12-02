"""Modular Skill Registry for SAIL Local AI Lab.

Each skill module exposes a `SKILL_META` dict and a `TOOLS` list of `SkillTool`
instances. Tools are formatted as standard OpenAI/Ollama JSON-Schema function tools.
"""

from dataclasses import dataclass
from typing import Any, Callable, Dict, List
import json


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

_SKILL_MODULES = [
    system_telemetry,
    python_sandbox,
    workspace_files,
    blender_3d,
    notes_export,
]


def list_skills() -> List[Dict[str, Any]]:
    """Return metadata and tool names for all registered skills."""
    skills = []
    for mod in _SKILL_MODULES:
        meta = dict(mod.SKILL_META)
        meta["tools"] = [t.name for t in mod.TOOLS]
        skills.append(meta)
    return skills


def get_tools_for_skills(enabled_skill_ids: List[str]) -> List[Dict[str, Any]]:
    """Return OpenAI/Ollama tool schemas for the currently enabled skills."""
    enabled = set(enabled_skill_ids)
    schemas: List[Dict[str, Any]] = []
    for mod in _SKILL_MODULES:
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

    for mod in _SKILL_MODULES:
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
