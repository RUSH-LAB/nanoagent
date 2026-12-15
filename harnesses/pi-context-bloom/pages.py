"""Locate relevant pages without putting an entire booklet into the conversation."""

import re
import sys
from functools import lru_cache
from io import BytesIO
from pathlib import Path

from rpc import serve
from screen import build, candidates


@lru_cache(maxsize=1)
def document(data, mode):
    from pypdf import PdfReader

    texts = [" ".join(p.extract_text().split()) for p in PdfReader(BytesIO(data)).pages]
    return texts, build(texts, mode)


def snippets(texts, search, index):
    pattern = re.compile(search, re.I)
    lines = [f"{len(texts)} physical pages"]
    for i in candidates(search, index, len(texts)):
        text = texts[i]
        for match in pattern.finditer(text):
            lines.append(f"{i+1}: {text[max(0, match.start()-35):match.end()+65]}")
    return "\n".join(lines)


def pages(pdf, select=None, search=None):
    from pypdf import PdfReader

    path = Path(pdf).resolve(strict=True)
    if not path.is_relative_to(Path.cwd()) or path.suffix.lower() != ".pdf":
        raise ValueError("Expected a workspace PDF")
    if search and select is None:
        texts, index = document(path.read_bytes(), sys.argv[1])
        return snippets(texts, search, index)
    book = PdfReader(path)
    count = len(book.pages)
    if select is not None:
        if search is not None or not select or any(type(i) is not int or not 1 <= i <= count for i in select):
            raise ValueError(f"Select pages 1 through {count} without search")
        return "\n".join(f"Page {i}\n{book.pages[i-1].extract_text()}" for i in sorted(set(select)))
    lines = [f"{count} physical pages"]
    for i, page in enumerate(book.pages, 1):
        text = " ".join(page.extract_text().split())
        lines.append(f"{i}: {text[:125]} ... {text[-55:]}")
    return "\n".join(lines)


if __name__ == "__main__":
    serve(pages, "pypdf page index. Use search for regex snippets OR select for full physical pages.",
          {"pdf": {"type": "string"}, "search": {"type": "string"},
           "select": {"type": "array", "items": {"type": "integer"}}}, ["pdf"])
