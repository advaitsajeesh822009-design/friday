"""Read text from common document formats for Friday's local document Q&A."""
from pathlib import Path
import csv
import io
import json

MAX_BYTES = 15 * 1024 * 1024
MAX_CHARS = 60000
SUPPORTED = {".txt", ".md", ".csv", ".json", ".pdf", ".docx", ".xlsx", ".pptx"}


def extract_text(filename, data):
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED:
        raise ValueError("Unsupported file type. Use TXT, Markdown, CSV, JSON, PDF, DOCX, XLSX, or PPTX.")
    if len(data) > MAX_BYTES:
        raise ValueError("That file is larger than 15 MB. Please choose a smaller file.")
    if suffix in (".txt", ".md"):
        text = data.decode("utf-8-sig", errors="replace")
    elif suffix == ".csv":
        raw = data.decode("utf-8-sig", errors="replace")
        rows = csv.reader(io.StringIO(raw))
        text = "\n".join(" | ".join(cell for cell in row) for row in rows)
    elif suffix == ".json":
        obj = json.loads(data.decode("utf-8-sig"))
        text = json.dumps(obj, ensure_ascii=False, indent=2)
    elif suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ValueError("PDF support is missing. Run run.bat again to install dependencies.") from exc
        reader = PdfReader(io.BytesIO(data))
        text = "\n\n".join(page.extract_text() or "" for page in reader.pages)
    elif suffix == ".docx":
        try:
            from docx import Document
        except ImportError as exc:
            raise ValueError("DOCX support is missing. Run run.bat again to install dependencies.") from exc
        doc = Document(io.BytesIO(data))
        parts = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text.replace("\n", " ") for cell in row.cells))
        text = "\n".join(parts)
    elif suffix == ".xlsx":
        try:
            import openpyxl
        except ImportError as exc:
            raise ValueError("XLSX support is missing. Run run.bat again to install dependencies.") from exc
        book = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        parts = []
        for sheet in book.worksheets:
            parts.append(f"[Sheet: {sheet.title}]")
            for row in sheet.iter_rows(values_only=True):
                values = [str(v) if v is not None else "" for v in row]
                if any(values): parts.append(" | ".join(values))
        text = "\n".join(parts)
        book.close()
    elif suffix == ".pptx":
        try:
            from pptx import Presentation
        except ImportError as exc:
            raise ValueError("PPTX support is missing. Run run.bat again to install dependencies.") from exc
        deck = Presentation(io.BytesIO(data))
        parts = []
        for number, slide in enumerate(deck.slides, 1):
            parts.append(f"[Slide {number}]")
            for shape in slide.shapes:
                if getattr(shape, "has_text_frame", False) and shape.text.strip():
                    parts.append(shape.text)
                if getattr(shape, "has_table", False):
                    for row in shape.table.rows:
                        parts.append(" | ".join(cell.text for cell in row.cells))
        text = "\n".join(parts)
    else:
        raise ValueError("Unsupported file type.")
    text = text.replace("\x00", "").strip()
    if not text:
        raise ValueError("I couldn't find readable text in that file. Scanned PDFs may need OCR first.")
    was_trimmed = len(text) > MAX_CHARS
    text = text[:MAX_CHARS]
    if was_trimmed:
        text += "\n\n[Document text truncated at 60,000 characters.]"
    return text
