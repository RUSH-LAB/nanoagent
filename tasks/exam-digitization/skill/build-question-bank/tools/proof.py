"""Copy each referenced page once, preserving vector graphics, images and fonts."""

import io
import json
from pathlib import Path

from pypdf import PdfReader, PdfWriter


def export(directory, rows):
    writer = PdfWriter()
    for source in sorted({row["source"] for row in rows}):
        reader = PdfReader(directory / source)
        pages = {page for row in rows if row["source"] == source for page in row["pages"]}
        for page in sorted(pages):
            if not 1 <= page <= len(reader.pages):
                raise ValueError(f"Invalid page {page} in {source}")
            writer.add_page(reader.pages[page - 1])
    result = io.BytesIO()
    writer.write(result)
    return result.getvalue()


if __name__ == "__main__":
    bank = json.loads(Path("bank.json").read_text(encoding="utf-8-sig"))
    Path("proof.pdf").write_bytes(export(Path.cwd(), bank))
