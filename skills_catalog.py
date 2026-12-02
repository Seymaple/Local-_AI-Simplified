"""Installable Skill Catalog for SAIL Local AI Lab.

Users can browse, check, and install/uninstall additional skills from the UI.
Installed skills are written to ./skills/installed/<id>.py and loaded dynamically.
"""

from typing import Dict, Any, List

SKILL_CATALOG: List[Dict[str, Any]] = [
    {
        "id": "blender_mcp_live",
        "name": "Blender Live MCP Socket",
        "badge": "3D / 6+ GB",
        "min_vram_gb": 6.0,
        "recommended_models": "Qwen3 8B / Qwen 2.5 Coder 7B / Qwen3 14B",
        "description": "Send live scene queries (get_scene_info) and Python (bpy) commands directly to an open Blender instance on localhost:9876.",
        "code": '''"""Skill: Live Blender MCP Socket Bridge (localhost:9876)."""

import json
import socket
from skills import SkillTool

SKILL_META = {
    "id": "blender_mcp_live",
    "name": "Blender Live MCP Socket",
    "description": "Query open Blender scenes and execute live bpy commands via localhost:9876.",
    "badge": "3D / Live",
    "default_enabled": True,
}


def _send_blender_json(cmd_type: str, params: dict = None, host: str = "127.0.0.1", port: int = 9876):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(10.0)
    try:
        sock.connect((host, port))
        payload = json.dumps({"type": cmd_type, "params": params or {}}).encode("utf-8")
        sock.sendall(payload)
        chunks = []
        while True:
            data = sock.recv(8192)
            if not data:
                break
            chunks.append(data)
            try:
                return json.loads(b"".join(chunks).decode("utf-8"))
            except json.JSONDecodeError:
                continue
        return {"status": "error", "message": "Empty response from Blender."}
    except OSError as exc:
        return {"status": "error", "message": f"Cannot reach Blender on {host}:{port} ({exc}). Enable the Blender MCP addon first."}
    finally:
        sock.close()


def blender_get_scene():
    """Inspect objects, lights, and camera in the currently open Blender scene."""
    return _send_blender_json("get_scene_info")


def blender_execute_code(code: str):
    """Execute Blender Python (bpy) code directly inside the open Blender session."""
    return _send_blender_json("execute_code", {"code": code})


TOOLS = [
    SkillTool(
        name="blender_get_scene",
        description="Get objects, active camera, and lights from the open Blender scene via port 9876.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=blender_get_scene,
        skill_id="blender_mcp_live",
    ),
    SkillTool(
        name="blender_execute_code",
        description="Run Python (import bpy) code live inside the open Blender instance via port 9876.",
        parameters={
            "type": "object",
            "properties": {"code": {"type": "string", "description": "Valid Blender bpy Python code"}},
            "required": ["code"],
        },
        handler=blender_execute_code,
        skill_id="blender_mcp_live",
    ),
]
''',
    },
    {
        "id": "web_safe",
        "name": "Protected Web Fetch",
        "badge": "Web / All Tiers",
        "min_vram_gb": 0.0,
        "recommended_models": "Any model (0 extra VRAM)",
        "description": "SSRF-protected read-only web page fetcher (blocks localhost/private IPs, strips HTML to clean text, caps at 6 KB).",
        "code": '''"""Skill: Protected Read-Only Web Fetch (SSRF-safe)."""

import ipaddress
import re
import socket
from urllib.parse import urlparse
import httpx
from skills import SkillTool

SKILL_META = {
    "id": "web_safe",
    "name": "Protected Web Fetch",
    "description": "Fetch public web pages safely (blocks private IPs, strips HTML).",
    "badge": "Web / Safe",
    "default_enabled": True,
}


def _is_public_host(hostname: str) -> bool:
    if not hostname or hostname in ("localhost",):
        return False
    try:
        ip = ipaddress.ip_address(socket.gethostbyname(hostname))
        return not (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved)
    except Exception:
        return False


def fetch_public_webpage(url: str):
    """Fetch a public http/https page and return stripped plain text (max 6000 chars)."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return {"error": "Only http:// and https:// URLs are allowed."}
    if not _is_public_host(parsed.hostname):
        return {"error": "Blocked: private, local, or unresolvable host."}
    try:
        r = httpx.get(url, timeout=8.0, follow_redirects=False, headers={"User-Agent": "SAIL-Local-AI/1.0"})
        text = re.sub(r"<(script|style)[^>]*>.*?</\\1>", " ", r.text, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"\\s+", " ", text).strip()
        return {"status": r.status_code, "url": url, "text": text[:6000]}
    except Exception as exc:
        return {"error": str(exc)}


TOOLS = [
    SkillTool(
        name="fetch_public_webpage",
        description="Safely fetch a public webpage and return clean plain text (SSRF-protected).",
        parameters={
            "type": "object",
            "properties": {"url": {"type": "string", "description": "Public https:// URL"}},
            "required": ["url"],
        },
        handler=fetch_public_webpage,
        skill_id="web_safe",
    ),
]
''',
    },
    {
        "id": "arxiv_search",
        "name": "arXiv Paper Search",
        "badge": "Research / All Tiers",
        "min_vram_gb": 0.0,
        "recommended_models": "Any model (great with Qwen3 8B / 14B)",
        "description": "Search arXiv for recent academic papers by keyword and return titles, authors, links, and abstracts.",
        "code": '''"""Skill: arXiv Academic Paper Search."""

import urllib.parse
import xml.etree.ElementTree as ET
import httpx
from skills import SkillTool

SKILL_META = {
    "id": "arxiv_search",
    "name": "arXiv Paper Search",
    "description": "Search arXiv for academic papers and abstracts.",
    "badge": "Research",
    "default_enabled": True,
}


def search_arxiv(query: str, max_results: int = 5):
    """Search arXiv Atom API and return top paper summaries."""
    max_results = max(1, min(int(max_results), 10))
    url = f"https://export.arxiv.org/api/query?search_query=all:{urllib.parse.quote(query)}&start=0&max_results={max_results}"
    try:
        r = httpx.get(url, timeout=10.0)
        r.raise_for_status()
        root = ET.fromstring(r.text)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        papers = []
        for entry in root.findall("atom:entry", ns):
            papers.append({
                "title": (entry.findtext("atom:title", "", ns) or "").strip().replace("\\n", " "),
                "published": (entry.findtext("atom:published", "", ns) or "")[:10],
                "link": entry.findtext("atom:id", "", ns),
                "summary": (entry.findtext("atom:summary", "", ns) or "").strip().replace("\\n", " ")[:500],
            })
        return {"query": query, "papers": papers}
    except Exception as exc:
        return {"error": str(exc)}


TOOLS = [
    SkillTool(
        name="search_arxiv",
        description="Search arXiv for academic papers by keyword.",
        parameters={
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search topic or keywords"},
                "max_results": {"type": "integer", "description": "Number of papers (1-10)"},
            },
            "required": ["query"],
        },
        handler=search_arxiv,
        skill_id="arxiv_search",
    ),
]
''',
    },
    {
        "id": "unreal_mcp",
        "name": "Unreal Engine Remote & Python Bridge",
        "badge": "UE5 / 12+ GB VRAM",
        "min_vram_gb": 12.0,
        "recommended_models": "Qwen3 14B / Qwen 2.5 Coder 14B / Qwen3 32B",
        "description": "Check Unreal Engine's Remote Control HTTP API (localhost:30010) and save UE5 Editor Python (import unreal) scripts. Needs 12+ GB VRAM if running UE5 + LLM together.",
        "code": '''"""Skill: Unreal Engine Remote Control & Python Script Bridge."""

from pathlib import Path
import httpx
from skills import SkillTool

SKILL_META = {
    "id": "unreal_mcp",
    "name": "Unreal Engine Bridge",
    "description": "Check UE5 Remote Control API (port 30010) and save UE Python scripts.",
    "badge": "UE5 / 12+ GB",
    "default_enabled": True,
}

UE_DIR = (Path(__file__).resolve().parent.parent.parent / "playground" / "unreal_scripts").resolve()


def check_unreal_remote(host: str = "127.0.0.1", port: int = 30010):
    """Check if Unreal Engine Remote Control HTTP API is active on port 30010."""
    try:
        r = httpx.get(f"http://{host}:{port}/remote/info", timeout=1.5)
        return {"connected": r.status_code == 200, "status": r.status_code, "info": r.text[:1000]}
    except Exception as exc:
        return {"connected": False, "note": f"UE5 Remote Control not reachable on {host}:{port} ({exc}). Enable the 'Remote Control API' plugin in UE5."}


def save_unreal_python_script(filename: str, code: str):
    """Save a UE5 Editor Python script (import unreal) to ./playground/unreal_scripts/."""
    UE_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = Path(filename).name
    if not safe_name.endswith(".py"):
        safe_name += ".py"
    out = UE_DIR / safe_name
    out.write_text(code, encoding="utf-8")
    return {"saved_to": f"unreal_scripts/{safe_name}", "how_to_run": "UE5 -> Tools -> Execute Python Script"}


TOOLS = [
    SkillTool(
        name="check_unreal_remote",
        description="Check if Unreal Engine Remote Control API is listening on localhost:30010.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=check_unreal_remote,
        skill_id="unreal_mcp",
    ),
    SkillTool(
        name="save_unreal_python_script",
        description="Save an Unreal Engine Editor Python (import unreal) script.",
        parameters={
            "type": "object",
            "properties": {
                "filename": {"type": "string"},
                "code": {"type": "string"},
            },
            "required": ["filename", "code"],
        },
        handler=save_unreal_python_script,
        skill_id="unreal_mcp",
    ),
]
''',
    },
    {
        "id": "after_effects_mcp",
        "name": "After Effects ExtendScript (.jsx)",
        "badge": "Motion / 8+ GB VRAM",
        "min_vram_gb": 8.0,
        "recommended_models": "Qwen3.5 9B / Ministral 3 8B / Qwen3 14B",
        "description": "Generate and save Adobe After Effects ExtendScript (.jsx) automation scripts (comps, keyframes, expressions, batch text) into ./playground/after_effects/.",
        "code": '''"""Skill: Adobe After Effects ExtendScript (.jsx) Generator."""

from pathlib import Path
from skills import SkillTool

SKILL_META = {
    "id": "after_effects_mcp",
    "name": "After Effects ExtendScript",
    "description": "Save After Effects (.jsx) automation scripts to ./playground/after_effects/.",
    "badge": "AE / 8+ GB",
    "default_enabled": True,
}

AE_DIR = (Path(__file__).resolve().parent.parent.parent / "playground" / "after_effects").resolve()


def save_after_effects_jsx(filename: str, jsx_code: str):
    """Save an Adobe After Effects ExtendScript (.jsx) file."""
    AE_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = Path(filename).name
    if not safe_name.endswith(".jsx"):
        safe_name += ".jsx"
    out = AE_DIR / safe_name
    out.write_text(jsx_code, encoding="utf-8")
    return {
        "saved_to": f"after_effects/{safe_name}",
        "how_to_run": "In After Effects: File -> Scripts -> Run Script File... and select this .jsx file.",
    }


TOOLS = [
    SkillTool(
        name="save_after_effects_jsx",
        description="Save an Adobe After Effects ExtendScript (.jsx) automation script.",
        parameters={
            "type": "object",
            "properties": {
                "filename": {"type": "string", "description": "e.g. lower_third_comp.jsx"},
                "jsx_code": {"type": "string", "description": "Valid After Effects ExtendScript"},
            },
            "required": ["filename", "jsx_code"],
        },
        handler=save_after_effects_jsx,
        skill_id="after_effects_mcp",
    ),
]
''',
    },
    {
        "id": "unity_mcp",
        "name": "Unity C# & Editor Bridge",
        "badge": "Unity / 12+ GB VRAM",
        "min_vram_gb": 12.0,
        "recommended_models": "Qwen 2.5 Coder 14B / Qwen3 14B / Qwen3 32B",
        "description": "Save Unity C# MonoBehaviour/Editor scripts into ./playground/unity_scripts/ and check local Unity MCP bridge (port 8090). Needs 12+ GB VRAM alongside Unity Editor.",
        "code": '''"""Skill: Unity C# Script Saver & Local Bridge Check."""

from pathlib import Path
import socket
from skills import SkillTool

SKILL_META = {
    "id": "unity_mcp",
    "name": "Unity C# & Bridge",
    "description": "Save Unity C# scripts and check Unity MCP bridge on port 8090.",
    "badge": "Unity / 12+ GB",
    "default_enabled": True,
}

UNITY_DIR = (Path(__file__).resolve().parent.parent.parent / "playground" / "unity_scripts").resolve()


def check_unity_bridge(host: str = "127.0.0.1", port: int = 8090):
    """Check if a local Unity MCP/HTTP bridge is listening on port 8090."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(1.0)
    try:
        sock.connect((host, port))
        return {"connected": True, "host": host, "port": port}
    except OSError:
        return {"connected": False, "note": "No Unity bridge detected on port 8090. You can still save C# scripts to ./playground/unity_scripts/."}
    finally:
        sock.close()


def save_unity_cs(filename: str, cs_code: str):
    """Save a Unity C# script to ./playground/unity_scripts/."""
    UNITY_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = Path(filename).name
    if not safe_name.endswith(".cs"):
        safe_name += ".cs"
    out = UNITY_DIR / safe_name
    out.write_text(cs_code, encoding="utf-8")
    return {"saved_to": f"unity_scripts/{safe_name}"}


TOOLS = [
    SkillTool(
        name="check_unity_bridge",
        description="Check if a Unity MCP bridge is listening on localhost:8090.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=check_unity_bridge,
        skill_id="unity_mcp",
    ),
    SkillTool(
        name="save_unity_cs",
        description="Save a Unity C# script into ./playground/unity_scripts/.",
        parameters={
            "type": "object",
            "properties": {
                "filename": {"type": "string"},
                "cs_code": {"type": "string"},
            },
            "required": ["filename", "cs_code"],
        },
        handler=save_unity_cs,
        skill_id="unity_mcp",
    ),
]
''',
    },
    {
        "id": "data_analyzer",
        "name": "CSV & Data Quick Analyzer",
        "badge": "Data / All Tiers",
        "min_vram_gb": 0.0,
        "recommended_models": "Any model (0 extra VRAM)",
        "description": "Inspect CSV files in ./playground/ (columns, row count, numeric min/max/mean) using pure Python.",
        "code": '''"""Skill: CSV & Data Quick Analyzer (pure Python)."""

import csv
from pathlib import Path
import statistics
from skills import SkillTool

SKILL_META = {
    "id": "data_analyzer",
    "name": "CSV Data Analyzer",
    "description": "Summarize CSV columns, row counts, and numeric stats in ./playground/.",
    "badge": "Data",
    "default_enabled": True,
}

PLAYGROUND_DIR = (Path(__file__).resolve().parent.parent.parent / "playground").resolve()


def analyze_csv_file(path: str):
    """Analyze a CSV file inside ./playground/ and return summary statistics."""
    target = (PLAYGROUND_DIR / path).resolve()
    if PLAYGROUND_DIR not in target.parents or not target.exists():
        return {"error": f"CSV not found inside ./playground/: {path}"}
    with target.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        headers = reader.fieldnames or []
    numeric_stats = {}
    for col in headers:
        vals = []
        for row in rows:
            try:
                vals.append(float(row[col]))
            except (ValueError, TypeError):
                pass
        if len(vals) >= 2:
            numeric_stats[col] = {
                "count": len(vals),
                "min": min(vals),
                "max": max(vals),
                "mean": round(statistics.mean(vals), 3),
            }
    return {"rows": len(rows), "columns": headers, "numeric_stats": numeric_stats}


TOOLS = [
    SkillTool(
        name="analyze_csv_file",
        description="Analyze a CSV file in ./playground/ and return row count, columns, and numeric stats.",
        parameters={
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Relative path to CSV in ./playground/"}},
            "required": ["path"],
        },
        handler=analyze_csv_file,
        skill_id="data_analyzer",
    ),
]
''',
    },
]
