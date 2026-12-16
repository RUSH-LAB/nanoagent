"""Use case 009 of av-coin-change: 1001 exercise books from the pack sizes on the supplier's saved product page."""

import re
from pathlib import Path

from coins import answer, check_answer

PAGE = Path(__file__).resolve().parent.parent / "use-cases/files/009/Exercise_books_Brightline_Education.html"
# The pack sizes offered in the page's pack-size menu.
MENU = re.search(r'<select id="pack".*?</select>', PAGE.read_text(encoding="utf-8"), re.S)[0]
SIZES = sorted(int(size) for size in re.findall(r"Pack of (\d+) books", MENU))
AMOUNT = 1001
EXPECTED = answer(SIZES, AMOUNT)


def check(run):
    return check_answer(run, SIZES, AMOUNT)
