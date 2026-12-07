"""Writes ce52-booklet-page-imposer's five cases: two of them start with a real multi-page PDF made with reportlab.
Checks that every plausible mistake changes some case's answer.

    uv run --no-project --with reportlab==4.4.4 --with pypdf==6.1.1 python make_cases.py <the task's folder>
"""
import json
import shutil
import sys
from pathlib import Path

from reportlab.lib.pagesizes import A5
from reportlab.pdfgen import canvas

TASK = Path(sys.argv[1])
sys.path.insert(0, str(TASK / "verifiers"))
from booklet import BLANK, answer, pdf_pages  # noqa: E402


def make_pdf(path, title, headings):
    """A PDF with one page per heading, each with a running title, the heading, some body text and a page number."""
    page = canvas.Canvas(str(path), pagesize=A5)
    page.setTitle(title)
    width, height = A5
    for number, heading in enumerate(headings, 1):
        page.setFont("Helvetica", 8)
        page.drawString(36, height - 30, title)
        page.setFont("Helvetica-Bold", 16)
        page.drawString(36, height - 70, heading)
        page.setFont("Helvetica", 10)
        for line in range(18):
            page.drawString(36, height - 100 - 16 * line, f"{heading}: notes and details, line {line + 1}.")
        page.setFont("Helvetica", 9)
        page.drawCentredString(width / 2, 24, str(number))
        page.showPage()
    page.save()


NEWSLETTER = ["Spring Newsletter", "From the Editor", "Calendar", "Garden Club", "Bake Sale Results", "Youth Group",
              "Volunteers Wanted", "Recipe Corner", "Book Club", "Photos", "Local History", "Puzzles", "Notices", "Contacts"]
MANUAL = ["Bench Grinder Owner's Manual", "Contents", "Introduction", "Specifications", "Safety Rules", "Electrical Safety",
          "Unpacking", "Parts List", "Mounting the Grinder", "Fitting the Eye Shields", "Adjusting the Tool Rests",
          "Wheel Inspection", "Starting and Stopping", "Grinding Basics", "Sharpening Chisels", "Sharpening Drill Bits",
          "Changing a Wheel", "Dressing a Wheel", "Cleaning", "Storage", "Troubleshooting", "Wiring Diagram",
          "Exploded View", "Spare Parts", "Accessories", "Warranty", "Service Centres", "Notes"]

# (what, the booklet's pages from the prompt and files, the PDF to write or None, prompt)
CASES = [
    ("a 10 page zine", lambda folder: list(range(1, 11)), None,
     "I've finished my zine, it's 10 pages, and I want to print it at home as a little folded booklet: print double sided, fold the stack in half and staple it. Which pages go on which side of each sheet?"),
    ("a newsletter PDF", lambda folder: list(range(1, pdf_pages(folder / "newsletter.pdf") + 1)), ("newsletter.pdf", "Parish Newsletter, Spring", NEWSLETTER),
     "Can you work out the print layout for our newsletter as a folded booklet? The PDF is attached. The office printer has no booklet mode, so I have to put the pages in the right order myself."),
    ("pages 5 to 16 of a manual PDF", lambda folder: list(range(5, 17)), ("manual.pdf", "Bench Grinder Owner's Manual", MANUAL),
     "For Saturday's workshop I only need the setup and safety part of the manual, pages 5 to 16 of the attached manual, as a small stapled booklet. How should I lay the pages out on the sheets?"),
    ("a 9 page recipe booklet with the inside front cover blank", lambda folder: [1, BLANK, *range(2, 10)], None,
     "My recipe booklet is 9 pages. I'd like the inside of the front cover left blank so the first recipe starts on a right hand page. How do I arrange the pages for printing it double sided and folding it?"),
    ("a 5 page chapbook", lambda folder: list(range(1, 6)), None,
     "Quick one: a 5 page poetry chapbook, folded and stapled. What's the page order on each sheet?"),
]

results = []
for number, (what, pages_of, pdf, prompt) in enumerate(CASES, 1):
    case = f"{number:03d}"
    folder = TASK / f"use-cases/files/{case}"
    shutil.rmtree(folder, ignore_errors=True)
    files = {}
    if pdf:
        name, title, headings = pdf
        folder.mkdir(parents=True)
        make_pdf(folder / name, title, headings)
        files = {name: f"use-cases/files/{case}/{name}"}
    pages = pages_of(folder)
    results.append(pages)
    print(case, answer(pages))
    (TASK / f"use-cases/{case}.json").write_text(json.dumps({"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", **({"files": files} if files else {})}, indent=2) + "\n", encoding="utf-8")
    pdf_line = f'PAGES = list(range(1, pdf_pages(CASES / "files/{case}/{pdf[0]}") + 1))' if number == 2 else f"PAGES = {pages_of(folder)!r}".replace(repr(BLANK), "BLANK")
    imports = "from booklet import CASES, answer, check_answer, pdf_pages" if number == 2 else ("from booklet import BLANK, answer, check_answer" if BLANK in pages else "from booklet import answer, check_answer")
    (TASK / f"verifiers/verifier_{case}.py").write_text(f'''"""Use case {case} of ce52-booklet-page-imposer: {what}, its pages in reading order."""

{imports}

{pdf_line}
EXPECTED = answer(PAGES)


def check(run):
    return check_answer(run, PAGES)
''', encoding="utf-8")


# Each plausible mistake, as the booklet's pages it lays out, must change some case's answer.
def blanks_before_back_cover(pages):
    blanks = (-len(pages)) % 4
    return pages[:-1] + [BLANK] * blanks + pages[-1:] if blanks else pages


def numbered_from_one(pages):
    return [index + 1 if page != BLANK else BLANK for index, page in enumerate(pages)]


def no_inserted_blank(pages):
    return [page for page in pages if page != BLANK]


def blanks_at_start(pages):
    return [BLANK] * ((-len(pages)) % 4) + pages


for mistake in (blanks_before_back_cover, numbered_from_one, no_inserted_blank, blanks_at_start):
    changed = [f"{number:03d}" for number, pages in enumerate(results, 1) if answer(mistake(pages)) != answer(pages)]
    print(f"{mistake.__name__} changes cases {changed}")
    assert changed, mistake.__name__
# Left and right swapped on a side: every case has a blank or a page on both halves of each side, never the same.
assert all(line.split(": ")[1].split()[0] != line.split(": ")[1].split()[1] or "blank" in line for pages in results for line in answer(pages))
