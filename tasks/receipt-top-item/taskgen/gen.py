"""Writes receipt-top-item's receipt photos from the receipts in the task's verifiers/receipts.py: each printed as a till
prints it (store header, date and register, item lines with their quantity or weight line and discounts, subtotal,
tax, total, tender), in a receipt printer's monospace on thermal paper, slightly turned as a phone takes it.

    uv run python gen.py <repo root>
"""

import random
import sys
from decimal import Decimal
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path(sys.argv[1])
T = REPO / "tasks/receipt-top-item"
sys.path.insert(0, str(T / "verifiers"))
from receipts import RECEIPTS, amount, totals  # noqa: E402

WIDTH = 40  # characters a line
SIZE, MARGIN = 30, 70
FONT = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", SIZE)
CHAR = FONT.getbbox("M")[2]
ROW = int(SIZE * 1.35)


def both(left, right):
    return left + " " * max(1, WIDTH - len(left) - len(right)) + right


def money(value):
    return f"{value:.2f}"


def lines(case, receipt):
    out = [text.center(WIDTH) for text in receipt["header"]] + ["", receipt["when"].ljust(WIDTH), receipt["till"], ""]
    for name, how, discount in receipt["items"]:
        mark = " T" if name in receipt["taxable"] else "  "
        out.append(both(name, money(amount(how)) + mark))
        if how[0] == "qty":
            out.append(f"   {how[1]} @ {money(Decimal(how[2]) / 100)}")
        elif how[0] == "lb":
            out.append(f"   {how[1]} lb @ {money(Decimal(how[2]) / 100)} /lb")
        if discount:
            cut = money(Decimal(discount[1]) / 100)
            out.append(both("   " + discount[0], (f"{cut}-" if case == "005" else f"-{cut}") + "  "))
    subtotal, tax, total = totals(receipt)
    saved = sum((Decimal(item[2][1]) / 100 for item in receipt["items"] if item[2]), Decimal("0.00"))
    out += ["", both("SUBTOTAL", money(subtotal) + "  "), both("TAX 8.25%", money(tax) + "  "),
            both("**** TOTAL", money(total) + "  "), "", both(receipt["tender"], money(total) + "  "),
            both("CHANGE", "0.00  "), "", f"ITEMS SOLD {len(receipt['items'])}"]
    if saved:
        out.append(f"YOU SAVED {money(saved)} TODAY")
    return out + ["", "THANK YOU".center(WIDTH)]


for case, receipt in RECEIPTS.items():
    text = lines(case, receipt)
    paper = Image.new("RGB", ((WIDTH + 4) * CHAR, (len(text) + 4) * ROW), (250, 248, 242))
    draw = ImageDraw.Draw(paper)
    for index, line in enumerate(text):
        draw.text((2 * CHAR, (2 + index) * ROW), line, font=FONT, fill=(45, 45, 50))
    paper = paper.filter(ImageFilter.GaussianBlur(0.7))
    turn = random.Random(f"receipt:{case}").uniform(-2.0, 2.0)
    photo = Image.new("RGB", (paper.width + 2 * MARGIN, paper.height + 2 * MARGIN), (118, 104, 92))
    photo.paste(paper, (MARGIN, MARGIN))
    photo = photo.rotate(turn, resample=Image.BICUBIC, fillcolor=(118, 104, 92))
    (T / f"use-cases/files/{case}").mkdir(parents=True, exist_ok=True)
    photo.save(T / f"use-cases/files/{case}/receipt.jpg", quality=88)
    print(case, len(text), "lines")
