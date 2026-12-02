"""Skill: Note Taking & Document Export (.docx, .md, .txt) into ./playground/."""

from datetime import datetime
from pathlib import Path
import re
from skills import SkillTool

SKILL_META = {
    "id": "notes_export",
    "name": "Notes & Document Export",
    "description": "Save structured Markdown notes and export Word (.docx), .md, or .txt documents.",
    "badge": "Docs",
    "default_enabled": True,
}

PLAYGROUND_DIR = (Path(__file__).resolve().parent.parent / "playground").resolve()
NOTES_DIR = PLAYGROUND_DIR / "notes"
EXPORTS_DIR = PLAYGROUND_DIR / "exports"
NOTES_DIR.mkdir(parents=True, exist_ok=True)
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)


def _slugify(name: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip()).strip("_")
    return clean or f"note_{datetime.now().strftime('%Y%m%d_%H%M%S')}"


def save_note(title: str, content: str):
    """Save a Markdown note to ./playground/notes/."""
    slug = _slugify(title)
    out_file = NOTES_DIR / f"{slug}.md"
    header = f"# {title}\n_Saved: {datetime.now().strftime('%Y-%m-%d %H:%M')}_\n\n"
    out_file.write_text(header + content, encoding="utf-8")
    return {"status": "saved", "path": f"notes/{slug}.md"}


def list_notes():
    """List saved Markdown notes in ./playground/notes/."""
    notes = []
    for p in sorted(NOTES_DIR.glob("*.md"), reverse=True):
        notes.append({"name": p.name, "size_bytes": p.stat().st_size})
    return {"notes": notes}


def _add_formatted_runs(paragraph, text: str):
    """Convert **bold** markers into real Word bold runs without literal asterisks."""
    parts = re.split(r"(\*\*.*?\*\*)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        else:
            paragraph.add_run(part)


def create_docx_bytes(title: str, content: str) -> bytes:
    """Build a clean Word (.docx) document in memory using python-docx."""
    import io
    from docx import Document

    doc = Document()
    doc.add_heading(title or "SAIL Local AI Document", level=1)
    doc.add_paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    for block in content.splitlines():
        line = block.rstrip()
        stripped = line.lstrip()
        if stripped.startswith("### "):
            doc.add_heading(stripped[4:].replace("**", ""), level=3)
        elif stripped.startswith("## "):
            doc.add_heading(stripped[3:].replace("**", ""), level=2)
        elif stripped.startswith("# "):
            doc.add_heading(stripped[2:].replace("**", ""), level=1)
        elif re.match(r"^(\*|-|•)\s+", stripped):
            bullet_text = re.sub(r"^(\*|-|•)\s+", "", stripped)
            p = doc.add_paragraph(style="List Bullet")
            _add_formatted_runs(p, bullet_text)
        elif stripped:
            p = doc.add_paragraph()
            _add_formatted_runs(p, stripped)

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def export_document(title: str, content: str, fmt: str = "docx"):
    """Export text as .docx, .md, or .txt inside ./playground/exports/."""
    slug = _slugify(title)
    fmt = fmt.lower().lstrip(".")
    if fmt == "docx":
        out_file = EXPORTS_DIR / f"{slug}.docx"
        out_file.write_bytes(create_docx_bytes(title, content))
    elif fmt in ("md", "txt"):
        out_file = EXPORTS_DIR / f"{slug}.{fmt}"
        out_file.write_text(content, encoding="utf-8")
    else:
        return {"error": f"Unsupported format '{fmt}'. Use docx, md, or txt."}

    return {"status": "exported", "path": f"exports/{out_file.name}"}


TOOLS = [
    SkillTool(
        name="save_note",
        description="Save a structured Markdown note into ./playground/notes/.",
        parameters={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Note title"},
                "content": {"type": "string", "description": "Markdown note content"},
            },
            "required": ["title", "content"],
        },
        handler=save_note,
        skill_id="notes_export",
    ),
    SkillTool(
        name="list_notes",
        description="List all saved Markdown notes in ./playground/notes/.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=list_notes,
        skill_id="notes_export",
    ),
    SkillTool(
        name="export_document",
        description="Export text or notes as a Word (.docx), Markdown (.md), or text (.txt) file.",
        parameters={
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "Document title"},
                "content": {"type": "string", "description": "Document body"},
                "fmt": {"type": "string", "enum": ["docx", "md", "txt"], "description": "Output format"},
            },
            "required": ["title", "content"],
        },
        handler=export_document,
        skill_id="notes_export",
    ),
]
