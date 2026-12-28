import pymupdf
from pathlib import Path


def extract_pdf_text(file_path: Path) -> list[dict]:

    pages = []

    with pymupdf.open(file_path) as document:

        if document.needs_pass:
            raise ValueError("Password-protected PDF is not supported")

        for page_number, page in enumerate(document, start=1):

            text = page.get_text().strip()

            if text:
                pages.append({
                    "page": page_number,
                    "text": text
                })

    return pages
