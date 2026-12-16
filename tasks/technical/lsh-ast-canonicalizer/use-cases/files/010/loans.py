"""Loans for the Eastside branch's lending library: books, DVDs and the fines on late returns."""

from dataclasses import dataclass, field
from datetime import date, timedelta

__all__ = ["Book", "Dvd", "Loan", "fines_due"]
__version__ = "1.3"

DAILY_FINE = 0.25
MAX_FINE = 10.00


@dataclass
class Book:
    title: str
    author: str
    isbn: str
    loan_days = 21

    def describe(self):
        return f"{self.title} by {self.author}"

    def due(self, date):
        return date + timedelta(days=self.loan_days)


@dataclass
class Dvd:
    title: str
    minutes: int
    loan_days = 7
    daily_fine = 1.00

    def describe(self):
        hours, minutes = divmod(self.minutes, 60)
        return f"{self.title} (DVD, {hours}h{minutes:02d})"

    def due(self, date):
        return date + timedelta(days=self.loan_days)


@dataclass
class Loan:
    item: object
    patron: str
    out: date
    returned: date | None = None
    renewals: list = field(default_factory=list)

    def __post_init__(self):
        self.due = self.item.due(self.out)

    def renew(self, date):
        if len(self.renewals) >= 2:
            raise ValueError(f"{self.item.describe()} was already renewed twice")
        self.renewals.append(date)
        self.due = self.item.due(date)

    def days_late(self, today=None):
        end = self.returned or today or date.today()
        return max(0, (end - self.due).days)

    def __str__(self):
        return f"{self.patron}: {self.item.describe()}, due {self.due:%b %d}"


def fine(loan, date=None):
    rate = getattr(loan.item, "daily_fine", DAILY_FINE)
    return min(MAX_FINE, round(loan.days_late(date) * rate, 2))


def fines_due(loans, date=None):
    owed = {}
    for loan in loans:
        if (amount := fine(loan, date)) > 0:
            owed[loan.patron] = owed.get(loan.patron, 0) + amount
    return dict(sorted(owed.items(), key=lambda pair: (-pair[1], pair[0])))
