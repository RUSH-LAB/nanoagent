"""Writes vc-data-normalizer's tracking sheets, use cases and verifiers, and checks that no case is degenerate.

python3 gen.py <task folder>
"""

import csv
import json
import sys
from decimal import Decimal
from pathlib import Path

task = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(task / "verifiers"))
import rules  # noqa: E402
from startups import FILES, answer, sheet  # noqa: E402

ONE = [("Nimbus Robotics", "$5.5M Series A", "W24"), ("Aurora Health", "€20 million seed", "s2013"),
       ("Kite Payments", "GBP 750k pre-seed", "Summer '21"), ("Lumen Labs", "¥3000万", "X25"),
       ("Orbit Freight", "Undisclosed Series A", "Fall 2024"), ("Pulse AI", "$2.5bn Series D", "W18"),
       ("Harbor Bio", "n/a", "w19"), ("Cedar Energy", "¥1.2亿 Series B", "s2015"),
       ("Ferro Materials", "USD 18,000,000 Series B", "S17"), ("Tidal Data", "€4.2M Series A", "F24")]
TWO = [("Brightloom", "$1.2M seed", "X25"), ("Copperline", "€850k pre-seed", "W25"),
       ("Mosaic Legal", "not disclosed", "S24"), ("Quartz Systems", "£6m Series A", "F24")]
THREE = [("Yunxi Robotics", "RMB 5000万 Series A", "W21"), ("Hangtian Bio", "¥2亿 Series B", "S19"),
         ("Lanting Foods", "CNY 800万 seed", "S22"), ("Qingshan EV", "1.5亿 RMB Series C", "Winter 2020"),
         ("Moyu Games", "Undisclosed", "X25"), ("Baiyun Logistics", "¥3,500万 pre-seed", "F24")]
FOUR = [("Vantage Chips", "US$40M Series C", "W16"), ("Lark Learning", "GBP 2.4 million seed", "Spring 2025"),
        ("Pinecone Health", "unknown", "S2014"), ("Rivet Robotics", "$900k", "X25"),
        ("Saffron Kitchens", "EUR 12m Series B", "W22")]
FIVE = [("Atlas Sensing", "$3M seed", "S23"), ("Bramble Bio", "Undisclosed seed", "W23"),
        ("Cobalt Grid", "n/a", "F24"), ("Dune Analytics", "€7.5 million Series A", "S20"),
        ("Ember Pay", "", "W19"), ("Fjord Maritime", "£15m Series B", "S18"), ("Gale Wind", "not disclosed Series B", "X25")]


def told(records):
    return "\n".join(f"{c}: {f}, {b}" for c, f, b in records)


def write_sheet(case, name, records):
    (FILES / case).mkdir(parents=True, exist_ok=True)
    with (FILES / case / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Company", "Sector", "Last round", "YC batch", "Owner"])
        for n, (company, funding, batch) in enumerate(records):
            writer.writerow([company, ["Robotics", "Health", "Fintech", "Deep tech", "Logistics"][n % 5], funding,
                             batch, ["JL", "MP", "AR"][n % 3]])


CASES = {
    "001": (ONE, "deal_tracker.csv",
            "Our deal tracker is a mess: people pasted the last round however the source wrote it, in whatever"
            " currency, and the YC batch in every format going. The export is attached. Can you normalize each"
            " company's last round to US dollars with its round and batch, and give me the total disclosed and how many"
            " don't disclose?"),
    "002": (TWO, None,
            "Four companies from today's demo day notes, can you normalize them for the tracker?\n\n" + told(TWO)
            + "\n\nI need dollars, round and batch for each, plus the total and how many are undisclosed."),
    "003": (THREE, "china_pipeline.csv",
            "Attached is the China pipeline sheet from our Shanghai associate. The rounds are in RMB with 万 and 亿."
            " Please convert everything to dollars at our fund rates, give each company's round and batch, and the"
            " totals."),
    "004": (FOUR, None,
            "Forwarding from a partner: \"Can someone clean these up before Monday's meeting?\"\n\n" + told(FOUR)
            + "\n\nSame treatment as usual please, dollars, round, batch and the totals."),
    "005": (FIVE, "seed_watchlist.csv",
            "Here's our seed watchlist export. Lots of blanks and undisclosed rounds in there. Normalize it the usual"
            " way and tell me the total disclosed and how many companies don't disclose."),
}

inputs = {}
for case, (records, name, prompt) in CASES.items():
    use = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py"}
    if name:
        write_sheet(case, name, records)
        assert sheet(case, name) == records
        use["files"] = {name: f"use-cases/files/{case}/{name}"}
        body = f'RECORDS = sheet("{case}", "{name}")\nEXPECTED = answer(RECORDS)\n'
        names = "answer, check_answer, sheet"
    else:
        body = ("# The companies the prompt lists: (company, funding text, batch).\nRECORDS = [\n"
                + "".join(f"    {r!r},\n" for r in records) + "]\nEXPECTED = answer(RECORDS)\n")
        names = "answer, check_answer"
    inputs[case] = records
    (task / f"use-cases/{case}.json").write_text(json.dumps(use, indent=2, ensure_ascii=False) + "\n")
    (task / f"verifiers/verifier_{case}.py").write_text(
        f'"""Use case {case} of vc-data-normalizer: each company in dollars with its round and batch, and the'
        ' totals."""\n\n'
        f"from startups import {names}\n\n{body}\n\ndef check(run):\n    return check_answer(run, EXPECTED)\n")
    print(case, answer(records))


def changes(label, **patch):
    def mistaken(records):
        saved = {k: getattr(rules, k) for k in patch}
        for k, v in patch.items():
            setattr(rules, k, v)
        try:
            return answer(records)
        finally:
            for k, v in saved.items():
                setattr(rules, k, v)
    found = [case for case, records in inputs.items() if mistaken(records) != answer(records)]
    assert found, label
    print(f"{label}: changes cases {found}")


real_to_usd, real_funding = rules.to_usd, rules.parse_funding
changes("today's market rates", RATES={"USD": Decimal(1), "EUR": Decimal("1.16"), "GBP": Decimal("1.34"),
                                       "CNY": Decimal("0.1405")})
changes("dividing by the rate", to_usd=lambda c, a: ("", int(round(Decimal(a) / rules.RATES[c]))))
changes("万 read as a million", MULTIPLIERS={**rules.MULTIPLIERS, "万": 10**6})
changes("亿 read as a billion", MULTIPLIERS={**rules.MULTIPLIERS, "亿": 10**9})
changes("X batches read as Winter", SEASONS={**rules.SEASONS, "x": "Winter"})
changes("F batches read as Spring", SEASONS={**rules.SEASONS, "f": "Spring"})
changes("an undisclosed round with a named stage counted as disclosed $0",
        parse_funding=lambda t: (lambda f: {**f, "disclosed": True, "currency": "USD", "amount": "0"}
                                 if not f["disclosed"] and f["stage"] != "unknown" else f)(real_funding(t)))
changes("b read as million", MULTIPLIERS={**rules.MULTIPLIERS, "b": 10**6, "bn": 10**6})
