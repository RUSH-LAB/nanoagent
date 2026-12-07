"""The digest the skill asks for, computed by the skill's rules from the people and fields a case's prompt names and the
facts the input cannot give: verifiers/records/NNN.xml, what the live arXiv API answers for those people's family names around
the case's date (saved once when the task was built by nanoagent-taskgen/arxiv-daily-digest/fetch_records.py, outside this
repo; the agent queries the API itself), and the check of a run.
"""

import json
import re
import unicodedata
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

TASK = Path(__file__).resolve().parent.parent
ATOM, ARXIV = "{http://www.w3.org/2005/Atom}", "{http://arxiv.org/schemas/atom}"
# The skill's table: the words a person uses for a field, and the arXiv archive or category each means.
AREAS = {
    "computer science": "cs",
    "CS": "cs",
    "artificial intelligence": "cs.AI",
    "computational linguistics": "cs.CL",
    "NLP": "cs.CL",
    "computer vision": "cs.CV",
    "machine learning": "cs.LG",
    "robotics": "cs.RO",
    "software engineering": "cs.SE",
    "statistics": "stat",
    "statistical machine learning": "stat.ML",
    "electrical engineering": "eess",
    "audio and speech processing": "eess.AS",
    "image and video processing": "eess.IV",
    "signal processing": "eess.SP",
    "mathematics": "math",
    "math": "math",
    "astrophysics": "astro-ph",
    "quantum physics": "quant-ph",
    "condensed matter": "cond-mat",
    "quantitative biology": "q-bio",
    "economics": "econ",
}


def fold(text):
    """Accents removed and lowercased: NFKD, combining marks dropped."""
    return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)).lower()


def name_tokens(name):
    """A name's words after folding and deleting every character that is not a-z, 0-9 or a space."""
    return re.sub(r"[^a-z0-9 ]", "", fold(name)).split()


def name_matches(author, person):
    """The skill's name rule: same family name (last word), same given name (first word) in full, and the author's middle
    words, if any, have exactly the person's middle initials."""
    a, p = name_tokens(author), name_tokens(person)
    if len(a) < 2 or a[0] != p[0] or a[-1] != p[-1]:
        return False
    return not a[1:-1] or [w[0] for w in a[1:-1]] == [w[0] for w in p[1:-1]]


def in_areas(primary, areas):
    """The primary category is one of the areas, or its archive (the part before the dot) is."""
    return primary in areas or primary.split(".")[0] in areas


def on_date(record, date):
    """First version submitted on the date, in UTC."""
    return record["published"][:10] == date


def people_areas(people):
    """[(name, areas)] from the people a prompt names, [(name, [field, ...])], each field mapped by the skill's table."""
    return [(name, [AREAS[field] for field in fields]) for name, fields in people]


def records(path):
    """The papers of a saved feed of arXiv API entries."""
    return entries(ET.parse(path).getroot())


def entries(feed):
    """The papers of an arXiv API Atom feed, each {id, version, published, updated, title, authors, primary, categories}."""
    out = []
    for entry in feed.findall(ATOM + "entry"):
        arxiv_id, version = entry.find(ATOM + "id").text.rsplit("/", 1)[1].split("v")
        out.append(
            {
                "id": arxiv_id,
                "version": int(version),
                "published": entry.find(ATOM + "published").text,
                "updated": entry.find(ATOM + "updated").text,
                "title": entry.find(ATOM + "title").text,
                "authors": [author.find(ATOM + "name").text for author in entry.findall(ATOM + "author")],
                "primary": entry.find(ARXIV + "primary_category").get("term"),
                "categories": [category.get("term") for category in entry.findall(ATOM + "category")],
            }
        )
    return out


def title_line(title):
    return " ".join(title.split())


def folder(record, date):
    """docs/raw/<first author's family name>-<first three title words>-<id>-<date>."""
    family = name_tokens(record["authors"][0])[-1]
    words = re.sub(r"[^a-z0-9]+", " ", fold(record["title"])).split()[:3]
    return f"{family}-{'_'.join(words)}-{record['id']}-{date}"


def stamp(record):
    """The line arXiv stamps down the side of a version 1 PDF, e.g. arXiv:2501.01234v1  [cs.CL]  7 Jan 2025."""
    year, month, day = record["published"][:10].split("-")
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    return f"arXiv:{record['id']}v1  [{record['primary']}]  {int(day)} {months[int(month) - 1]} {year}"


def text_pdf(line):
    """A minimal valid one-page PDF, all text, whose one content stream (uncompressed) draws ``line``."""
    content = f"BT /F1 20 Tf 0 1 -1 0 32 232 Tm ({line})Tj ET"
    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        f"<< /Length {len(content)} >>\nstream\n{content}\nendstream",
        "<< /Type /Font /Subtype /Type1 /BaseFont /Times-Roman >>",
    ]
    out, offsets = "%PDF-1.4\n", []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n{body}\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n" + "".join(f"{offset:010d} 00000 n \n" for offset in offsets)
    return out + f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n"


def chosen(case, date, people):
    """The records of case NNN's digest papers on the date (YYYY-MM-DD), by id, for the people its prompt names."""
    people = people_areas(people)
    return sorted(
        (r for r in records(TASK / f"verifiers/records/{case}.xml") if on_date(r, date) and any(in_areas(r["primary"], areas) and any(name_matches(a, name) for a in r["authors"]) for name, areas in people)),
        key=lambda r: r["id"],
    )


def solve(case, date, people):
    """EXPECTED for case NNN on the date, for the people [(name, [field, ...])] its prompt names: the answer's lines and one right set of files, each paper's folder holding a text PDF
    with its version 1 stamp (any PDF stamped as version 1 of the paper is as right). Each paper is written as version 1 shows it:
    its title and authors on arxiv.org/abs/<id>v1, which the records (the latest version, in the API's form) cannot give, so they
    are held in first_versions.json, saved once from those pages when the task was built."""
    first = json.loads((TASK / "verifiers/first_versions.json").read_text(encoding="utf-8"))
    papers = [{**r, **first[r["id"]]} for r in chosen(case, date, people)]
    lines = [f"{r['id']} | {title_line(r['title'])} | {'; '.join(r['authors'])}" for r in papers] or ["No new papers"]
    return {"answer": lines, "files": {f"docs/raw/{folder(r, date)}/{r['id']}v1.pdf": text_pdf(stamp(r)) for r in papers}}


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def is_first_version_pdf(path, arxiv_id):
    """A PDF whose arXiv stamp, in one of its streams as it is or inflated, names version 1 of the paper."""
    data = path.read_bytes()
    if not data.startswith(b"%PDF-"):
        return False
    view, mark = memoryview(data), f"(arXiv:{arxiv_id}v1 ".encode()
    for match in re.finditer(rb"stream\r?\n", data):
        if mark in data[match.end() : data.find(b"endstream", match.end())]:
            return True
        try:
            if mark in zlib.decompressobj().decompress(view[match.end() :], 1 << 22):
                return True
        except zlib.error:
            continue
    return False


def check(run, expected):
    lines = expected["answer"]
    folders = {path.split("/")[2]: path.split("/")[3].removesuffix("v1.pdf") for path in expected["files"]}
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if got != lines:
        for i, (g, e) in enumerate(zip(got, lines)):
            if g != e:
                return {"correct": False, "reason": f"answer line {i + 1} is {g!r}, not {e!r}"}
        return {"correct": False, "reason": f"the answer has {len(got)} lines, not {len(lines)}: expected {lines!r}"}
    raw = Path(run) / "workspace/docs/raw"
    present = sorted(p.name for p in raw.iterdir()) if raw.is_dir() else []
    if present != sorted(folders):
        return {"correct": False, "reason": f"docs/raw holds {present!r}, not {sorted(folders)!r}"}
    for name, arxiv_id in sorted(folders.items()):
        pdf = raw / name / f"{arxiv_id}v1.pdf"
        if not pdf.is_file() or not is_first_version_pdf(pdf, arxiv_id):
            return {"correct": False, "reason": f"docs/raw/{name}/{arxiv_id}v1.pdf is missing or is not the PDF of version 1 of {arxiv_id}"}
    return {"correct": True, "reason": "the digest and every saved PDF are right"}
