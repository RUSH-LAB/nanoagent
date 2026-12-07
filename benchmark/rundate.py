"""Dates that move with the run: a case with ``"dates": "relative"`` writes every date in its prompt and text
files as a placeholder, rendered from the run's date (the host's local date when the run starts) before the
agent starts. The agent sees only rendered text; its harness and sandbox tell it today's date, as in real use.

A placeholder is ``{{STEPS}}`` or ``{{STEPS|FORMAT}}``. STEPS start from the run's date and apply in order:

  * ``+Nd`` / ``-Nd``: N days later / earlier;
  * ``+Nm`` / ``-Nm``: the 1st of the month N months later / earlier (``+0m``: the 1st of this month);
  * ``>mon`` ... ``>sun``: forward to that weekday, the day itself counting.

FORMAT is text with these directives (default ``%Y-%m-%d``): %Y 2027, %y 27, %m 03, %-m 3, %d 05, %-d 5,
%o 5th (the day with its ordinal suffix), %B March, %b Mar, %A Saturday, %a Sat, %% a percent sign. Names are
English, whatever the machine's locale. ``{{+14d|%A, %B %o}}`` renders "Saturday, March 20th"; ``{{+2m>sat}}``,
the first Saturday of the month after next, as 2027-02-06.

Anything else between ``{{`` and ``}}``, or a ``{{`` or ``}}`` left over, is an error: a relative case's text
holds no other braces. Only standard-library Python, as verifiers import it in their task's Python (plugins.JUDGE
loads it as the module ``rundate``, its ``today`` the run's date).
"""

import re
from datetime import date, timedelta

# The run's date, set by plugins.JUDGE for a relative case's verifier.
today: date | None = None

WEEKDAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
DAY_NAMES = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
MONTH_NAMES = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
STEP = re.compile(r"([+-]\d+)([dm])|>(" + "|".join(WEEKDAYS) + ")")
PLACEHOLDER = re.compile(r"\{\{([^{}|]*)(?:\|([^{}]*))?\}\}")
DIRECTIVE = re.compile(r"%(-?.)")


def day(steps: str, start: date) -> date:
    """The date ``steps`` (a placeholder's STEPS) name, counted from ``start``."""
    at, position = start, 0
    while position < len(steps):
        step = STEP.match(steps, position)
        if step is None:
            raise ValueError(f"{steps!r} is not a placeholder's steps: +Nd, -Nd, +Nm, -Nm or >mon ... >sun, at {steps[position:]!r}")
        count, unit, weekday = step.groups()
        if weekday:
            at += timedelta(days=(WEEKDAYS.index(weekday) - at.weekday()) % 7)
        elif unit == "d":
            at += timedelta(days=int(count))
        else:
            months = at.year * 12 + at.month - 1 + int(count)
            at = date(months // 12, months % 12 + 1, 1)
        position = step.end()
    if position == 0:
        raise ValueError("a placeholder needs at least one step, such as +0d for the run's date")
    return at


def ordinal(number: int) -> str:
    return f"{number}{'th' if 10 <= number % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(number % 10, 'th')}"


def formatted(at: date, form: str) -> str:
    """``at`` written in ``form`` (a placeholder's FORMAT)."""
    values = {
        "Y": f"{at.year:04d}", "y": f"{at.year % 100:02d}", "m": f"{at.month:02d}", "-m": str(at.month), "d": f"{at.day:02d}",
        "-d": str(at.day), "o": ordinal(at.day), "B": MONTH_NAMES[at.month - 1], "b": MONTH_NAMES[at.month - 1][:3],
        "A": DAY_NAMES[at.weekday()], "a": DAY_NAMES[at.weekday()][:3], "%": "%",
    }

    def value(directive: re.Match) -> str:
        if directive.group(1) not in values:
            raise ValueError(f"{form!r} has %{directive.group(1)}, not a directive of a placeholder's format")
        return values[directive.group(1)]

    return DIRECTIVE.sub(value, form)


def placeholders(text: str) -> list[tuple[str, str]]:
    """Each placeholder of ``text``, as its (STEPS, FORMAT), in order."""
    return [(steps, form or "%Y-%m-%d") for steps, form in PLACEHOLDER.findall(text)]


def render(text: str, start: date) -> str:
    """``text`` with every placeholder written for a run on ``start``."""
    out = PLACEHOLDER.sub(lambda found: formatted(day(found.group(1), start), found.group(2) or "%Y-%m-%d"), text)
    if stray := re.search(r"\{\{|\}\}", out):
        raise ValueError(f"{stray.group()} is not part of a placeholder, near {out[max(0, stray.start() - 40):stray.end() + 40]!r}")
    return out
