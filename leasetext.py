"""leasetext.py - split pasted lease text into clauses (one per numbered line or paragraph)."""
import re

NUMBERED = re.compile(r"^\s*(?:\d+(?:\.\d+)*[.)]?|[A-Za-z][.)]|[-*•])\s+")


def split_clauses(text, min_words=4):
    """A new clause starts at a numbered/bulleted line or after a blank line.
    Very short fragments (headings such as 'RENT') are dropped."""
    clauses, cur = [], []
    def flush():
        if cur:
            clauses.append(" ".join(cur).strip())
            cur.clear()
    for line in text.splitlines():
        if not line.strip():
            flush()
            continue
        if NUMBERED.match(line):
            flush()
            line = NUMBERED.sub("", line, count=1)
        cur.append(line.strip())
    flush()
    return [c for c in clauses if len(c.split()) >= min_words]


def read_upload(name, data):
    """Text from an uploaded .txt or text-based .pdf (scanned PDFs have no text and need OCR, not built)."""
    if name.lower().endswith(".pdf"):
        import io
        from pypdf import PdfReader
        return "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(data)).pages)
    return data.decode("utf-8", errors="replace")
