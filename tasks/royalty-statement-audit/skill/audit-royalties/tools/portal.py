"""The publisher's author portal, read-only, from the command line. Run it from the folder that holds the portal's
data, .portal/account.bin:

    python portal.py contract                                        the contract's royalty clauses and Schedule A
    python portal.py statements                                      one line per royalty statement
    python portal.py statement <period> [--version original|reissued] one statement, the latest version by default
    python portal.py payments                                        every payment made on the account
"""

import json
import sys
import zlib
from decimal import Decimal
from pathlib import Path

ACCOUNT = Path(".portal/account.bin")
WIDTH = 104


def load(path=ACCOUNT):
    """The account: {"publisher", "author", "title", "formats": [{"format", "label", "isbn", "list_price"}],
    "contract": {"date", "clauses": [[heading, text]], "schedule": {"formats": [{"format", "basis", "tiers": [[from
    copy, rate]]}], "deep_discount": {"threshold", "rate"}, "reserve": {"cap", "release_after"}, "advance"}},
    "opening": {format: [{"line", "discount", "gross", "returns", "receipts", "royalty"}]}, the life-to-date figures
    before the first statement, "statements": [{"period", "issued", "version", "number", "remark", "brought_forward", "earned",
    "reserve_held", "reserve_released", "balance", "payable", "lines": {format: [{"line", "discount", "gross",
    "returns", "receipts", "rate", "royalty"}]}}], "payments": [{"date", "period", "amount", "reference"}],
    "notes": [[term, text]]}, money as strings of dollars."""
    return json.loads(zlib.decompress(Path(path).read_bytes()))


def money(value):
    amount = Decimal(value)
    text = f"{abs(amount):,.2f}"
    return f"({text})" if amount < 0 else text


def count(copies):
    return f"({-copies:,})" if copies < 0 else f"{copies:,}"


def wrap(text, indent=""):
    lines, line = [], indent
    for word in text.split():
        if len(line) + len(word) + 1 > WIDTH and line.strip():
            lines.append(line.rstrip())
            line = indent
        line += word + " "
    return lines + [line.rstrip()]


def percent(rate):
    return f"{Decimal(rate) * 100:.2f}".rstrip("0").rstrip(".") + "%"


def contract(account):
    terms = account["contract"]
    out = [account["publisher"]["name"].upper(), "PUBLISHING AGREEMENT: ROYALTY PROVISIONS", "",
           f"Author: {account['author']['name']}", f"Work: {account['title']}", f"Agreement dated {terms['date']}", ""]
    for heading, text in terms["clauses"]:
        out += [heading, *wrap(text, "  "), ""]
    schedule, labels = terms["schedule"], {entry["format"]: entry["label"] for entry in account["formats"]}
    out += ["SCHEDULE A: ROYALTY RATES", "", f"  {'Format':<12}{'Basis':<22}Rate", f"  {'-' * 12}{'-' * 22}{'-' * 50}"]
    for entry in schedule["formats"]:
        basis = "Retail list price" if entry["basis"] == "list" else "Net receipts"
        tiers = entry["tiers"]
        if len(tiers) == 1:
            rate = f"{percent(tiers[0][1])} of net receipts" if entry["basis"] == "net" else f"{percent(tiers[0][1])} of list price on all copies"
            out.append(f"  {labels[entry['format']]:<12}{basis:<22}{rate}")
            continue
        for index, (start, rate) in enumerate(tiers):
            upto = f"copies {start + 1:,} to {tiers[index + 1][0]:,}" if index + 1 < len(tiers) else f"all copies beyond {start:,}"
            if index == 0:
                upto = f"the first {tiers[1][0]:,} copies"
            out.append(f"  {labels[entry['format']] if index == 0 else '':<12}{basis if index == 0 else '':<22}{percent(rate)} on {upto}")
    deep, reserve = schedule["deep_discount"], schedule["reserve"]
    out += ["", f"  Deep-discount sales: copies sold at a discount of {deep['threshold']}% or more from retail list price,",
            f"    in any format: {percent(deep['rate'])} of net receipts.",
            f"  Reserve against returns: not more than {reserve['cap']}% of the royalties earned in an accounting period on",
            f"    hardcover and paperback copies; released in full in the {ordinal(reserve['release_after'])} accounting period after the",
            "    period in which it is withheld.",
            f"  Advance against all royalties: ${money(schedule['advance'])}"]
    return "\n".join(out)


def ordinal(number):
    return {1: "first", 2: "second", 3: "third", 4: "fourth"}[number]


def statements(account):
    out = [f"Royalty statements for {account['title']} ({account['author']['name']})", "",
           f"  {'Period':<10}{'Issued':<13}{'Version':<11}{'Payable':>14}"]
    for entry in account["statements"]:
        out.append(f"  {entry['period']:<10}{entry['issued']:<13}{entry['version']:<11}{money(entry['payable']):>14}")
    return "\n".join(out)


def payments(account):
    out = [f"Payments to {account['author']['name']}, account {account['author']['account']}", "",
           f"  {'Date':<13}{'For period':<12}{'Amount':>14}   Reference"]
    for entry in account["payments"]:
        out.append(f"  {entry['date']:<13}{entry['period']:<12}{money(entry['amount']):>14}   {entry['reference']}")
    return "\n".join(out)


def current(account, period, issued):
    """The statement of each period before ``period`` as it stood on ``issued``: its latest version issued by then."""
    found = {}
    for entry in account["statements"]:
        if entry["period"] < period and entry["issued"] <= issued:
            if entry["period"] not in found or entry["issued"] > found[entry["period"]]["issued"]:
                found[entry["period"]] = entry
    return [found[key] for key in sorted(found)]


def figures(line):
    return [Decimal(line["gross"]), Decimal(line["returns"]), Decimal(line["receipts"]), Decimal(line["royalty"])]


def statement(account, period, version):
    chosen = [entry for entry in account["statements"] if entry["period"] == period and (version is None or entry["version"] == version)]
    if not chosen:
        sys.exit(f"there is no {version or ''} statement for {period}; see: python portal.py statements")
    entry = max(chosen, key=lambda entry: entry["issued"])
    publisher, author = account["publisher"], account["author"]
    rule = "=" * WIDTH
    out = [rule, f"{publisher['name'].upper()}", publisher["address"], f"{publisher['department']}", rule,
           f"ROYALTY STATEMENT {entry['number']}", "",
           f"  Author:          {author['name']}  (account {author['account']})",
           f"  Title:           {account['title']}"]
    for item in account["formats"]:
        out.append(f"  ISBN {item['label']:<11} {item['isbn']}   list price ${item['list_price']}")
    out += [f"  Period:          {entry['period']}", f"  Issued:          {entry['issued']}", f"  Version:         {entry['version']}"]
    if entry.get("remark"):
        out += ["", *wrap(entry["remark"], "  ")]
    out += ["", "ACCOUNT SUMMARY", "-" * WIDTH]
    for label, key in [("Balance brought forward", "brought_forward"), ("Royalties earned this period", "earned"),
                       ("Reserve against returns held this period", "reserve_held"),
                       ("Reserve against returns released this period", "reserve_released"),
                       ("Balance", "balance"), ("Amount payable", "payable")]:
        out.append(f"  {label:<60}{money(entry[key]):>20}")
    earlier = current(account, period, entry["issued"])
    out += ["", "SALES DETAIL", "-" * WIDTH]
    for item in account["formats"]:
        lines = entry["lines"].get(item["format"], [])
        if not lines:
            continue
        out += [f"{item['label'].upper()}  ISBN {item['isbn']}  list price ${item['list_price']}", ""]
        for line in lines:
            out.append(f"  {line['line']}" + (f" ({line['discount']}% discount)" if line["discount"] else ""))
            out.append(f"    {'':<16}{'Gross copies':>14}{'Returns':>10}{'Net copies':>12}{'Net receipts':>16}{'Rate applied':>16}{'Royalty':>16}")
            now = figures(line)
            prior = [Decimal(0)] * 4
            for before in earlier:
                for match in before["lines"].get(item["format"], []):
                    if match["line"] == line["line"]:
                        prior = [a + b for a, b in zip(prior, figures(match))]
            year = [a + b for a, b in zip(prior, now)]
            opening = [Decimal(0)] * 4
            for match in account["opening"].get(item["format"], []):
                if match["line"] == line["line"]:
                    opening = figures(match)
            life = [a + b for a, b in zip(opening, year)]
            for label, values, rate in [("This period", now, line["rate"]), ("Prior periods", prior, ""),
                                        ("Year to date", year, ""), ("Life to date", life, "")]:
                gross, returns, receipts, royalty = values
                out.append(f"    {label:<16}{gross:>14,}{returns:>10,}{count(gross - returns):>12}{money(receipts):>16}{rate:>16}{money(royalty):>16}")
            out.append("")
    out += ["NOTES AND GLOSSARY", "-" * WIDTH]
    for term, text in account["notes"]:
        out += wrap(f"{term}. {text}", "  ") + [""]
    out.append(rule)
    return "\n".join(out)


def main(arguments):
    account = load()
    if arguments == ["contract"]:
        print(contract(account))
    elif arguments == ["statements"]:
        print(statements(account))
    elif arguments == ["payments"]:
        print(payments(account))
    elif len(arguments) == 2 and arguments[0] == "statement":
        print(statement(account, arguments[1], None))
    elif len(arguments) == 4 and arguments[0] == "statement" and arguments[2] == "--version" and arguments[3] in ("original", "reissued"):
        print(statement(account, arguments[1], arguments[3]))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
