"""No-degenerate check: each mutant is bibcheck.py with one rule skipped or misapplied; every mutant must change every
case's verdicts."""

import importlib.util
import sys
from pathlib import Path

T = Path(sys.argv[1])
SRC = (T / "verifiers/bibcheck.py").read_text()

RAWFLAG = ("    macros = dict(MONTH_MACROS)\n", "    global RAW\n    RAW = Path(path).name == \"raw.bib\"\n    macros = dict(MONTH_MACROS)\n")
MUTANTS = {
    "title/text case not ignored": [(').casefold()\n', ')\n')],
    "braces kept in text": [('delatex(text).replace("{", "").replace("}", "").split()', 'delatex(text).split()')],
    "blanks not collapsed": [('return " ".join(delatex(text).replace("{", "").replace("}", "").split()).casefold()',
                              'return delatex(text).replace("{", "").replace("}", "").strip().casefold()')],
    "LaTeX accents not converted": [('    text = re.sub(r"\\\\([" + re.escape', '    return text.replace("\\\\&", "&")\n    text = re.sub(r"\\\\([" + re.escape')],
    "\\& not converted": [('text.replace("\\\\&", "&")', 'text')],
    "given names compared in full": [('    return tuple(piece[0].upper() for piece in pieces)', '    return tuple(pieces)')],
    "von particles not in family name": [('    while cut > 1 and delatex(words[cut - 1])[:1].islower():\n        cut -= 1\n', '')],
    "'and others' matches as a prefix": [('    if names[-1].lower() == "others":\n        return None\n', '    if names[-1].lower() == "others":\n        names = names[:-1] + ["*"]\n'),
                                        ('    return raw[0] == reference[0] and all(',
                                         '    ra, rf = raw[1].get("author"), reference[1].get("author")\n'
                                         '    if ra and ra[-1] == ("*", ()):\n'
                                         '        raw = (raw[0], {**raw[1], "author": rf if rf[:len(ra) - 1] == ra[:-1] else ra})\n'
                                         '    return raw[0] == reference[0] and all(')],
    "abbreviated last page not expanded": [('        parts[1] = parts[0][:len(parts[0]) - len(parts[1])] + parts[1]\n', '        pass\n')],
    "only -- read as a page dash": [('re.split(r"\\s*[-\\u2013\\u2014]+\\s*", text.strip())', 're.split(r"--", text.strip())')],
    "doi prefix kept": [('return re.sub(r"^(https?://(dx\\.)?doi\\.org/|doi:)", "", text.strip(), flags=re.I).lower()', 'return text.strip().lower()')],
    "doi case kept": [('text.strip(), flags=re.I).lower()', 'text.strip(), flags=re.I)')],
    "omitted optional field mismatches": [('    return raw[0] == reference[0] and all(',
                                           '    return set(raw[1]) == set(reference[1]) and raw[0] == reference[0] and all(')],
    "added optional field ignored": [('all(name in reference[1] and reference[1][name] == got', 'all(name not in reference[1] or reference[1][name] == got')],
    "non-schema fields compared": [('for name in required + optional if name in given}', 'for name in given}')],
    "@conference not an alias": [('ALIASES = {"conference": "inproceedings"}', 'ALIASES = {}')],
    "raw @string macros ignored": [('            macros.update(defined)\n', '            macros.update(defined) if "reference" in str(path) else None\n')],
    "# concatenation not supported (raw)": [RAWFLAG, ('        if i < len(text) and text[i] == "#":\n', '        if i < len(text) and text[i] == "#" and not RAW:\n')],
    "entry type case kept (raw)": [RAWFLAG, ('kind = kind.group(1).lower() if kind else ""', 'kind = kind.group(1).lower() if kind else ""\n        kind = kind if kind in ("string", "comment") or not RAW else re.match(r"\\s*@\\s*([A-Za-z]+)", chunk).group(1)')],
    "field names case kept (raw)": [RAWFLAG, ('name = match.group(0).lower()', 'name = match.group(0) if RAW else match.group(0).lower()')],
    "keys case-sensitive for duplicates": [('key.lower()', 'key')],
    "first duplicate decides": [('real = counts[key.lower()] == 1 and normalised', 'real = normalised')],
    "missing comma tolerated": [('        elif i >= len(text) or text[i] != "}":\n            raise Unparseable(f"no comma after {name}")', '        elif i >= len(text):\n            raise Unparseable(f"no comma after {name}")')],
    "duplicate field tolerated": [('        if name in found:\n            raise Unparseable(f"{name} given twice")\n', '')],
    "text after closing brace tolerated": [('            if text[i + 1:].strip():\n', '            if False:\n')],
    "missing required field tolerated": [('    if any(name not in given for name in required):\n        return None\n', '')],
    "entry type ignored": [('    if kind not in SCHEMA:\n        return None\n    required, optional = SCHEMA[kind]',
                            '    if kind not in SCHEMA:\n        kind = "article"\n    required, optional = SCHEMA[kind]'),
                           ('    return raw[0] == reference[0] and all(', '    return all(')],
    "matched by key": [('    references = []\n    for key, kind, given in read_bib(reference_path):', '    references = []\n    REFKEYS.clear()\n    for key, kind, given in read_bib(reference_path):'),
                       ('        references.append(normalised)\n', '        references.append(normalised)\n        REFKEYS.append(key.lower())\n'),
                       ('any(matches(normalised, ref) for ref in references)',
                        'any(matches(normalised, ref) for ref, rk in zip(references, REFKEYS) if key.lower() not in REFKEYS or rk == key.lower())'),
                       ('class Unparseable', 'REFKEYS = []\n\n\nclass Unparseable')],
    "braces stripped before splitting authors": [('split_top(" ".join(text.split()), r"\\s+[aA][nN][dD]\\s+")', 'split_top(" ".join(text.replace("{", "").replace("}", "").split()), r"\\s+[aA][nN][dD]\\s+")')],
    "hyphenated given names one initial": [('re.split(r"[\\s.\\-]+", norm_text(given))', 're.split(r"[\\s.]+", norm_text(given))')],
    "macro names case-sensitive": [('elif word.lower() in macros:\n                part = macros[word.lower()]', 'elif word in macros:\n                part = macros[word]')],
    "# pieces joined with a space": [('        return "".join(parts), i', '        return " ".join(parts), i')],
    "accents stripped": [('    return unicodedata.normalize("NFC", text.replace("\\\\&", "&"))',
                          '    return "".join(c for c in unicodedata.normalize("NFD", text.replace("\\\\&", "&")) if not unicodedata.combining(c))')],
    "macros collected from the whole file first": [('    macros = dict(MONTH_MACROS)\n    entries = []\n',
                                                     '    macros = dict(MONTH_MACROS)\n    for chunk in chunks(Path(path).read_text(encoding="utf-8")):\n'
                                                     '        if re.match(r"\\s*@\\s*string", chunk, re.I):\n            macros.update(fields(chunk, chunk.index("{") + 1, macros))\n    entries = []\n'),
                                                    ('            macros.update(defined)\n', '            pass\n')],
    "first macro definition kept": [('            macros.update(defined)\n', '            macros.update({k: v for k, v in defined.items() if k not in macros})\n')],
    "references indexed by title, first kept": [('any(matches(normalised, ref) for ref in references)',
                                                 'any(matches(normalised, ref) for ref in [next((r for r in references if r[1]["title"] == normalised[1]["title"]), None)] if ref)')],
    "references indexed by title, last kept": [('any(matches(normalised, ref) for ref in references)',
                                                'any(matches(normalised, ref) for ref in [next((r for r in reversed(references) if r[1]["title"] == normalised[1]["title"]), None)] if ref)')],
    "month forms not unified": [('"month": norm_month,', '"month": norm_text,')],
    "volume/number as text": [('"volume": norm_number, "number": norm_number,', '"volume": norm_text, "number": norm_text,')],
}


def load(name, src):
    spec = importlib.util.spec_from_loader(name, loader=None)
    module = importlib.util.module_from_spec(spec)
    module.__file__ = str(T / "verifiers/bibcheck.py")
    exec(compile(src, name, "exec"), module.__dict__)
    return module


cases = ["001", "002", "003", "004", "005"]
base = load("base", SRC)
truth = {c: base.case_verdicts(c) for c in cases}
failed = False
for label, edits in MUTANTS.items():
    src = SRC
    for old, new in edits:
        if src.count(old) < 1:
            raise SystemExit(f"{label}: edit not found: {old!r}")
        src = src.replace(old, new)
    mod = load(label, src)
    same = []
    for c in cases:
        try:
            got = mod.case_verdicts(c)
        except Exception as e:  # a mutant that crashes changes nothing we can measure
            got = f"error {e}"
        diff = got != truth[c]
        if not diff:
            same.append(c)
    n = [sum(a != b for a, b in zip(mod.case_verdicts(c), truth[c])) if not isinstance(got, str) else -1 for c in cases]
    print(f"{'OK ' if not same else 'BAD'} {label}: changes {n}" + (f"; unchanged in {same}" if same else ""))
    failed |= bool(same)
sys.exit(1 if failed else 0)
