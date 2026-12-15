# /// script
# requires-python = ">=3.13"
# dependencies = ["pypdf==7.3.0"]
# ///
"""Install checksum-pinned Regents inputs locally. Run from the repository root."""

import hashlib
import io
import json
from pathlib import Path

from pypdf import PdfReader, PdfWriter

from fetch_ela import BOOKLETS, verified_booklet

TASK = Path("tasks/exam-digitization")


def main():
    sources = json.loads((TASK / "verifiers/regents.json").read_text())
    for case, source in sources.items():
        path = source["path"]
        url = f"https://www.nysedregents.org/{path}"
        cache = Path(".cache/regents/digitization") / Path(path).name
        if path.startswith("hsela/"):
            (date,) = [date for date, name, _, _ in BOOKLETS if path == f"hsela/{name}"]
            cache = Path(".cache/regents") / date / "ela/exam" / Path(path).name
        data = verified_booklet(cache, url, source["sha256"])
        if "pages" in source:
            reader = PdfReader(io.BytesIO(data))
            writer = PdfWriter()
            for page in source["pages"]:
                writer.add_page(reader.pages[page - 1])
            excerpt = io.BytesIO()
            writer.write(excerpt)
            data = excerpt.getvalue()
            if hashlib.sha256(data).hexdigest() != source["excerpt_sha256"]:
                raise ValueError(f"Unexpected page extraction for {url}")
        dest = TASK / "use-cases/files" / case / "regents.pdf"
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            if dest.read_bytes() != data:
                raise ValueError(f"{dest} differs from the verified exam")
        else:
            dest.write_bytes(data)


if __name__ == "__main__":
    main()
