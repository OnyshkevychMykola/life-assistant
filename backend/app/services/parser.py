"""Parse uploaded files (PDF, CSV, TXT) into raw text."""
import io
import pandas as pd
import pdfplumber


def parse_file(filename: str, content: bytes) -> str:
    ext = filename.rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        return _parse_pdf(content)
    if ext == "csv":
        return _parse_csv(content)
    return content.decode("utf-8", errors="replace")


def _parse_pdf(content: bytes) -> str:
    text_parts = []
    with pdfplumber.open(io.BytesIO(content)) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
    return "\n".join(text_parts)


def _parse_csv(content: bytes) -> str:
    df = pd.read_csv(io.BytesIO(content))
    return df.to_string(index=False)
