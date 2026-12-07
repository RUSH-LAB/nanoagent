"""Prints cases 001, 004 and 005's PDF statements from the lines in their verifiers, as the provider sends them:
charges, the network discount and the allowed amount per line, insurance pending.
uv run --with reportlab python statements.py <repo>"""

import importlib
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

TASK = Path(sys.argv[1]) / "tasks/pc-claim-allocation"
sys.path.insert(0, str(TASK / "verifiers"))
from claims import cents, money  # noqa: E402

FILES = {"001": "statement.pdf", "004": "statement.pdf", "005": "itemized-bill.pdf"}
DATES = {"001": "11/21/2026", "004": "11/16/2026", "005": "11/04/2026"}


def dollars(amount):
    whole, part = money(amount).split(".")
    return f"{int(whole):,}.{part}"


styles = getSampleStyleSheet()
for case, name in FILES.items():
    v = importlib.import_module(f"verifier_{case}")
    rows = [["Date", "Code", "Description", "Charges", "Network discount", "Allowed"]]
    charge = allowed = 0
    for date, code, description, billed, allow in v.LINES:
        charge, allowed = charge + cents(billed), allowed + cents(allow)
        rows.append([date, code, description, billed, f"({dollars(cents(billed) - cents(allow))})", allow])
    rows.append(["", "", "Totals", dollars(charge), f"({dollars(charge - allowed)})", dollars(allowed)])
    table = Table(rows, colWidths=[62, 70, 196, 64, 78, 64], repeatRows=1)
    table.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 8), ("ALIGN", (3, 0), (-1, -1), "RIGHT"),
                               ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
                               ("LINEABOVE", (0, -1), (-1, -1), 0.6, colors.black),
                               ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                               ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold")]))
    story = [
        Paragraph(v.PROVIDER, styles["Title"]),
        Paragraph(v.TITLE, styles["Heading2"]),
        Paragraph(f"Patient: {v.PATIENT}<br/>Account number: {v.ACCOUNT}<br/>Insurance claim number: {v.CLAIM}<br/>"
                  f"Statement date: {DATES[case]}", styles["BodyText"]),
        Spacer(1, 12), table, Spacer(1, 12),
        Paragraph("Network discount: the difference between our charges and the amount allowed under your insurer's "
                  "network agreement. You are not responsible for this amount.", styles["BodyText"]),
        Paragraph("Insurance payments: 0.00 (claim submitted, payment pending)<br/>"
                  "Patient balance: pending insurance processing. Please do not pay until you receive your final "
                  "statement.", styles["BodyText"]),
    ]
    out = TASK / "use-cases/files" / case / name
    SimpleDocTemplate(str(out), pagesize=letter, title=v.TITLE, author=v.PROVIDER, invariant=1).build(story)
    print("wrote", out)
