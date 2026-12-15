"""Locate relevant pages without putting an entire booklet into the conversation."""

import re
from pathlib import Path

from rpc import serve


def pages(pdf, select=None, search=None):
    from pypdf import PdfReader

    path = Path(pdf).resolve(strict=True)
    if not path.is_relative_to(Path.cwd()) or path.suffix.lower() != ".pdf":
        raise ValueError("Expected a workspace PDF")
    book = PdfReader(path)
    count = len(book.pages)
    if select is not None:
        if search is not None or not select or any(type(i) is not int or not 1 <= i <= count for i in select):
            raise ValueError(f"Select pages 1 through {count} without search")
        return "\n".join(f"Page {i}\n{book.pages[i-1].extract_text()}" for i in sorted(set(select)))
    pattern = re.compile(search, re.I) if search else None
    lines = [f"{count} physical pages"]
    for i, page in enumerate(book.pages, 1):
        text = " ".join(page.extract_text().split())
        if pattern:
            for match in pattern.finditer(text):
                lines.append(f"{i}: {text[max(0, match.start()-35):match.end()+65]}")
        else:
            lines.append(f"{i}: {text[:125]} ... {text[-55:]}")
    return "\n".join(lines)


if __name__ == "__main__":
    serve(pages, "pypdf page index. Use search for regex snippets OR select for full physical pages.",
          {"pdf": {"type": "string"}, "search": {"type": "string"},
           "select": {"type": "array", "items": {"type": "integer"}}}, ["pdf"])
