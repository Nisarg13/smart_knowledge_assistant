from pathlib import Path
import pdfplumber
import markdown as md

ALLOWED_EXTS = {".pdf", ".txt", ".md"}

def validate_extension(path: Path):
    if path.suffix.lower() not in ALLOWED_EXTS:
        raise ValueError("Unsupported file type. Allowed: PDF, TXT, MD")

def load_text_from_file(path: Path) -> str:
    """
    Load text from PDF / TXT / MD files.
    - PDF: extracts text from each page with pdfplumber
    - MD:  converts Markdown to HTML then strips tags (simple)
    - TXT: reads as UTF-8 (ignore errors)
    """
    validate_extension(path)
    if path.suffix.lower() == ".pdf":
        text = []
        with pdfplumber.open(path) as pdf:
            for p in pdf.pages:
                text.append(p.extract_text() or "")
        return "\n".join(text)
    elif path.suffix.lower() == ".md":
        html = md.markdown(path.read_text(encoding="utf-8"))
        # naive strip tags
        import re
        return re.sub('<[^<]+?>', '', html)
    else:
        return path.read_text(encoding="utf-8", errors="ignore")
