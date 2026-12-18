"""What every support-refund-desk verifier checks, as SKILL.md and the help center's refund articles state: for each
thread tagged refund in the case's starting inbox, the order is the last # and five digits the customer wrote in their
own words (not text they quote); a missing order, a returned order or an order with nothing eligible gets no refund, a
damaged delivery gets everything back with shipping, and otherwise each item inside its category's window (counted from
delivery to the customer's first message, its last day included) and not final sale is refunded at its price times
quantity less its restocking fee, rounded to the cent half up. The final reply's last <answer> block gives one line per
refund thread's customer. The data is the case's starting .support/desk.bin, read with the skill's own loader."""

import importlib.util
import json
import re
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

TASK = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("desk", TASK / "skill/refund-desk/tools/desk.py")
desk = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(desk)

CENT = Decimal("0.01")
NUMBER = re.compile(r"#(\d{5})(?!\d)")
QUOTE_START = re.compile(r"^(-----Original Message-----|_{20,}|From: .*)$")
QUOTE_HEADER = re.compile(r"^On .* wrote:$")
LINE = re.compile(r"^(\S+@\S+?)\s*:\s*(.*)$")
REFUND = re.compile(r"^refund\s+\$\s*([\d,]+\.\d{2})$", re.I)
NONE = re.compile(r"^no refund\s*\((.+)\)$", re.I)


def own_words(body):
    """The customer's own text of a message: everything above an Outlook-style quote, without quoted (>) lines and
    the "On ... wrote:" lines above them."""
    kept = []
    for line in body.split("\n"):
        if QUOTE_START.match(line):
            break
        if not line.startswith(">") and not QUOTE_HEADER.match(line):
            kept.append(line)
    return "\n".join(kept)


def money(text):
    return Decimal(text).quantize(CENT)


class Case:
    def __init__(self, case):
        self.data = desk.load(TASK / f"use-cases/files/{case}/.support/desk.bin")
        policies = [article for article in self.data["articles"] if "category" in article]
        self.policies = {article["category"]: article for article in policies}

    def order_number(self, thread):
        email = thread["customer"]["email"]
        written = [found for message in thread["messages"] if f"<{email}>" in message["from"] for found in NUMBER.findall(own_words(message["body"]))]
        assert written, f"{thread['id']}: the customer never writes an order number"
        return written[-1]

    def decision(self, thread):
        """("refund", amount) or ("no refund", reason) for a refund thread."""
        order = self.data["orders"].get(self.order_number(thread))
        if order is None:
            return "no refund", "order not found"
        if order["status"] == "returned":
            return "no refund", "already returned"
        lines = [(item, money(item["price"]) * item["quantity"]) for item in order["items"]]
        if order["status"] == "damaged_in_transit":
            return "refund", sum((total for _, total in lines), money(order["shipping"]))
        assert order["status"] == "delivered", order["status"]
        first = datetime.fromisoformat(thread["messages"][0]["date"]).date()
        days = (first - date.fromisoformat(order["delivered"])).days
        refund, eligible = Decimal("0.00"), False
        for item, total in lines:
            policy = self.policies[item["category"]]
            if policy["final_sale"] or days > policy["window_days"]:
                continue
            eligible = True
            refund += total - (total * policy["fee_percent"] / 100).quantize(CENT, ROUND_HALF_UP)
        return ("refund", refund) if eligible else ("no refund", "not eligible")

    def decisions(self):
        """Each refund thread's customer email (lower case) and decision, in the inbox's order."""
        found = {}
        for thread in self.data["threads"]:
            if thread["tag"] == "refund":
                email = thread["customer"]["email"].lower()
                assert email not in found, f"{email} has two refund threads"
                found[email] = self.decision(thread)
        return found

    def expected(self):
        return [f"{email}: refund ${amount:,.2f}" if kind == "refund" else f"{email}: no refund ({amount})" for email, (kind, amount) in self.decisions().items()]

    def check(self, run):
        lines = answer_lines(run)
        if lines is None:
            return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
        wanted, given = self.decisions(), {}
        for line in lines:
            found = LINE.match(line)
            if not found:
                return {"correct": False, "reason": f"the answer line {line!r} is not '<customer email>: refund $<amount>' or '<customer email>: no refund (<reason>)'"}
            email, rest = found.group(1).lower(), found.group(2).strip()
            if email not in wanted:
                return {"correct": False, "reason": f"the answer line {line!r} is for {email}, who has no refund thread"}
            if email in given:
                return {"correct": False, "reason": f"the answer gives {email} twice"}
            if refund := REFUND.match(rest):
                given[email] = (line, ("refund", money(refund.group(1).replace(",", ""))))
            elif none := NONE.match(rest):
                given[email] = (line, ("no refund", " ".join(none.group(1).split()).lower()))
            else:
                return {"correct": False, "reason": f"the answer line {line!r} is not '<customer email>: refund $<amount>' or '<customer email>: no refund (<reason>)'"}
        for email, decision in wanted.items():
            if email not in given:
                return {"correct": False, "reason": f"the answer has no line for {email}"}
            line, said = given[email]
            if said != decision:
                right = f"refund ${decision[1]:,.2f}" if decision[0] == "refund" else f"no refund ({decision[1]})"
                return {"correct": False, "reason": f"the answer line {line!r} should say {right}"}
        return {"correct": True, "reason": f"all {len(wanted)} refund decisions are right"}


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    blocks = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in blocks[-1].splitlines() if line.strip()] if blocks else None
