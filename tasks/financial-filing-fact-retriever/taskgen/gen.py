"""Writes each case's report pages as an analyst copies them out of the companies' PDFs: full statements with the
prior-year column, quarterly reports with the quarter and the year to date, and segment notes. Every subtotal is
computed, so the pages add up. Run from the repo root:
python3 tasks/financial-filing-fact-retriever/taskgen/gen2.py"""

import json
from pathlib import Path

TASK = Path("tasks/financial-filing-fact-retriever")
FILES = TASK / "use-cases/files"
WIDTH, COL = 46, 14
UNITS = {"USD thousand": "(in thousands of US dollars)", "USD million": "(in millions of US dollars)",
         "EUR million": "(in millions of euros)"}
QUARTER_END = {1: "March 31", 2: "June 30"}
QUARTER_NAME = {1: "FIRST", 2: "SECOND"}
LINES = ("rev", "cost", "sga", "rnd", "oth", "int", "tax")


def text(value, decimals):
    """An amount in minor units as printed: separators, the statement's decimals, a negative in parentheses."""
    whole, minor = divmod(abs(value), 10 ** decimals)
    out = f"{whole:,}" + (f".{minor:0{decimals}d}" if decimals else "")
    return f"({out})" if value < 0 else out


def block(title, unit, groups, rows, decimals):
    """A statement: groups are (caption, years) over the columns; rows are (label, values), values None for a caption."""
    top = " " * WIDTH + "".join(f"{caption:>{COL * len(years)}}" for caption, years in groups)
    years = " " * WIDTH + "".join(f"{y:>{COL}}" for _, ys in groups for y in ys)
    lines = [title, UNITS[unit], top, years]
    for label, values in rows:
        lines.append(label if values is None else f"{label:<{WIDTH}}" + "".join(f"{text(v, decimals):>{COL}}" for v in values))
    return lines + [""]


def operating(c, ifrs):
    return c["rev"] - c["cost"] - c["sga"] - c["rnd"] + (c["oth"] if ifrs else 0)


def operations_us(cols):
    """US layout: expenses printed as positive amounts."""
    get = lambda name: [c[name] for c in cols]  # noqa: E731
    gross = [c["rev"] - c["cost"] for c in cols]
    op = [operating(c, False) for c in cols]
    ebt = [o - c["int"] for o, c in zip(op, cols)]
    return [("Revenue", get("rev")), ("Cost of revenue", get("cost")), ("Gross profit", gross),
            ("Selling, general and administrative", get("sga")), ("Research and development", get("rnd")),
            ("Operating income", op), ("Interest expense, net", get("int")), ("Income before income taxes", ebt),
            ("Provision for income taxes", get("tax")), ("Net income", [e - c["tax"] for e, c in zip(ebt, cols)])]


def operations_ifrs(cols, with_operating, profit_label):
    """IFRS layout: expenses in parentheses; the newer layout has no operating subtotal."""
    dist = [-(c["sga"] // 2) for c in cols]
    admin = [-c["sga"] - d for c, d in zip(cols, dist)]
    op = [operating(c, True) for c in cols]
    fin_in = [c["int"] // 4 for c in cols]
    fin_cost = [-c["int"] - f for c, f in zip(cols, fin_in)]
    ebt = [o - c["int"] for o, c in zip(op, cols)]
    rows = [("Revenue", [c["rev"] for c in cols]), ("Cost of sales", [-c["cost"] for c in cols]),
            ("Gross profit", [c["rev"] - c["cost"] for c in cols]), ("Distribution costs", dist),
            ("Administrative expenses", admin), ("Other operating income", [c["oth"] for c in cols]),
            ("Other operating expenses", [-c["rnd"] for c in cols])]
    if with_operating:
        rows.append(("Operating income", op))
    return rows + [("Finance income", fin_in), ("Finance costs", fin_cost), ("Profit before tax", ebt),
                   ("Income tax expense", [-c["tax"] for c in cols]),
                   (profit_label, [e - c["tax"] for e, c in zip(ebt, cols)])]


def balance(cols, equity_label):
    get = lambda name: [c[name] for c in cols]  # noqa: E731
    cur = [c["cash"] + c["recv"] + c["inv"] + c["oca"] for c in cols]
    total = [k + c["ppe"] + c["gw"] + c["onca"] for k, c in zip(cur, cols)]
    cl = [c["pay"] + c["accr"] + c["std"] for c in cols]
    tl = [k + c["ltd"] + c["oncl"] for k, c in zip(cl, cols)]
    return [("Assets", None), ("Cash and cash equivalents", get("cash")), ("Accounts receivable, net", get("recv")),
            ("Inventories", get("inv")), ("Other current assets", get("oca")), ("Total current assets", cur),
            ("Property, plant and equipment, net", get("ppe")), ("Goodwill", get("gw")),
            ("Other non-current assets", get("onca")), ("Total assets", total), ("Liabilities and equity", None),
            ("Accounts payable", get("pay")), ("Accrued liabilities", get("accr")),
            ("Current portion of long-term debt", get("std")), ("Total current liabilities", cl),
            ("Long-term debt", get("ltd")), ("Other non-current liabilities", get("oncl")), ("Total liabilities", tl),
            (equity_label, [t - liab for t, liab in zip(total, tl)]),
            (f"Total liabilities and {equity_label[6:].lower()}", total)]


def segments(cols, names):
    rows = [("Revenue", None)]
    rows += [(f"  {name}", [c["seg"][i][0] for c in cols]) for i, name in enumerate(names)]
    rows += [("  Total revenue", [c["rev"] for c in cols]), ("Operating income", None)]
    rows += [(f"  {name}", [c["seg"][i][1] for c in cols]) for i, name in enumerate(names)]
    return rows + [("  Corporate and other", [-c["corp"] for c in cols])]


def scaled(year, share, ifrs):
    """A quarter as a share (per mille) of the year, each line rounded; revenue and corporate cost keep it adding up."""
    out = {k: round(year[k] * share / 1000) for k in LINES}
    out["seg"] = [(round(r * share / 1000), round(o * share / 1000)) for r, o in year["seg"]]
    out["rev"] = sum(r for r, _ in out["seg"])
    out["corp"] = sum(o for _, o in out["seg"]) - operating(out, ifrs)
    return out


def add(a, b):
    out = {k: a[k] + b[k] for k in (*LINES, "corp")}
    out["seg"] = [(x[0] + y[0], x[1] + y[1]) for x, y in zip(a["seg"], b["seg"])]
    return out


def between(a, b, share):
    return {k: round(a[k] + (b[k] - a[k]) * share / 1000) for k in a}


def report_files(c):
    """{file name: text} for one company: the annual reports for 2024 and 2025 and the 2025 first and second quarters."""
    d, unit, legal, name, ops, bal = c["decimals"], c["unit"], c["legal"], c["file"], c["ops"], c["bal"]
    ifrs_from = c.get("ifrs")
    ifrs = ifrs_from is not None
    out = {}
    for y in (2024, 2025):
        groups = [("Year ended December 31", [y, y - 1])]
        cols = [ops[y], ops[y - 1]]
        if ifrs:
            title, stmt = "CONSOLIDATED INCOME STATEMENT", operations_ifrs(cols, y < ifrs_from, "Profit for the year")
            bal_title = "CONSOLIDATED STATEMENT OF FINANCIAL POSITION"
        else:
            title, stmt = "CONSOLIDATED STATEMENTS OF OPERATIONS", operations_us(cols)
            bal_title = "CONSOLIDATED BALANCE SHEETS"
        lines = [legal, f"ANNUAL REPORT {y}", ""]
        lines += block(title, unit, groups, stmt, d)
        lines += block(bal_title, unit, [("December 31", [y, y - 1])], balance([bal[y], bal[y - 1]], c["equity"]), d)
        lines += block(f"NOTE {c['note']}. SEGMENT INFORMATION", unit, groups, segments(cols, c["segments"]), d)
        out[f"{name}-fy{y}-annual-report.txt"] = "\n".join(lines).rstrip("\n") + "\n"
    quarters = {}
    for y in (2024, 2025):
        q1, q2 = scaled(ops[y], c["q1"][y], ifrs), scaled(ops[y], c["q2"][y], ifrs)
        quarters[y] = {1: q1, 2: q2, "H1": add(q1, q2)}
    for q in (1, 2):
        cols = [quarters[2025][q], quarters[2024][q]]
        groups = [(f"Three months ended {QUARTER_END[q]}", [2025, 2024])]
        if q == 2:
            cols += [quarters[2025]["H1"], quarters[2024]["H1"]]
            groups.append((f"Six months ended {QUARTER_END[q]}", [2025, 2024]))
        word = "INCOME STATEMENT" if ifrs else "STATEMENTS OF OPERATIONS"
        stmt = operations_ifrs(cols, False, "Profit for the period") if ifrs else operations_us(cols)
        lines = [legal, f"QUARTERLY REPORT FOR THE {QUARTER_NAME[q]} QUARTER OF 2025", "(unaudited)", ""]
        lines += block(f"CONDENSED CONSOLIDATED {word}", unit, groups, stmt, d)
        lines += block("CONDENSED CONSOLIDATED " + ("STATEMENT OF FINANCIAL POSITION" if ifrs else "BALANCE SHEETS"),
                       unit, [(QUARTER_END[q], [2025]), ("December 31", [2024])],
                       balance([between(bal[2024], bal[2025], 300 * q), bal[2024]], c["equity"]), d)
        if c.get("qnote"):
            lines += block(f"NOTE {c['qnote']}. SEGMENT INFORMATION", unit, groups, segments(cols, c["segments"]), d)
        out[f"{name}-fy2025-q{q}-quarterly-report.txt"] = "\n".join(lines).rstrip("\n") + "\n"
    return out


def segs(rev, op, corp, shares):
    """Segment (revenue, operating income) pairs adding up to revenue and to operating income before corporate cost."""
    revs = [rev * s // 1000 for s in shares]
    ops = [(op + corp) * s // 1000 for s in shares]
    return list(zip(revs + [rev - sum(revs)], ops + [op + corp - sum(ops)]))


def year(rev, cost, sga, rnd, int_, tax, corp, shares, oth=0, ifrs=False):
    c = {"rev": rev, "cost": cost, "sga": sga, "rnd": rnd, "oth": oth, "int": int_, "tax": tax, "corp": corp}
    c["seg"] = segs(rev, operating(c, ifrs), corp, shares)
    return c


def sheet(cash, recv, inv, oca, ppe, gw, onca, pay, accr, std, ltd, oncl):
    return {"cash": cash, "recv": recv, "inv": inv, "oca": oca, "ppe": ppe, "gw": gw, "onca": onca, "pay": pay,
            "accr": accr, "std": std, "ltd": ltd, "oncl": oncl}


COMPANIES = {
    "001": {"legal": "Blue Harbor Foods, Inc.", "file": "blue-harbor-foods", "unit": "USD thousand", "decimals": 0,
            "equity": "Total stockholders' equity", "note": 14,
            "segments": ["Frozen Foods", "Fresh Prepared", "Foodservice"],
            "ops": {2023: year(801_932, 549_220, 176_405, 26_910, 9_140, 8_960, 21_400, [360, 380]),
                    2024: year(845_067, 577_301, 186_215, 28_422, 8_930, 10_166, 22_870, [369, 377]),
                    2025: year(903_412, 612_880, 198_704, 29_876, 8_214, 12_360, 24_105, [366, 381])},
            "bal": {2023: sheet(48_120, 91_400, 118_230, 14_210, 228_900, 64_500, 22_880, 70_310, 41_220, 12_000,
                                168_000, 26_400),
                    2024: sheet(52_406, 96_118, 121_870, 15_034, 239_552, 64_500, 22_866, 73_905, 43_610, 12_000,
                                156_000, 27_115),
                    2025: sheet(61_288, 101_745, 127_402, 16_119, 255_710, 64_500, 22_148, 78_230, 46_904, 14_000,
                                149_500, 28_377)},
            "q1": {2024: 240, 2025: 237}, "q2": {2024: 248, 2025: 251}},
    "002": {"legal": "Aster Vale Robotics, Inc.", "file": "aster-vale-robotics", "unit": "USD million", "decimals": 1,
            "equity": "Total stockholders' equity", "note": 11, "segments": ["Industrial Automation", "Logistics Systems"],
            "ops": {2023: year(13_412, 8_105, 2_390, 1_420, 96, 330, 210, [610]),
                    2024: year(14_960, 8_918, 2_602, 1_588, 88, 410, 236, [596]),
                    2025: year(16_634, 9_861, 2_840, 1_752, 75, 498, 261, [583])},
            "bal": {2023: sheet(2_104, 2_480, 1_932, 410, 3_870, 1_215, 640, 1_390, 980, 150, 2_400, 520),
                    2024: sheet(2_388, 2_701, 2_015, 452, 4_102, 1_215, 688, 1_466, 1_041, 150, 2_250, 548),
                    2025: sheet(2_917, 2_986, 2_140, 471, 4_455, 1_215, 702, 1_590, 1_118, 175, 2_075, 566)},
            "q1": {2024: 234, 2025: 232}, "q2": {2024: 241, 2025: 248}},
    "003": {"legal": "Cinder Peak Energy SE", "file": "cinder-peak-energy", "unit": "EUR million", "decimals": 1,
            "equity": "Total equity", "note": 6, "segments": ["Solar", "Wind", "Storage"], "ifrs": 2025,
            "ops": {2023: year(6_955, 4_890, 1_010, 162, 241, 96, 74, [372, 455], 54, True),
                    2024: year(7_302, 5_120, 1_064, 148, 236, 118, 81, [384, 441], 31, True),
                    2025: year(6_800, 4_860, 1_049, 171, 252, 64, 85, [361, 452], 47, True)},
            "bal": {2023: sheet(912, 1_044, 388, 216, 6_920, 1_310, 655, 870, 512, 280, 4_210, 905),
                    2024: sheet(1_035, 1_102, 401, 228, 7_244, 1_310, 690, 902, 540, 300, 4_380, 941),
                    2025: sheet(980, 1_066, 377, 240, 7_611, 1_310, 701, 918, 566, 320, 4_590, 977)},
            "q1": {2024: 238, 2025: 236}, "q2": {2024: 251, 2025: 247}},
    "004": {"legal": "Elmstead Packaging Corp.", "file": "elmstead-packaging", "unit": "USD million", "decimals": 1,
            "equity": "Total stockholders' equity", "note": 17, "qnote": 9,
            "segments": ["Folding Cartons", "Flexible Films", "Labels"],
            "ops": {2023: year(13_870, 10_410, 1_830, 190, 214, 280, 118, [452, 351]),
                    2024: year(14_206, 10_588, 1_874, 202, 205, 302, 124, [444, 344]),
                    2025: year(15_092, 11_204, 1_960, 216, 198, 344, 131, [431, 339])},
            "bal": {2023: sheet(611, 1_822, 1_405, 230, 5_116, 2_040, 498, 1_250, 702, 210, 3_800, 610),
                    2024: sheet(644, 1_870, 1_431, 241, 5_290, 2_040, 512, 1_284, 730, 210, 3_640, 628),
                    2025: sheet(702, 1_958, 1_486, 252, 5_472, 2_040, 520, 1_330, 765, 225, 3_505, 641)},
            "q1": {2024: 243, 2025: 241}, "q2": {2024: 252, 2025: 255}},
    "005": {"legal": "Fjordline Shipping ASA", "file": "fjordline-shipping", "unit": "EUR million", "decimals": 1,
            "equity": "Total equity", "note": 4, "segments": ["Ferries", "Cargo", "Port Services"],
            "ops": {2023: year(8_890, 6_405, 1_472, 380, 215, 104, 92, [421, 452]),
                    2024: year(9_124, 6_610, 1_542, 401, 226, 98, 97, [426, 446]),
                    2025: year(8_617, 6_922, 1_651, 457, 241, 0, 104, [467, 410])},
            "bal": {2023: sheet(1_402, 1_118, 214, 330, 16_840, 1_120, 1_066, 1_310, 905, 710, 9_120, 1_260),
                    2024: sheet(1_515, 1_164, 222, 341, 17_206, 1_120, 1_104, 1_355, 948, 740, 9_350, 1_301),
                    2025: sheet(1_190, 1_098, 230, 352, 17_480, 1_120, 1_076, 1_402, 990, 802, 9_710, 1_338)},
            "q1": {2024: 226, 2025: 229}, "q2": {2024: 262, 2025: 259}},
}

for case, company in COMPANIES.items():
    folder = FILES / case
    for old in folder.glob("*.txt"):
        old.unlink()
    files = report_files(company)
    for file_name, body in files.items():
        (folder / file_name).write_text(body, encoding="utf-8")
    spec_path = TASK / f"use-cases/{case}.json"
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    spec["files"] = {file_name: f"use-cases/files/{case}/{file_name}" for file_name in sorted(files)}
    spec_path.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(case, sorted(files))
