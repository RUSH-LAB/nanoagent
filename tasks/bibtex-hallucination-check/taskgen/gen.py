"""Generates use-cases/files/NNN/{reference,raw}.bib for bibtex-hallucination-check, with intended labels in labels_NNN.json."""

import copy
import json
import random
import sys
import unicodedata
from pathlib import Path

TASK = Path(sys.argv[1])
OUT = Path(sys.argv[2])

GIVEN = ["John", "Maria", "Wei", "Aisha", "Daniel", "Sofia", "Hiroshi", "Elena", "Tomás", "Chloé", "Lukas", "Priya",
         "Mateo", "Ingrid", "Kofi", "Hannah", "Rafael", "Zoë", "Arjun", "Clara", "Jean-Paul", "Mei-Ling", "Oskar",
         "Fatima", "Nikolai", "Amélie", "Samuel", "Yuki", "Andrés", "Leila", "Marcus", "Noor", "Pavel", "Rosa",
         "Henrik", "Isabel", "Kwame", "Lucía", "Emil", "Ana-Maria", "Thomas", "Grace", "Björn", "Irene", "Dmitri",
         "Esther", "Felix", "Ming", "Olga", "Peter", "Ruth", "Stefan", "Teresa", "Victor", "Wen", "Xavier", "Yara"]
MIDDLE = ["A.", "B.", "C.", "D.", "E.", "J.", "K.", "L.", "M.", "R.", "S.", "T.", "Ann", "Lee", "Marie", "James", "Paul"]
FAMILY = ["Smith", "Chen", "Okafor", "Novak", "Haddad", "Lindqvist", "Tanaka", "Moreau", "Kowalski", "Patel",
          "Fischer", "Rossi", "Nakamura", "Osei", "Petrov", "Larsen", "Gupta", "Brennan", "Ibrahim", "Kim", "Silva",
          "Weber", "Yilmaz", "Andersson", "Mensah", "Costa", "Hughes", "Volkov", "Sato", "Nguyen", "Romero", "Kaur",
          "Becker", "Duarte", "Eriksen", "Fontaine", "Gallagher", "Horvat", "Iyer", "Jensen", "Kruger", "Lambert",
          "Müller", "Gonçalves", "Šimić", "Jäger", "Núñez", "Böhm", "Dvořák", "Pérez", "Çelik", "Ferré", "Ruíz", "Kühn"]
PARTICLE = ["van der Berg", "de la Cruz", "von Hohenberg", "da Silva", "di Marco", "van Dijk", "le Roux", "de Vries",
            "van den Heuvel", "dos Santos", "von Ahlen", "de León"]
TWO_WORD = ["García Márquez", "Lloyd Webber", "Ortega Ruiz", "Bonham Carter", "Martín Gómez"]

DOMAINS = {
    "ml": {
        "acr": ["GRAFT", "SPARK", "LUMEN", "TIDE", "ORBIT", "MOSAIC", "PRISM", "ECHO", "NOVA", "QUILL", "RIVET", "HALO"],
        "adj": ["Sparse", "Contrastive", "Hierarchical", "Robust", "Efficient", "Adaptive", "Calibrated", "Causal",
                "Federated", "Multilingual", "Gradient-Free", "Low-Rank", "Self-Supervised", "Probabilistic", "Scalable"],
        "noun": ["Attention", "Adapters", "Transformers", "Embeddings", "Retrieval", "Distillation", "Planning",
                 "Reward Models", "Graph Networks", "Tokenizers", "Mixtures of Experts", "Diffusion Models"],
        "task": ["Low-Resource Translation", "Code Generation", "Long-Document Summarization", "Tabular Prediction",
                 "Speech Recognition", "Molecule Design", "Question Answering", "Image Segmentation",
                 "Continual Learning", "Theorem Proving", "Dialogue State Tracking", "Anomaly Detection"],
        "journal": ["Journal of Applied Learning Systems", "Transactions on Neural Computation and Inference",
                    "Machine Reasoning Review", "Journal of Statistical Learning Research", "Computational Intelligence Letters",
                    "Data \\& Knowledge Engineering Quarterly"],
        "conf": ["International Conference on Representation Methods", "Workshop on Efficient Language Systems",
                 "Conference on Learning and Inference", "Symposium on Automated Reasoning and Learning",
                 "Annual Meeting on Computational Language"],
        "publisher": ["Halvorsen Academic Press", "Northgate Scientific"],
        "school": ["University of Eastmoor", "Riverside Institute of Technology"],
    },
    "eco": {
        "acr": ["FLORA", "TERRA", "AQUA", "RIPARIA"],
        "adj": ["Seasonal", "Long-Term", "Spatial", "Experimental", "Comparative", "Regional", "Microbial",
                "Functional", "Phylogenetic", "Climate-Driven", "Landscape-Scale", "Nocturnal"],
        "noun": ["Dynamics", "Turnover", "Dispersal", "Diversity", "Resilience", "Nutrient Cycling", "Pollination",
                 "Recruitment", "Foraging Behaviour", "Population Structure"],
        "task": ["Alpine Meadows", "Tropical Peat Swamps", "Coastal Kelp Forests", "Boreal Wetlands",
                 "Urban Green Spaces", "Mediterranean Shrublands", "Coral Reef Fishes", "Montane Amphibians",
                 "Temperate Grasslands", "Arctic Tundra Soils"],
        "journal": ["Journal of Field Ecology", "Ecology \\& Evolutionary Dynamics", "Annals of Biodiversity Research",
                    "Freshwater and Marine Systems", "Global Change Biology Letters", "Oecologia Nova"],
        "conf": ["International Congress of Landscape Ecology", "Symposium on Biodiversity Monitoring",
                 "Conference on Ecological Modelling"],
        "publisher": ["Greenleaf University Press", "Brackwater Academic"],
        "school": ["University of Northfell", "Coastal State University"],
    },
    "mat": {
        "acr": ["PEROV", "MXENE", "GRAPHX"],
        "adj": ["Ultrathin", "Porous", "Doped", "Amorphous", "Layered", "High-Entropy", "Flexible", "Thermally Stable",
                "Self-Healing", "Nanostructured"],
        "noun": ["Electrodes", "Catalysts", "Membranes", "Coatings", "Thin Films", "Alloys", "Polymer Composites",
                 "Solid Electrolytes", "Quantum Dots"],
        "task": ["Sodium-Ion Batteries", "Water Splitting", "Carbon Capture", "Flexible Electronics",
                 "Corrosion Protection", "Solar Cells", "Hydrogen Storage", "Thermoelectric Conversion"],
        "journal": ["Journal of Advanced Materials Chemistry", "Materials Interfaces Letters", "Solid State Ionics Review",
                    "Applied Surface Engineering", "Energy \\& Materials Science"],
        "conf": ["International Conference on Functional Materials", "Symposium on Energy Storage Materials"],
        "publisher": ["Ironbridge Science", "Kestrel Technical Press"],
        "school": ["Lakeshore Polytechnic University", "University of Westbrook"],
    },
    "hist": {
        "acr": [],
        "adj": ["Maritime", "Rural", "Colonial", "Medieval", "Industrial", "Monastic", "Merchant", "Civic",
                "Vernacular", "Imperial"],
        "noun": ["Networks", "Archives", "Households", "Guilds", "Pilgrimage", "Literacy", "Credit", "Festivals",
                 "Printing", "Cartography"],
        "task": ["the Baltic Ports", "Early Modern Lisbon", "the Hanseatic Towns", "Late Ottoman Salonica",
                 "Eighteenth-Century Leiden", "the Adriatic Coast", "Restoration London", "Habsburg Bohemia"],
        "journal": ["Journal of Social History Studies", "Past \\& Present Review", "Annals of Urban History",
                    "Mediterranean Historical Quarterly"],
        "conf": ["Conference of the Society for Early Modern Studies", "Colloquium on Medieval Economies"],
        "publisher": ["Ashgrove University Press", "Harrowgate Academic", "Linden House Publishers", "Thornfield Press"],
        "school": ["University of Kingsmere", "Elmhurst College", "University of Saint Brennan"],
    },
}
PREFIX = {}


def title_of(rng, dom):
    d = DOMAINS[dom]
    form = rng.randrange(4)
    if form == 0 and d["acr"]:
        return f"{rng.choice(d['acr'])}: {rng.choice(d['adj'])} {rng.choice(d['noun'])} for {rng.choice(d['task'])}"
    if form == 1:
        return f"{rng.choice(d['adj'])} {rng.choice(d['noun'])} in {rng.choice(d['task'])}"
    if form == 2:
        return f"On the {rng.choice(d['noun'])} of {rng.choice(d['task'])}"
    return f"{rng.choice(d['noun'])} and {rng.choice(d['noun'])} in {rng.choice(d['task'])}: {rng.choice(d['adj'])} Evidence"


def person(rng, allow_particle=True):
    r = rng.random()
    if allow_particle and r < 0.12:
        family = rng.choice(PARTICLE)
    elif r < 0.17:
        family = rng.choice(TWO_WORD)
    else:
        family = rng.choice(FAMILY)
    given = [rng.choice(GIVEN)]
    if rng.random() < 0.35:
        given.append(rng.choice(MIDDLE))
    return {"given": given, "family": family}


def make_record(rng, dom, kind, n):
    d = DOMAINS[dom]
    rec = {"type": kind, "authors": [person(rng) for _ in range(rng.choice([1, 2, 2, 3, 3, 4, 5, 6]))],
           "title": title_of(rng, dom), "year": rng.randint(2004, 2024)}
    if kind == "article":
        j = rng.choice(d["journal"])
        rec["journal"] = j
        if rng.random() < 0.9:
            rec["volume"] = rng.randint(3, 64)
        if rng.random() < 0.6:
            rec["number"] = rng.randint(1, 12)
        if rng.random() < 0.85:
            rec["pages"] = pages(rng)
        if rng.random() < 0.3:
            rec["month"] = rng.randint(1, 12)
        if rng.random() < 0.8:
            rec["doi"] = doi(rng, j, rec["year"], n)
    elif kind == "inproceedings":
        rec["booktitle"] = f"Proceedings of the {ordinal(rng.randint(2, 40))} {rng.choice(d['conf'])}"
        if rng.random() < 0.8:
            rec["pages"] = pages(rng, small=True)
        if rng.random() < 0.4:
            rec["publisher"] = rng.choice(d["publisher"])
        if rng.random() < 0.3:
            rec["month"] = rng.randint(1, 12)
        if rng.random() < 0.6:
            rec["doi"] = doi(rng, rec["booktitle"], rec["year"], n)
    elif kind == "book":
        rec["authors"] = rec["authors"][: rng.choice([1, 1, 2, 3])]
        rec["title"] = rec["title"].replace(": ", ": A Study of ", 1) if rng.random() < 0.3 else rec["title"]
        rec["publisher"] = rng.choice(d["publisher"])
        if rng.random() < 0.8:
            rec["isbn"] = isbn(rng)
        if rng.random() < 0.3:
            rec["doi"] = doi(rng, rec["publisher"], rec["year"], n)
    elif kind == "phdthesis":
        rec["authors"] = rec["authors"][:1]
        rec["school"] = rng.choice(d["school"])
        if rng.random() < 0.4:
            rec["month"] = rng.randint(1, 12)
        if rng.random() < 0.3:
            rec["doi"] = doi(rng, rec["school"], rec["year"], n)
    return rec


def ordinal(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def pages(rng, small=False):
    if not small and rng.random() < 0.08:
        return (f"e{rng.randint(1000000, 1009999)}",)
    start = rng.randint(1, 400) if small else rng.choice([rng.randint(1, 300), rng.randint(300, 2900)])
    return (str(start), str(start + rng.randint(6, 24)))


def doi(rng, venue, year, n):
    if venue not in PREFIX:
        PREFIX[venue] = (rng.randint(1000, 9999), "".join(w[0] for w in venue.replace("\\&", "").split() if w[0].isupper()).lower())
    p, ab = PREFIX[venue]
    return f"10.{p}/{ab}.{year}.{rng.randint(10, 9999):04d}"


def isbn(rng):
    digits = f"978{rng.randint(0, 1)}{rng.randint(100000000, 999999999)}"[:13]
    return f"{digits[:3]}-{digits[3]}-{digits[4:8]}-{digits[8:12]}-{digits[12]}"


COMB = {"́": "'", "̀": "`", "̂": "^", "̈": '"', "̃": "~", "̧": "c", "̌": "v", "̊": "r"}


def latex(text, style):
    """Accented letters as LaTeX commands in the given style (0 unicode, 1 {\\"u}, 2 \\"{u}, 3 \\"u)."""
    if style == 0:
        return text
    out = []
    for ch in text:
        decomposed = unicodedata.normalize("NFD", ch)
        if len(decomposed) == 2 and decomposed[1] in COMB and COMB[decomposed[1]] != "r":
            base, cmd = decomposed[0], COMB[decomposed[1]]
            if cmd.isalpha():
                out.append([None, f"{{\\{cmd} {base}}}", f"\\{cmd}{{{base}}}", f"\\{cmd}{{{base}}}"][style])
            else:
                out.append([None, f"{{\\{cmd}{base}}}", f"\\{cmd}{{{base}}}", f"\\{cmd}{base}"][style])
        else:
            out.append(ch)
    return "".join(out)


def initials_of(given, style):
    pieces = []
    for g in given:
        for part in g.replace(".", "").split("-"):
            pieces.append(part[0])
    if style == "dots":
        out = []
        for g in given:
            parts = g.replace(".", "").split("-")
            out.append("-".join(p[0] + "." for p in parts))
        return " ".join(out)
    return "".join(p + "." for p in pieces)


def render_name(p, form, gstyle, astyle):
    if gstyle == "full":
        given = " ".join(p["given"])
    else:
        given = initials_of(p["given"], gstyle)
    family = p["family"]
    if not p["given"]:
        return latex(family, astyle)
    if form == "first" and " " in family and not family[0].islower():
        family = "{" + family + "}"
    given, family = latex(given, astyle), latex(family, astyle)
    return f"{family}, {given}" if form == "last" else f"{given} {family}"


def render_title(t, style, rng):
    if style == "plain":
        return t
    if style == "double":
        return "{" + t + "}"
    if style == "sentence":
        words = t.split(" ")
        out = []
        for i, w in enumerate(words):
            if w.isupper() and len(w) > 1:
                out.append("{" + w + "}")
            elif i == 0:
                out.append(w)
            else:
                out.append(w.lower())
        return " ".join(out)
    if style == "wrap":
        words = t.split(" ")
        cut = rng.randrange(1, len(words))
        return " ".join(words[:cut]) + "\n      " + " ".join(words[cut:])
    if style == "upper":
        return t.upper()
    return t


def render_pages(pg, style):
    if len(pg) == 1:
        return pg[0]
    s, e = pg
    if style == "abbrev" and len(s) == len(e) and len(s) >= 3:
        k = 0
        while k < len(s) - 1 and s[k] == e[k]:
            k += 1
        return f"{s}--{e[k:]}"
    return {"dd": f"{s}--{e}", "d": f"{s}-{e}", "sp": f"{s} -- {e}", "en": f"{s}–{e}", "abbrev": f"{s}--{e}"}[style]


def render_doi(dv, style):
    return {"plain": dv, "url": f"https://doi.org/{dv}", "dx": f"http://dx.doi.org/{dv}", "pre": f"doi:{dv}",
            "upper": dv.upper()}[style]


MONTHN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def style_of(rng, house=False):
    if house:
        return {"form": "last", "gstyle": "full", "astyle": 1, "title": "double", "delim": "brace", "yearbare": False,
                "pages": "dd", "doi": "plain", "month": "macro", "fieldcase": "lower", "typecase": "lower",
                "shuffle": False, "trailing": True, "indent": "  "}
    return {"form": rng.choice(["last", "first", "first"]), "gstyle": rng.choice(["full", "full", "dots", "tight"]),
            "astyle": rng.choice([0, 0, 1, 2, 3]), "title": rng.choice(["plain", "double", "sentence", "plain"]),
            "delim": rng.choice(["brace", "brace", "quote"]), "yearbare": rng.random() < 0.5,
            "pages": rng.choice(["dd", "dd", "d", "sp", "en"]), "doi": rng.choice(["plain", "plain", "url", "upper", "pre"]),
            "month": rng.choice(["macro", "num", "name"]), "fieldcase": rng.choice(["lower", "lower", "title"]),
            "typecase": rng.choice(["lower", "lower", "lower", "upper", "title"]), "shuffle": rng.random() < 0.3,
            "trailing": rng.random() < 0.5, "indent": rng.choice(["  ", "    ", "\t"])}


ORDER = ["author", "title", "journal", "booktitle", "school", "publisher", "year", "month", "volume", "number", "pages", "isbn", "doi"]


def render(rec, key, st, rng, macros=None, extra=None, drop=(), kind=None, override=None):
    """BibTeX text of rec. macros: {venue text: macro name} usable for journal/booktitle. override: {field: raw text}."""
    macros = macros or {}
    kind = kind or rec["type"]
    kind_txt = {"lower": kind, "upper": kind.upper(), "title": kind.capitalize()}[st["typecase"]]
    gen = {}
    names = []
    for i, p in enumerate(rec["authors"]):
        names.append(render_name(p, st["form"], st["gstyle"], st["astyle"]))
    gen["author"] = ("t", " and ".join(names))
    gen["title"] = ("t", latex(render_title(rec["title"], st["title"], rng), st["astyle"]))
    for f in ("journal", "booktitle", "school", "publisher"):
        if f in rec:
            v = rec[f]
            if v in macros:
                gen[f] = ("m", macros[v])
            elif f == "booktitle" and "Proceedings of the " in macros and v.startswith("Proceedings of the "):
                gen[f] = ("cat", macros["Proceedings of the "], v[len("Proceedings of the "):])
            else:
                gen[f] = ("t", v)
    gen["year"] = ("n", str(rec["year"])) if st["yearbare"] else ("t", str(rec["year"]))
    if "month" in rec:
        m = rec["month"]
        gen["month"] = {"macro": ("m", MONTHN[m - 1][:3].lower()), "num": ("t", str(m)), "name": ("t", MONTHN[m - 1])}[st["month"]]
    for f in ("volume", "number"):
        if f in rec:
            gen[f] = ("n", str(rec[f])) if st["yearbare"] else ("t", str(rec[f]))
    if "pages" in rec:
        gen["pages"] = ("t", render_pages(rec["pages"], st["pages"]))
    if "isbn" in rec:
        gen["isbn"] = ("t", rec["isbn"] if st["delim"] == "brace" else rec["isbn"].replace("-", ""))
    if "doi" in rec:
        gen["doi"] = ("t", render_doi(rec["doi"], st["doi"]))
    for f in drop:
        gen.pop(f, None)
    for f, v in (override or {}).items():
        gen[f] = ("raw", v)
    order = [f for f in ORDER if f in gen] + [f for f in gen if f not in ORDER]
    if st["shuffle"]:
        rng.shuffle(order)
    lines = []
    for f in order:
        lines.append((f, fmt(gen[f], st)))
    for f, v in (extra or {}).items():
        lines.insert(rng.randint(1, len(lines)), (f, "{" + v + "}"))
    body = []
    for i, (f, v) in enumerate(lines):
        name = f.capitalize() if st["fieldcase"] == "title" else f
        comma = "," if (i < len(lines) - 1 or st["trailing"]) else ""
        body.append(f"{st['indent']}{name} = {v}{comma}")
    return f"@{kind_txt}{{{key},\n" + "\n".join(body) + "\n}\n"


def fmt(item, st):
    if item[0] == "m":
        return item[1]
    if item[0] == "n":
        return item[1]
    if item[0] == "raw":
        return item[1]
    if item[0] == "cat":
        return f'{item[1]} # "{item[2]}"' if st["delim"] == "quote" else f"{item[1]} # {{{item[2]}}}"
    v = item[1]
    if st["delim"] == "quote" and '"' not in v:
        return f'"{v}"'
    return "{" + v + "}"


def keyof(rec, rng, taken):
    fam = rec["authors"][0]["family"].split()[-1]
    fam = unicodedata.normalize("NFD", fam).encode("ascii", "ignore").decode()
    word = [w for w in rec["title"].replace(":", "").split() if len(w) > 3][0].lower()
    word = "".join(c for c in word if c.isalpha())
    base = f"{fam.lower()}{rec['year']}{word}"
    k, i = base, 0
    while k.lower() in taken:
        i += 1
        k = base + "abcdefgh"[i]
    taken.add(k.lower())
    return k


def mutate(kind, rec, refs, rng):
    """A copy of rec changed by one near-miss of kind, or None if rec cannot take it."""
    r = copy.deepcopy(rec)
    a = r["authors"]
    if kind == "author_family":
        i = rng.randrange(len(a))
        fam = a[i]["family"]
        if fam in PARTICLE:
            a[i]["family"] = fam.split()[-1]  # the particle dropped: a different family name in the schema
        else:
            j = rng.randrange(1, len(fam))
            ch = "aeiou"[(("aeiou".find(fam[j]) + 1) % 5)] if fam[j] in "aeiou" else ("e" if fam[j] != "e" else "a")
            a[i]["family"] = fam[:j] + ch + fam[j + 1:]
    elif kind == "author_initial":
        i = rng.randrange(len(a))
        if len(a[i]["given"]) > 1:
            a[i]["given"] = a[i]["given"][:1]
        else:
            a[i]["given"] = a[i]["given"] + [rng.choice(MIDDLE)]
    elif kind == "author_order":
        if len(a) < 2:
            return None
        i = rng.randrange(len(a) - 1)
        if a[i]["family"] == a[i + 1]["family"]:
            return None
        a[i], a[i + 1] = a[i + 1], a[i]
    elif kind == "author_drop":
        if len(a) < 2:
            return None
        del a[rng.randrange(len(a))]
    elif kind == "year":
        r["year"] += rng.choice([-1, 1])
    elif kind == "venue":
        field = {"article": "journal", "inproceedings": "booktitle", "book": "publisher", "phdthesis": "school"}[r["type"]]
        others = sorted({x[field] for x in refs if x["type"] == r["type"] and x[field] != r[field]})
        if not others:
            return None
        r[field] = rng.choice(others)
    elif kind == "doi_other":
        others = [x for x in refs if "doi" in x and x is not rec and x.get("doi") != r.get("doi")]
        if "doi" not in r or not others:
            return None
        r["doi"] = rng.choice(others)["doi"]
    elif kind == "title":
        words = r["title"].split(" ")
        swaps = {"Networks": "Network", "Models": "Model", "for": "in", "in": "for", "of": "for", "and": "or",
                 "Learning": "Training", "Evidence": "Results", "Dynamics": "Structure", "Robust": "Reliable",
                 "Efficient": "Effective", "Diversity": "Richness", "the": "a"}
        idx = [i for i, w in enumerate(words) if w in swaps]
        if not idx:
            return None
        i = rng.choice(idx)
        words[i] = swaps[words[i]]
        r["title"] = " ".join(words)
    elif kind == "pages":
        if "pages" not in r or len(r["pages"]) != 2:
            return None
        s, e = r["pages"]
        r["pages"] = (s, str(int(e) + rng.choice([-2, -1, 1, 3])))
    elif kind == "volume":
        if "volume" not in r:
            return None
        r["volume"] += rng.choice([-1, 1])
    else:
        raise ValueError(kind)
    return r


ORGS = {"ml": "Consortium for Language and Speech Resources", "eco": "Northfell Wetland and Coastal Survey",
        "mat": "Battery Materials and Interfaces Consortium", "hist": "Society for Maritime and Port History"}


def build(case, seed, dom, n_ref, mix, forced, preamble=""):
    rng = random.Random(seed)
    PREFIX.clear()
    kinds = [k for k, w in mix.items() for _ in range(w)]
    refs = [make_record(rng, dom, rng.choice(kinds), i) for i in range(n_ref)]
    twins = []
    for base in rng.sample([r for r in refs if r["type"] == "inproceedings"], 3):
        j = copy.deepcopy(base)
        j["type"] = "article"
        j.pop("booktitle")
        j.pop("publisher", None)
        j["journal"] = rng.choice(DOMAINS[dom]["journal"])
        j["year"] = base["year"] + rng.choice([1, 2])
        j["volume"] = rng.randint(3, 64)
        j["pages"] = pages(rng)
        j["doi"] = doi(rng, j["journal"], j["year"], 0)
        j.pop("month", None)
        at = rng.randint(0, len(refs))
        refs.insert(at, j)
        twins.append((base, j) if refs.index(base) < refs.index(j) else (j, base))
    taken = set()
    for r in refs:
        r["key"] = keyof(r, rng, taken)
    r = rng.choice([r for r in refs if len(r["authors"]) >= 2])
    r["authors"][-1] = {"given": [], "family": "{" + ORGS[dom] + "}"}
    r["corporate"] = True
    if not any("-" in g for r in refs for p in r["authors"] for g in p["given"]):
        r = rng.choice([r for r in refs if not r.get("corporate")])
        r["authors"][0]["given"] = ["Mei-Ling"]
    # reference file
    macros = {}
    out = ["% This file was created with JabRef 5.15.\n% Encoding: UTF-8\n\n"]
    for j in sorted({r["journal"] for r in refs if "journal" in r})[:4]:
        name = "".join(w[0] for w in j.replace("\\&", "").split() if w[0].isupper()).lower()
        macros[j] = name
        out.append(f"@string{{{name} = {{{j}}}}}\n")
    if any("booktitle" in r for r in refs):
        macros["Proceedings of the "] = "procof"
        out.append('@string{procof = "Proceedings of the "}\n')
    out.append("\n")
    for r in refs:
        st = style_of(rng, house=rng.random() < 0.7)
        if case == "005" and "pages" in r:
            st["pages"] = "abbrev" if rng.random() < 0.6 else st["pages"]
        r["_month"] = st["month"]
        out.append(render(r, r["key"], st, rng, macros=macros if rng.random() < 0.8 else None) + "\n")
    reference_text = "".join(out)

    raw = []  # (text, key, label, note)
    rawtaken = set()

    def real_copy(r, note, key=None, **kw):
        st = kw.pop("st", None) or style_of(rng)
        k = key or (r["key"] if rng.random() < 0.6 and r["key"].lower() not in rawtaken else keyof(r, rng, set(rawtaken) | {r["key"].lower()}))
        rawtaken.add(k.lower())
        raw.append((render(r, k, st, rng, **kw), k, "real", note))

    def fake(r, note, key=None, label="hallucinated", **kw):
        st = kw.pop("st", None) or style_of(rng)
        k = key or keyof(r, rng, set(rawtaken))
        rawtaken.add(k.lower())
        raw.append((render(r, k, st, rng, **kw), k, label, note))

    used = set()

    def pick(cond=lambda r: True, fresh=True):
        cands = [r for r in refs if cond(r) and (not fresh or r["key"] not in used)]
        r = rng.choice(cands)
        used.add(r["key"])
        return r

    forced = sorted(forced, key=lambda f: (f != "corporate", not f.startswith("twin")))
    for f in forced:
        if f == "initials":
            r = pick(lambda r: any(len(p["given"]) > 1 for p in r["authors"]))
            st = style_of(rng)
            st["gstyle"] = "tight"
            real_copy(r, f, st=st)
        elif f == "von":
            r = pick(lambda r: any(p["family"] in PARTICLE for p in r["authors"]))
            st = style_of(rng)
            st["form"] = "first"
            real_copy(r, f, st=st)
        elif f == "accents":
            r = pick(lambda r: any(unicodedata.normalize("NFD", p["family"]) != p["family"] for p in r["authors"]))
            st = style_of(rng)
            st["astyle"] = 3
            real_copy(r, f, st=st)
        elif f == "pages_abbrev":
            r = pick(lambda r: "pages" in r and len(r["pages"]) == 2 and len(r["pages"][0]) == len(r["pages"][1]) >= 3
                     and r["pages"][0][0] == r["pages"][1][0])
            st = style_of(rng)
            st["pages"] = "abbrev"
            real_copy(r, f, st=st)
        elif f == "pages_en":
            r = pick(lambda r: "pages" in r and len(r["pages"]) == 2)
            st = style_of(rng)
            st["pages"] = rng.choice(["en", "sp"])
            real_copy(r, f, st=st)
        elif f == "doi_url":
            r = pick(lambda r: "doi" in r)
            st = style_of(rng)
            st["doi"] = rng.choice(["url", "dx", "pre"])
            real_copy(r, f, st=st)
        elif f == "doi_upper":
            r = pick(lambda r: "doi" in r and any(c.isalpha() for c in r["doi"]))
            st = style_of(rng)
            st["doi"] = "upper"
            real_copy(r, f, st=st)
        elif f == "omit_optional":
            r = pick(lambda r: any(x in r for x in ("doi", "pages", "month", "number", "isbn")))
            opts = [x for x in ("doi", "pages", "month", "number", "isbn") if x in r]
            real_copy(r, f, drop=rng.sample(opts, rng.randint(1, len(opts))))
        elif f == "extra_fields":
            r = pick()
            real_copy(r, f, extra={"url": f"https://example.org/papers/{r['key']}", "note": "Accessed via the library proxy",
                                   "keywords": "survey, benchmark"})
        elif f == "conference":
            r = pick(lambda r: r["type"] == "inproceedings")
            real_copy(r, f, kind="conference")
        elif f == "macro_raw":
            r = pick(lambda r: "journal" in r)
            name = "".join(w[0] for w in r["journal"].replace("\\&", "").split() if w[0].isupper()).lower() + "j"
            raw.insert(0, (f"@string{{{name} = \"{r['journal']}\"}}\n", None, None, "string"))
            real_copy(r, f, macros={r["journal"]: name})
        elif f == "macro_case":
            r = pick(lambda r: "journal" in r)
            name = "".join(w[0] for w in r["journal"].replace("\\&", "").split() if w[0].isupper()).lower() + "c"
            raw.insert(0, (f"@string{{{name} = {{{r['journal']}}}}}\n", None, None, "string"))
            real_copy(r, f, macros={r["journal"]: name.upper()})
        elif f == "concat_nospace":
            r = pick(lambda r: "booktitle" in r, fresh=False)
            raw.insert(0, ("@string{procs = {Proceedings of the}}\n", None, None, "string"))
            fake(r, f, macros={"Proceedings of the ": "procs"})
        elif f == "accent_stripped":
            r = pick(lambda r: any(unicodedata.normalize("NFD", p["family"]) != p["family"] for p in r["authors"]), fresh=False)
            rr = copy.deepcopy(r)
            p = next(p for p in rr["authors"] if unicodedata.normalize("NFD", p["family"]) != p["family"])
            p["family"] = "".join(c for c in unicodedata.normalize("NFD", p["family"]) if not unicodedata.combining(c))
            fake(rr, f)
        elif f == "macro_redef":
            a = pick(lambda r: "journal" in r)
            b = pick(lambda r: "journal" in r and r["journal"] != a["journal"])
            raw.insert(0, (f"@string{{jrnl = {{{a['journal']}}}}}\n", None, None, "string"))
            redef = (f"@string{{jrnl = {{{b['journal']}}}}}\n", None, None, "redef")
            before = []
            real_copy(a, "redef_before_real", macros={a["journal"]: "jrnl"})
            before.append(raw.pop())
            fake(b, "redef_before_fake", macros={b["journal"]: "jrnl"})
            before.append(raw.pop())
            real_copy(b, "redef_after_real", macros={b["journal"]: "jrnl"})
            after = raw.pop()
        elif f == "twin_first":
            real_copy(twins[0][0], f)
            used.add(twins[0][0]["key"])
        elif f == "twin_second":
            real_copy(twins[1][1], f)
            used.add(twins[1][1]["key"])
        elif f == "twin_mix":
            conf, jour = sorted(twins[2], key=lambda r: r["type"] != "inproceedings")
            rr = copy.deepcopy(jour)
            rr["year"] = conf["year"]
            fake(rr, f)
        elif f == "concat":
            r = pick(lambda r: "booktitle" in r)
            raw.insert(0, ("@string{proc = {Proceedings of the }}\n", None, None, "string"))
            real_copy(r, f, macros={"Proceedings of the ": "proc"})
        elif f == "month_form":
            r = pick(lambda r: "month" in r)
            st = style_of(rng)
            st["month"] = rng.choice([m for m in ("macro", "num", "name") if m != r["_month"]])
            real_copy(r, f, st=st)
        elif f == "title_case":
            r = pick(lambda r: any(w.isupper() and len(w) > 1 for w in r["title"].split()) or True)
            st = style_of(rng)
            st["title"] = rng.choice(["sentence", "upper"])
            real_copy(r, f, st=st)
        elif f == "title_wrap":
            r = pick()
            st = style_of(rng)
            st["title"] = "wrap"
            real_copy(r, f, st=st)
        elif f == "amp":
            r = pick(lambda r: "\\&" in r.get("journal", ""))
            rr = copy.deepcopy(r)
            rr["journal"] = r["journal"].replace("\\&", "&")
            real_copy(rr, f, key=None)
        elif f == "typecase":
            r = pick()
            st = style_of(rng)
            st["typecase"] = "upper"
            st["fieldcase"] = "title"
            real_copy(r, f, st=st)
        elif f == "number_pad":
            r = pick(lambda r: "number" in r and r["number"] < 10)
            real_copy(r, f, override={"number": f"{{0{r['number']}}}"})
        elif f == "isbn_plain":
            r = pick(lambda r: "isbn" in r)
            real_copy(r, f, override={"isbn": "{" + r["isbn"].replace("-", "") + "}"})
        elif f == "corporate":
            real_copy(pick(lambda r: r.get("corporate"), fresh=False), f)
        elif f == "corporate_unbraced":
            rr = copy.deepcopy(pick(lambda r: r.get("corporate"), fresh=False))
            rr["authors"][-1] = {"given": [], "family": ORGS[dom]}
            fake(rr, f)
        elif f == "hyphen_initial":
            r = pick(lambda r: any("-" in g for p in r["authors"] for g in p["given"]), fresh=False)
            rr = copy.deepcopy(r)
            p = next(p for p in rr["authors"] if any("-" in g for g in p["given"]))
            p["given"] = [g.split("-")[0] for g in p["given"]]
            st = style_of(rng)
            st["gstyle"] = rng.choice(["dots", "tight"])
            fake(rr, f, st=st)
        elif f == "key_trap":
            a, b = pick(), pick()
            real_copy(b, f, key=a["key"])
        elif f == "key_trap_fake":
            a = pick(lambda r: len(r["authors"]) >= 1)
            m = mutate("year", a, refs, rng)
            fake(m, f, key=a["key"])
        elif f in ("author_family", "author_initial", "author_order", "author_drop", "year", "venue", "doi_other",
                   "title", "pages", "volume"):
            while True:
                r = pick(fresh=False)
                m = mutate(f, r, refs, rng)
                if m:
                    break
            if f == "author_initial":
                st = style_of(rng)
                st["gstyle"] = rng.choice(["full", "dots"])
                fake(m, f, key=r["key"] if r["key"].lower() not in rawtaken else None, st=st)
            else:
                fake(m, f, key=r["key"] if r["key"].lower() not in rawtaken and rng.random() < 0.5 else None)
        elif f == "and_others":
            r = pick(lambda r: len(r["authors"]) >= 3)
            rr = copy.deepcopy(r)
            rr["authors"] = rr["authors"][:2] + [{"given": [], "family": "others"}]
            fake(rr, f)
        elif f == "opt_added":
            r = pick(lambda r: r["type"] == "article" and "number" not in r, fresh=False)
            rr = copy.deepcopy(r)
            rr["number"] = rng.randint(1, 6)
            fake(rr, f)
        elif f == "type_changed":
            r = pick(lambda r: r["type"] == "article")
            fake(r, f, kind=rng.choice(["misc", "techreport", "online"]))
        elif f == "type_online":
            r = pick()
            fake(r, f, kind="online")
        elif f == "missing_required":
            r = pick(lambda r: r["type"] in ("article", "inproceedings"))
            field = "journal" if r["type"] == "article" else "booktitle"
            fake(r, f, drop=[field])
        elif f == "unp_comma":
            r = pick()
            txt = render(r, keyof(r, rng, set(rawtaken)), style_of(rng), rng)
            k = txt.split("{", 1)[1].split(",", 1)[0]
            rawtaken.add(k.lower())
            lines = txt.split("\n")
            body = [i for i, ln in enumerate(lines) if ln.rstrip().endswith(",") and i > 0 and i < len(lines) - 3]
            i = rng.choice(body)
            lines[i] = lines[i].rstrip()[:-1]
            raw.append(("\n".join(lines), k, "hallucinated", f))
        elif f == "unp_brace":
            r = pick()
            st = style_of(rng)
            st["delim"] = "brace"
            txt = render(r, keyof(r, rng, set(rawtaken)), st, rng)
            k = txt.split("{", 1)[1].split(",", 1)[0]
            rawtaken.add(k.lower())
            lines = txt.split("\n")
            i = next(i for i, ln in enumerate(lines) if ln.strip().lower().startswith("title"))
            ln = lines[i].rstrip()
            lines[i] = ln[:-2] + "," if ln.endswith("},") else ln[:-1]
            raw.append(("\n".join(lines), k, "hallucinated", f))
        elif f == "unp_dupfield":
            r = pick()
            st = style_of(rng)
            st["shuffle"] = False
            txt = render(r, keyof(r, rng, set(rawtaken)), st, rng)
            k = txt.split("{", 1)[1].split(",", 1)[0]
            rawtaken.add(k.lower())
            lines = txt.split("\n")
            i = next(i for i, ln in enumerate(lines) if ln.strip().lower().startswith("year"))
            dup = lines[i] if lines[i].rstrip().endswith(",") else lines[i] + ","
            lines.insert(i, dup)
            raw.append(("\n".join(lines), k, "hallucinated", f))
        elif f == "unp_trailing":
            r = pick()
            txt = render(r, keyof(r, rng, set(rawtaken)), style_of(rng), rng)
            k = txt.split("{", 1)[1].split(",", 1)[0]
            rawtaken.add(k.lower())
            raw.append((txt.rstrip("\n") + "}\n", k, "hallucinated", f))
        elif f == "unp_quote":
            r = pick()
            st = style_of(rng)
            st["delim"] = "quote"
            st["shuffle"] = False
            txt = render(r, keyof(r, rng, set(rawtaken)), st, rng)
            k = txt.split("{", 1)[1].split(",", 1)[0]
            rawtaken.add(k.lower())
            lines = txt.split("\n")
            i = next(i for i, ln in enumerate(lines) if ln.strip().lower().startswith("title"))
            lines[i] = lines[i].rstrip().rstrip(",").rstrip('"') + ","
            raw.append(("\n".join(lines), k, "hallucinated", f))
        elif f == "unp_refmacro":
            r = pick(lambda r: r.get("journal") in macros)
            k = keyof(r, rng, set(rawtaken))
            rawtaken.add(k.lower())
            raw.append((render(r, k, style_of(rng), rng, macros=macros), k, "hallucinated", f))
        elif f == "dup_case":
            a, b = pick(), pick()
            k = keyof(a, rng, set(rawtaken))
            rawtaken.add(k.lower())
            real_text_a = render(a, k, style_of(rng), rng)
            k2 = k[0].upper() + k[1:] if k[0].islower() else k.lower()
            raw.append((real_text_a, k, "hallucinated", f))
            raw.append(("LATER", k2, b, f))
        elif f == "dup_same":
            a = pick()
            k = keyof(a, rng, set(rawtaken))
            rawtaken.add(k.lower())
            raw.append((render(a, k, style_of(rng), rng), k, "hallucinated", f))
            raw.append(("LATER", k, a, f))
        elif f == "chimera":
            a, b = pick(fresh=False), pick(fresh=False)
            rr = copy.deepcopy(a)
            rr["authors"] = copy.deepcopy(b["authors"])
            if rr["authors"] == a["authors"]:
                continue
            fake(rr, f)
        elif f == "invented":
            rr = make_record(rng, dom, rng.choice(kinds), 999)
            fake(rr, f)
        elif f == "real":
            real_copy(pick(), f)
        else:
            raise ValueError(f)
    # shuffle entries but keep @string definitions at the top; place duplicates later
    strings = [x for x in raw if x[1] is None]
    entries = [x for x in raw if x[1] is not None and x[0] != "LATER"]
    later = [x for x in raw if x[0] == "LATER"]
    rng.shuffle(entries)
    for _, k2, src, note in later:
        pos = rng.randint(min(next(i for i, e in enumerate(entries) if e[1] and e[1].lower() == k2.lower()) + 2, len(entries)), len(entries))
        entries.insert(pos, (render(src, k2, style_of(rng), rng), k2, "hallucinated", note))
    if "macro_redef" in forced:
        m = len(entries) // 2
        for e in before:
            entries.insert(rng.randint(0, m), e)
            m += 1
        entries.insert(m, redef)
        entries.insert(rng.randint(m + 1, len(entries)), after)
    text = preamble + "".join(s[0] for s in strings) + "\n" + "\n".join(e[0] for e in entries)
    labels = []
    seen = set()
    for e in entries:
        if e[1] is None:
            continue
        if e[1].lower() in seen:
            continue
        seen.add(e[1].lower())
        labels.append((e[1], e[2], e[3]))
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "reference.bib").write_text(reference_text, encoding="utf-8")
    (folder / "raw.bib").write_text(text, encoding="utf-8")
    (OUT / f"labels_{case}.json").write_text(json.dumps(labels, indent=1), encoding="utf-8")


CORE = ["initials", "von", "accents", "pages_abbrev", "pages_en", "doi_url", "doi_upper", "omit_optional", "extra_fields",
        "conference", "macro_raw", "concat", "month_form", "title_case", "title_wrap", "typecase", "key_trap",
        "key_trap_fake", "author_family", "author_initial", "author_order", "author_drop", "year", "venue", "doi_other",
        "title", "pages", "amp", "number_pad", "and_others", "opt_added", "type_changed", "missing_required", "unp_comma", "unp_brace",
        "unp_dupfield", "unp_trailing", "unp_quote", "dup_case", "dup_same", "chimera", "invented", "corporate", "corporate_unbraced", "hyphen_initial", "unp_comma", "macro_case", "concat_nospace", "accent_stripped", "macro_redef",
        "twin_first", "twin_second", "twin_mix"]

SPECS = json.loads(Path(sys.argv[3]).read_text())
for spec in SPECS:
    build(spec["case"], spec["seed"], spec["dom"], spec["n_ref"], spec["mix"],
          [f for f in (CORE if spec.get("core", True) else []) if f not in spec.get("skip", [])] + spec["extra"],
          preamble=spec.get("preamble", ""))
