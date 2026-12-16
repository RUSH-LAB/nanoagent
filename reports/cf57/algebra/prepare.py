# /// script
# requires-python = ">=3.13"
# dependencies = ["pypdfium2==5.15.2", "pillow==12.2.0"]
# ///
"""Prepare blinded Regents Algebra II response scans and independent score references."""

import hashlib
import json
import re
from pathlib import Path

import pypdfium2 as pdf

ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = ROOT / ".cache/regents-prepared/algebra"
TASK = ROOT / "tasks/regents-algebra-grading"
SOURCES = {"2025-06": "62025", "2025-08": "82025", "2026-01": "12026"}
# Source date, rating guide page and first page of each model response, in classroom packet order.
PACKETS = {
    "001": ("2025-06", 4, [5, 2, 7]),
    "002": ("2025-06", 10, [68, 73, 70, 71]),
    "003": ("2025-08", 9, [65, 60, 58, 64]),
    "004": ("2025-08", 12, [91, 85, 99]),
    "005": ("2026-01", 10, [80, 82, 84, 77, 81]),
    "006": ("2025-06", 6, [40, 37, 41, 38, 39]),
    "007": ("2025-08", 8, [54, 48, 57, 51]),
    "008": ("2026-01", 8, [50, 55, 47, 53, 56]),
    "009": ("2025-08", 7, [45, 42, 47, 43]),
    "010": ("2026-01", 11, [95, 87, 92, 97, 90]),
}


def save(page, path, bottom=0):
    bitmap = page.render(scale=2, crop=(0, bottom, 0, 0), grayscale=True)
    bitmap.to_pil().save(path)
    bitmap.close()


def responses(path):
    """A score on the first page starts a response. Continuations never carry another score."""
    with pdf.PdfDocument(path) as doc:
        for index in range(1, len(doc)):
            page = doc[index]
            textpage = page.get_textpage()
            text = textpage.get_text_range()
            (question,) = {int(q) for q in re.findall(r"Question (\d+)", text)}
            scores = re.findall(r"Score\s*(\d+):", text)
            if scores:
                (score,) = map(int, scores)
                # The long horizontal rule separates student work from the official rating box.
                (divider,) = [o.get_bounds() for o in page.get_objects(filter=[pdf.raw.FPDF_PAGEOBJ_PATH]) if o.get_bounds()[2] - o.get_bounds()[0] > 490 and o.get_bounds()[3] < 210]
                bottom = int(divider[1])
                top = textpage.get_charbox(text.index("Score"))[3]
                if not 8 < bottom - top < 16 or not 0 <= score <= 6:
                    raise ValueError(f"Unexpected score layout on {path} page {index + 1}")
                continued = "continued on the next page" in text
                yield index + 1, question, score, page, bottom, continued
            elif question == 37 and "Question 37 continued" in text:
                yield index + 1, question, None, page, 46, False
            else:
                raise ValueError(f"Unknown page layout on {path} page {index + 1}")


def prepare(date, suffix):
    source = ROOT / ".cache/regents" / date / "algebra-ii/scoring"
    directory = ARCHIVE / date
    directory.mkdir(parents=True, exist_ok=True)
    papers = {}
    pending = False
    for number, question, score, page, bottom, continued in responses(source / f"algtwo-{suffix}-mrs.pdf"):
        if pending != (score is None):
            raise ValueError(f"Unpaired page at {date} {number}")
        if score is not None:
            record = {"question": question, "score": score, "pages": []}
            papers[number] = record
        if record["question"] != question:
            raise ValueError("Question changed across pages")
        image = directory / f"{number}.png"
        save(page, image, bottom)
        record["pages"].append(image)
        pending = continued
    if pending or {p["question"] for p in papers.values()} != set(range(25, 38)):
        raise ValueError(f"Incomplete responses in {date}")
    return papers


def main():
    labels = {}
    for date, suffix in SOURCES.items():
        papers = prepare(date, suffix)
        metadata = {n: {**r, "pages": [p.name for p in r["pages"]]} for n, r in papers.items()}
        (ARCHIVE / date / "references.json").write_text(json.dumps(metadata, indent=2) + "\n")
        print(date, len(papers), "responses,", sum(len(r["pages"]) for r in papers.values()), "pages")
        source = ROOT / ".cache/regents" / date / "algebra-ii/scoring"
        with pdf.PdfDocument(source / f"algtwo-{suffix}-rg.pdf") as guide:
            for case, (session, rubric, starts) in PACKETS.items():
                if session != date:
                    continue
                target = TASK / "use-cases/files" / case
                target.mkdir(parents=True, exist_ok=True)
                save(guide[2], target / "rules.png")
                rubric_page = guide[rubric - 1]
                description = rubric_page.get_textpage().get_text_bounded()
                save(rubric_page, target / "rubric.png")
                for letter, start in zip("ABCDE", starts):
                    paper = papers[start]
                    if f"({paper['question']})" not in description:
                        raise ValueError(f"Incorrect rubric for {case} {letter}")
                    digest = hashlib.sha256()
                    for index, image in enumerate(paper["pages"], 1):
                        data = image.read_bytes()
                        digest.update(data)
                        (target / f"{letter}-{index}.png").write_bytes(data)
                    labels[digest.hexdigest()] = paper["score"]
    if len(labels) != sum(len(starts) for _, _, starts in PACKETS.values()):
        raise ValueError("Repeated paper")
    (TASK / "verifiers/ratings.json").write_text(json.dumps(labels, sort_keys=True, indent=2) + "\n")


if __name__ == "__main__":
    main()
