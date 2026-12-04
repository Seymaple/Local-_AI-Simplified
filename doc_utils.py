"""Lightweight offline document text extraction (.pdf, .docx, .txt, .md, .csv) and chunk retrieval."""

import io
import re
from pathlib import Path
from typing import List


def extract_text_from_upload(filename: str, data: bytes) -> str:
    """Extract plain text from PDF, DOCX, or UTF-8 text/code files."""
    ext = Path(filename).suffix.lower()

    if ext == ".pdf":
        # Prefer PyMuPDF (fitz), fallback to pypdf or PyPDF2
        try:
            import fitz  # PyMuPDF

            doc = fitz.open(stream=data, filetype="pdf")
            pages = [page.get_text("text") for page in doc]
            return "\n\n".join(p.strip() for p in pages if p.strip())
        except ImportError:
            pass

        for mod_name in ("pypdf", "PyPDF2"):
            try:
                mod = __import__(mod_name)
                reader = mod.PdfReader(io.BytesIO(data))
                pages = [(p.extract_text() or "").strip() for p in reader.pages]
                return "\n\n".join(p for p in pages if p)
            except ImportError:
                continue
        raise RuntimeError("No PDF parser installed (install pypdf or PyMuPDF).")

    if ext == ".docx":
        from docx import Document

        doc = Document(io.BytesIO(data))
        parts = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                row_txt = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_txt:
                    parts.append(row_txt)
        return "\n".join(parts)

    return data.decode("utf-8", errors="replace")


def select_relevant_chunks(text: str, query: str, max_chars: int = 7500) -> str:
    """Lightweight keyword-scored local RAG chunker so small models stay within context."""
    text = text.strip()
    if len(text) <= max_chars:
        return text

    # Split into ~900-char chunks along paragraph boundaries
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: List[str] = []
    buf = ""
    for p in paragraphs:
        if len(buf) + len(p) + 2 <= 900:
            buf = f"{buf}\n\n{p}" if buf else p
        else:
            if buf:
                chunks.append(buf)
            buf = p[:900]
    if buf:
        chunks.append(buf)

    if not chunks:
        return text[:max_chars]

    q_words = set(re.findall(r"[a-zA-Z0-9]{3,}", (query or "").lower()))
    scored = []
    for idx, ch in enumerate(chunks):
        c_words = set(re.findall(r"[a-zA-Z0-9]{3,}", ch.lower()))
        overlap = len(q_words & c_words)
        # Slight boost for opening chunk (titles/abstracts/headers)
        score = overlap + (0.5 if idx == 0 else 0.0)
        scored.append((score, idx, ch))

    scored.sort(key=lambda x: (-x[0], x[1]))
    chosen = []
    total = 0
    for _, idx, ch in scored:
        if total + len(ch) + 4 > max_chars and chosen:
            break
        chosen.append((idx, ch))
        total += len(ch) + 4

    chosen.sort(key=lambda x: x[0])
    return "\n\n[...]\n\n".join(ch for _, ch in chosen)
