"""Turn uploaded files (.txt, .md, .pdf, .docx) into plain text."""
import io
import logging
import re

logging.getLogger("pypdf").setLevel(logging.ERROR)

SUPPORTED = ("txt", "md", "pdf", "docx")


def extension(name):
    return name.rsplit(".", 1)[-1].lower() if "." in name else ""


def to_text(name, data):
    """Return the text of an uploaded file. Raises ValueError with a readable message."""
    ext = extension(name)
    if ext in ("txt", "md"):
        try:
            return data.decode("utf-8-sig")
        except UnicodeDecodeError:
            raise ValueError(f"{name}: file must be UTF-8 text.")
    if ext == "pdf":
        from pypdf import PdfReader
        try:
            pages = [p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages]
        except Exception:
            raise ValueError(f"{name}: could not read this PDF.")
        # PDF text has no blank lines between paragraphs: treat a line ending a sentence as a paragraph end.
        text = "\n\n".join(re.sub(r"([.!?])[ \t]*\n", r"\1\n\n", p) for p in pages).strip()
        if not text:
            raise ValueError(f"{name}: no selectable text found (scanned PDF?).")
        return text
    if ext == "docx":
        from docx import Document
        try:
            return "\n\n".join(p.text for p in Document(io.BytesIO(data)).paragraphs)
        except Exception:
            raise ValueError(f"{name}: could not read this Word file.")
    raise ValueError(f"{name}: unsupported file type (use {', '.join(SUPPORTED)}).")
