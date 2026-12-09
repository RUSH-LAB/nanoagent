"""A restaurant's emailed receipt, read from a case's starting file: its item lines by section, its tax rates and its
promo, as bill.receipt takes them."""

import re
from email import policy
from email.parser import BytesParser
from pathlib import Path

from bill import coupon, line

FILES = Path(__file__).resolve().parent.parent / "use-cases/files"
ITEM = re.compile(r"(\d+)  (.+?)\s{2,}(\d+\.\d{2})")
RULE = re.compile(r"-{10,}")


def body(stored):
    """The plain-text body of the email stored at use-cases/files/<stored>."""
    with open(FILES / stored, "rb") as file:
        return BytesParser(policy=policy.default).parse(file).get_body(preferencelist=("plain",)).get_content()


def items(text):
    """[(section or None, item name, line total)] of every item line between the first rule and the subtotal."""
    found, section, started = [], None, False
    for raw in text.splitlines():
        stripped = raw.strip()
        if not started:
            started = bool(RULE.fullmatch(stripped))
        elif stripped.startswith("Subtotal"):
            return found
        elif match := ITEM.fullmatch(stripped):
            found.append((section, match.group(2), match.group(3)))
        elif stripped and not RULE.fullmatch(stripped):
            section = stripped
    raise ValueError("the receipt has no Subtotal line after its items")


def lines(text, who):
    """bill.line of every item, its kind and who shared it from ``who`` ({item name: (kind, [people])}), which must
    name exactly the receipt's items."""
    named = [name for _, name, _ in items(text)]
    if sorted(named) != sorted(who) or len(set(named)) != len(named):
        raise ValueError(f"the receipt's items {sorted(named)} are not the ones the prompt shares out, {sorted(who)}")
    return [line(name, total, 1, who[name][0], who[name][1]) for _, name, total in items(text)]


def percent(text, label, after=""):
    """The percent the receipt line starting with ``label`` states, followed by ``after``: 8.875 of 'Sales Tax 8.875%'."""
    match = re.search(rf"^{re.escape(label)} (\d+(?:\.\d+)?)%{re.escape(after)}\s", text, re.M)
    if not match:
        raise ValueError(f"the receipt has no line {label!r} with a percent{after}")
    return match.group(1)


def promo(text):
    """The receipt's 'Promo: N% off <Section>' as a percent coupon on every item of that section."""
    match = re.search(r"^Promo: (\d+(?:\.\d+)?)% off (.+?)\s{2,}-", text, re.M)
    if not match:
        raise ValueError("the receipt has no promo line")
    named = [name for section, name, _ in items(text) if section and section.lower() == match.group(2).lower()]
    return coupon("percent", match.group(1), named)
