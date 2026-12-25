"""TurboTax: a person's US federal tax returns, with Form 1040 for tax year 2025 worked out by the IRS's own rules.

The tools (connector.json, 12) are our own, names and descriptions too. Intuit has a connector, but its tool list shows no
arguments without an account; its help page says it estimates a refund and does not change a return. No connector with a licence
found on 2026-12-25 keeps a return: opentax (AGPL) is a command line, irs-taxpayer-mcp (MIT) only calculates. The errand
followed is MyPCBench's: open the return begun, look over its wages and deductions, review what is owed, look up older returns.

What is worked out: wages, interest, dividends, sales of securities, freelance profit and unemployment; student loan interest and half
of the self-employment tax; the larger of the standard and the itemized deduction; the deductions for business income, tips,
overtime, car loans and seniors; the tax; the child tax credit, the credits for other dependents and for earned income; and
self-employment tax. Any other form, deduction or credit is refused by name, and so is an income above $200,000 ($250,000 on a
joint return, $125,000 on a separate one), where Forms 8959 and 8960 add taxes; below it Form 6251 adds none here. State returns,
extensions and amended returns are not made. The rules, read on irs.gov on 2026-12-25, all for 2025:

  * Instructions for Form 1040 (instructions/i1040gi): the lines, rounding, standard deduction (line 12e) and its worksheet for
    dependents, Tax Table and Tax Computation Worksheet, Qualified Dividends and Capital Gain Tax Worksheet (line 16), the earned
    income credit and its table (line 27a), student loan interest (Schedule 1, line 21), Schedule 1-A, the penalty (line 38), who
    needs Form 8615, and the limit of social security tax withheld, $10,918.20 (Schedule 3, line 11);
  * the forms themselves (pub/irs-prior): Schedules A, D, SE, 1-A and 8812, and Form 8995;
  * Topic 409: the most a loss from sales takes off, $3,000, or $1,500 on a separate return; Publication 526: cash gifts count up to
    60% of the adjusted gross income; Revenue Procedure 2024-40: the numbers behind the earned income credit table;
  * individuals/validating-your-electronically-filed-tax-return: the prior year's adjusted gross income signs a return, 0 for a
    first one.

Our choices, where these rules ask what the app does not:

  * everybody on a return has a social security number valid for work, nobody else claims the same child, and what the user enters
    as deductible is so; the limits of the forms are applied to it;
  * a married person who files separately gets no earned income credit (the rule for separated spouses is not supported), and
    no boxes for the spouse's age or blindness; someone who can be claimed by another gets none either;
  * each amount on a line is rounded to whole dollars, as the instructions allow; a loss beyond the limit is not carried on;
  * a penalty for paying too late or too little is not worked out, only pointed out; a refund's date and way of payment are not told;
  * tips and overtime above the pay on the forms, and more income tax withheld than a form has income, are refused;
  * a return is not filed while something needs attention, nor with a prior year's income that is not that of the 2024 return;
  * a filed return is final.

The data file: ``user`` {name, email} and ``returns``, one for each tax year, at most one of them, 2025's, ``in_progress``.

  * A return has ``tax_year``, ``status``, ``filing_status`` (STATUSES), ``taxpayer`` and maybe ``spouse`` {name, birth_date, and maybe blind,
    can_be_claimed}, maybe ``spouse_itemizes``, ``dependents`` (the arguments of add_dependent), ``forms`` {id, form, payer, person,
    amounts}, with FORMS' names of amounts, and ``deductions``, with DEDUCTIONS' names.
  * A filed one also has ``filed_on`` and ``totals`` {adjusted_gross_income, total_tax, federal_refund, and state_refund unless there was no
    state return}; a refund below zero was owed. An older year's totals are taken as given, 2025's must be what the app works out.
"""

import copy
import math
from collections import Counter
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from apps import App, ToolError, problem

YEAR = 2025
SINGLE, JOINT, SEPARATE, HEAD, SURVIVING = STATUSES = ("single", "married_filing_jointly", "married_filing_separately", "head_of_household", "qualifying_surviving_spouse")
STANDARD = {SINGLE: 15750, JOINT: 31500, SEPARATE: 15750, HEAD: 23625, SURVIVING: 31500}
LIMIT = {SINGLE: 200000, JOINT: 250000, SEPARATE: 125000, HEAD: 200000, SURVIVING: 200000}
# Where the 12%, 22%, 24% and 32% rates begin, and up to where a long-term gain is not taxed.
BRACKETS = {SINGLE: (11925, 48475, 103350, 197300), JOINT: (23850, 96950, 206700, 394600), HEAD: (17000, 64850, 103350, 197300)}
BRACKETS |= {SEPARATE: BRACKETS[SINGLE], SURVIVING: BRACKETS[JOINT]}
GAINS_UNTAXED = {SINGLE: 48350, SEPARATE: 48350, JOINT: 96700, SURVIVING: 96700, HEAD: 64750}
# By children, at most 3: the rate and the most earnings it counts, the credit's most, the rate it falls by, from which income, and a joint return's.
EARNED_CREDIT = (("0.0765", 8490, 649, "0.0765", 10620, 17730), ("0.34", 12730, 4328, "0.1598", 23350, 30470), ("0.4", 17880, 7152, "0.2106", 23350, 30470), ("0.45", 17880, 8046, "0.2106", 23350, 30470))
SOCIAL_SECURITY_WAGES, SOCIAL_SECURITY_TAX = 176100, Decimal("10918.20")
DUE = "2026-04-15"
FORMS = {
    "W-2": ("wages", "federal_tax_withheld", "social_security_wages", "social_security_tax_withheld", "medicare_wages", "medicare_tax_withheld", "state_tax_withheld"),
    "1099-INT": ("interest", "treasury_interest", "federal_tax_withheld", "tax_exempt_interest"),
    "1099-DIV": ("ordinary_dividends", "qualified_dividends", "capital_gain_distributions", "federal_tax_withheld"),
    "1099-B": ("short_term_proceeds", "short_term_cost", "long_term_proceeds", "long_term_cost", "federal_tax_withheld"),
    "1099-NEC": ("income", "expenses", "federal_tax_withheld"),
    "1099-G": ("unemployment", "federal_tax_withheld"),
}
DEDUCTIONS = (
    *("student_loan_interest", "medical_expenses", "state_local_income_tax", "property_tax", "mortgage_interest", "charity_cash", "charity_goods"),
    *("qualified_tips", "qualified_overtime", "car_loan_interest", "estimated_tax_payments"),
)
CHILDREN = ("child", "sibling_or_descendant")
TEXT, FILLED, FLAG, NUMBER = {"type": "string"}, {"type": "string", "pattern": "[^\\s]"}, {"type": "boolean"}, {"type": "number"}


def shape(needed: dict, maybe: dict) -> dict:
    return {"type": "object", "properties": needed | maybe, "required": list(needed), "additionalProperties": False}


PERSON = shape({"name": FILLED, "birth_date": TEXT}, {"blind": FLAG, "can_be_claimed": FLAG})
DEPENDENT = shape(
    {"name": FILLED, "birth_date": TEXT, "relationship": {"type": "string", "enum": [*CHILDREN, "parent", "other_relative", "not_related"]}, "months_lived_with_you": {"type": "integer", "minimum": 0, "maximum": 12}},
    {"full_time_student": FLAG, "disabled": FLAG},
)
FORM = shape({"id": FILLED, "form": {"type": "string", "enum": list(FORMS)}, "payer": FILLED, "person": {"type": "string", "enum": ["taxpayer", "spouse"]}, "amounts": {"type": "object"}}, {})
RETURN = shape(
    {
        "tax_year": {"type": "integer", "minimum": 2000, "maximum": YEAR}, "status": {"type": "string", "enum": ["in_progress", "filed"]}, "filing_status": {"type": "string", "enum": list(STATUSES)},
        "taxpayer": PERSON, "dependents": {"type": "array", "items": DEPENDENT}, "forms": {"type": "array", "items": FORM}, "deductions": {"type": "object"},
    },
    {"spouse": PERSON, "spouse_itemizes": FLAG, "filed_on": TEXT, "totals": shape(dict.fromkeys(("adjusted_gross_income", "total_tax", "federal_refund"), NUMBER), {"state_refund": NUMBER})},
)
DATA = shape({"user": shape({"name": FILLED, "email": FILLED}, {}), "returns": {"type": "array", "items": RETURN}}, {})


def dollars(amount: Decimal) -> int:
    return int(amount.quantize(Decimal(1), ROUND_HALF_UP))


def share(rate: str, amount: Decimal | int) -> int:
    return dollars(Decimal(rate) * amount)


def day(text: str, field: str) -> date:
    try:
        if (read := date.fromisoformat(text)).isoformat() == text:
            return read
    except ValueError:
        pass
    raise ToolError(f"{field}: {text!r} is not a date as YYYY-MM-DD")


def tax_on(income: int, status: str) -> int:
    """The Tax Table's tax, that on the middle of the income's row, or from $100,000 the Tax Computation Worksheet's."""
    if income < 5:
        return 0
    middle = Decimal(income)
    if income < 100000:
        low, high = (5, 15) if income < 15 else (15, 25) if income < 25 else (income // (step := 25 if income < 3000 else 50) * step, income // step * step + step)
        middle = Decimal(low + high) / 2
    ends = (0, *BRACKETS[status], math.inf)
    return dollars(sum((Decimal(rate) * (min(middle, ends[at + 1]) - ends[at]) for at, rate in enumerate(("0.1", "0.12", "0.22", "0.24", "0.32")) if middle > ends[at]), Decimal()))


def earned_income_credit(income: int, children: int, joint: bool) -> int:
    """The credit the EIC Table gives: on the middle of the income's $50 row, or of the part of it before the credit ends."""
    rate, enough, most, falls, single, married = EARNED_CREDIT[min(children, 3)]
    start = married if joint else single
    low, high = income // 50 * 50, Decimal(income // 50 * 50 + 50)
    ends = (start + most / Decimal(falls)).quantize(Decimal(1), ROUND_HALF_UP)
    if income < 1 or income >= ends:
        return 0
    if high >= enough and low < start:
        return most
    middle = (low + min(high, ends)) / 2
    return dollars(Decimal(rate) * middle if low < start else max(Decimal(), most - Decimal(falls) * (middle - start)))


class TurboTax(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        years = [item["tax_year"] for item in self.state["returns"]]
        if len(set(years)) != len(years):
            raise ValueError("returns: two are for the same tax year")
        if len({item["taxpayer"]["birth_date"] for item in self.state["returns"]}) > 1:
            raise ValueError("returns: the taxpayer's birth_date is not the same on all")
        for item in self.state["returns"]:
            try:
                self.check_return(item)
            except ToolError as error:
                raise ValueError(f"the {item['tax_year']} return: {error}") from error

    def check_return(self, item: dict) -> None:
        """A ToolError when the return contradicts itself."""
        year, filed = item["tax_year"], item["status"] == "filed"
        if not filed and year != YEAR or filed != ("totals" in item) or filed != ("filed_on" in item):
            raise ToolError(f"only {YEAR} can be in progress, and a filed return, and no other, has filed_on and totals")
        if item["filing_status"] == JOINT and "spouse" not in item:
            raise ToolError("filing_status: a joint return needs the spouse's name and birth_date")
        for person in (item["taxpayer"], *([item["spouse"]] if "spouse" in item else []), *item["dependents"]):
            if not person["name"].strip():
                raise ToolError("name: it is empty")
            if day(person["birth_date"], "birth_date").year > year:
                raise ToolError(f"birth_date: {person['name']} was born after {year}")
            if person.get("relationship") == "not_related" and person["months_lived_with_you"] < 12:
                raise ToolError(f"dependents: {person['name']} is not related to you, and can only be a dependent after living with you all year")
        if twice := [name for name, times in Counter(person["name"].casefold() for person in item["dependents"]).items() if times > 1]:
            raise ToolError(f"dependents: {twice[0]!r} is there twice")
        if item["dependents"] and self.claimed(item):
            raise ToolError("dependents: someone who can be claimed as a dependent cannot claim any")
        if len({form["id"] for form in item["forms"]}) != len(item["forms"]):
            raise ToolError("forms: two have the same id")
        for form in item["forms"]:
            self.check_form(form)
            if form["person"] == "spouse" and item["filing_status"] != JOINT:
                raise ToolError(f"form {form['id']} ({form['form']}, {form['payer']}) is the spouse's, who is only on a joint return")
        self.check_amounts(item["deductions"], DEDUCTIONS, "deductions")
        if item["deductions"].get("charity_goods", 0) > 500:
            raise ToolError("charity_goods: above $500 Form 8283 is needed, which is not supported")
        paid = round(sum(max(0, amounts.get("wages", 0) + amounts.get("income", 0) - amounts.get("expenses", 0)) for amounts in (form["amounts"] for form in item["forms"])), 2)
        if (part := round(item["deductions"].get("qualified_tips", 0) + item["deductions"].get("qualified_overtime", 0), 2)) > paid:
            raise ToolError(f"qualified_tips and qualified_overtime are a part of pay: together they are ${part:,.2f}, more than the ${paid:,.2f} of wages and freelance profit on the return's forms")
        if filed:
            if not date(year, 12, 31) < day(item["filed_on"], "filed_on") <= self.today:
                raise ToolError("filed_on is not after the tax year, or is after the run's date")
            if year == YEAR and {key: value for key, value in item["totals"].items() if key != "state_refund"} != self.totals(self.worked_out(item)):
                raise ToolError(f"its totals are not those worked out from its forms: {self.totals(self.worked_out(item))}")

    def check_amounts(self, amounts: dict, names: tuple, where: str) -> None:
        if unknown := sorted(set(amounts) - set(names)):
            raise ToolError(f"{where}: {', '.join(unknown)} not known. It takes: {', '.join(names)}")
        for name, value in amounts.items():
            if isinstance(value, bool) or not isinstance(value, int | float) or not 0 <= value <= 10**9 or Decimal(str(value)) % Decimal("0.01"):
                raise ToolError(f"{where}: {name} must be an amount in dollars and cents, 0 or more, not {value}")

    def check_form(self, form: dict) -> None:
        amounts, kind = form["amounts"], form["form"]
        self.check_amounts(amounts, FORMS[kind], kind)
        if not any(amounts.values()):
            raise ToolError(f"{kind}: it has no amounts. It takes: {', '.join(FORMS[kind])}")
        if amounts.get("qualified_dividends", 0) > amounts.get("ordinary_dividends", 0):
            raise ToolError("1099-DIV: qualified_dividends are a part of ordinary_dividends, and cannot be more")
        # Boxes that repeat a part of another one are no more income.
        repeated = ("social_security_wages", "medicare_wages", "qualified_dividends", "short_term_cost", "long_term_cost", "expenses")
        if (withheld := amounts.get("federal_tax_withheld", 0) + amounts.get("state_tax_withheld", 0)) and withheld > sum(value for name, value in amounts.items() if "withheld" not in name and name not in repeated):
            raise ToolError(f"{kind}: more income tax is withheld than the form has income")

    def claimed(self, item: dict) -> bool:
        people = [item["taxpayer"], *([item["spouse"]] if item["filing_status"] == JOINT else [])]
        return any(person.get("can_be_claimed") for person in people)

    def normalize_arguments(self, tool: dict, arguments: dict) -> dict:
        """An optional argument that is null or empty is not given."""
        return {key: value for key, value in arguments.items() if key in tool["inputSchema"]["required"] or value not in (None, "", {})}

    # Form 1040.

    def worked_out(self, item: dict) -> dict:
        """The lines of the return, in whole dollars; a ToolError names what the app does not support."""
        status, joint = item["filing_status"], item["filing_status"] == JOINT
        taxpayer, people = item["taxpayer"], [("taxpayer", item["taxpayer"]), *([("spouse", item["spouse"])] if joint else [])]

        def exact(name: str, kinds: tuple = tuple(FORMS), person: str = "") -> Decimal:
            return sum((Decimal(str(form["amounts"].get(name, 0))) for form in item["forms"] if form["form"] in kinds and person in ("", form["person"])), Decimal())

        def entered(*names: str) -> Decimal:
            return sum((Decimal(str(item["deductions"].get(name, 0))) for name in names), Decimal())

        # Schedules C and SE, for each person.
        profits = {who: dollars(exact("income", person=who) - exact("expenses", person=who)) for who, _ in people}
        self_employment_tax = half = subject = 0
        for who, profit in profits.items():
            if (net := share("0.9235", profit)) >= 400:
                room = max(0, SOCIAL_SECURITY_WAGES - dollars(exact("social_security_wages", person=who)))
                tax = share("0.124", min(net, room)) + share("0.029", net)
                self_employment_tax, half, subject = self_employment_tax + tax, half + share("0.5", tax), subject + net
            withheld = [form["amounts"].get("social_security_tax_withheld", 0) for form in item["forms"] if form["person"] == who]
            if sum(Decimal(str(amount)) for amount in withheld) > SOCIAL_SECURITY_TAX:
                raise ToolError(f"The {who}'s W-2s show more than ${SOCIAL_SECURITY_TAX} of social security tax withheld; getting the excess back is not supported")
        # Schedule D; without sales, distributions go on Form 1040 directly, with the same result.
        long = dollars(exact("long_term_proceeds") - exact("long_term_cost") + exact("capital_gain_distributions"))
        gain = long + dollars(exact("short_term_proceeds") - exact("short_term_cost"))
        qualified = dollars(exact("qualified_dividends"))
        preferred = qualified + max(0, min(long, gain))
        lines = {
            "wages": dollars(exact("wages")), "taxable_interest": dollars(exact("interest") + exact("treasury_interest")), "ordinary_dividends": dollars(exact("ordinary_dividends")),
            "capital_gain_or_loss": max(gain, -1500 if status == SEPARATE else -3000), "business_profit_or_loss": sum(profits.values()), "unemployment": dollars(exact("unemployment")),
        }
        total = sum(lines.values())
        unearned = total - lines["wages"] - lines["business_profit_or_loss"]
        born = day(taxpayer["birth_date"], "birth_date")
        if not joint and unearned > 2700 and (born > date(YEAR - 17, 1, 1) or born > date(YEAR - 23, 1, 1) and self.claimed(item)):
            raise ToolError("Form 8615, the tax on a young person's unearned income above $2,700, is not supported")
        loan = min(entered("student_loan_interest"), Decimal(2500)) if status != SEPARATE and not self.claimed(item) else Decimal()
        over = max(0, total - half - (170000 if joint else 85000))
        loan = dollars(loan) - dollars(dollars(loan) * min(Decimal(1), round(Decimal(over) / (30000 if joint else 15000), 3)))
        income = total - half - loan
        if max(income, dollars(exact("medicare_wages")) + subject) > LIMIT[status]:
            raise ToolError(f"An income above ${LIMIT[status]:,} is not supported for {status}: Form 8959 (Additional Medicare Tax) or 8960 (Net Investment Income Tax) may be needed")
        earned = lines["wages"] + lines["business_profit_or_loss"] - half

        # The deductions: standard (line 12e), Schedule A, Schedule 1-A and Form 8995.
        boxes = sum((day(person["birth_date"], "birth_date") < date(YEAR - 64, 1, 2)) + person.get("blind", False) for _, person in people)
        standard = min(STANDARD[status], earned + 450 if earned > 900 else 1350) if self.claimed(item) else STANDARD[status]
        standard += boxes * (2000 if status in (SINGLE, HEAD) else 1600)
        if status == SEPARATE and item.get("spouse_itemizes"):
            standard = 0
        goods = dollars(entered("charity_goods"))
        schedule_a = {
            "medical_above_7.5%_of_income": max(0, dollars(entered("medical_expenses")) - share("0.075", max(0, income))),
            "state_and_local_taxes": min(20000 if status == SEPARATE else 40000, dollars(exact("state_tax_withheld") + entered("state_local_income_tax")) + dollars(entered("property_tax"))),
            "mortgage_interest": dollars(entered("mortgage_interest")),
            "charity": min(dollars(entered("charity_cash")) + goods, share("0.6", max(0, income))),
        }
        itemized = sum(schedule_a.values())
        extra = self.schedule_1a(item, income, entered, [person for _, person in people])
        before = income - max(standard, itemized) - sum(extra.values())
        business = min(share("0.2", max(0, lines["business_profit_or_loss"] - half)), share("0.2", max(0, before - preferred)))
        taxable = max(0, before - business)

        # The tax, with the worksheet for qualified dividends and gains; the 20% rate begins above LIMIT.
        ordinary = max(0, taxable - preferred)
        untaxed = max(0, min(taxable, GAINS_UNTAXED[status]) - ordinary)
        tax = min(tax_on(ordinary, status) + share("0.15", min(taxable, preferred) - untaxed), tax_on(taxable, status))

        # Schedule 8812 and the earned income credit. LIMIT is where the child tax credit begins to fall, or below it.
        near = [person for person in item["dependents"] if person["relationship"] in CHILDREN and person["months_lived_with_you"] > 6]
        children = sum(day(person["birth_date"], "birth_date").year > YEAR - 17 for person in near)
        family = 2200 * children + 500 * (len(item["dependents"]) - children)
        used = min(family, tax)
        credit = self.earned_credit(item, near, earned, income, lines, dollars(exact("tax_exempt_interest")))
        rest = min(family - used, 1700 * children)
        additional = share("0.15", max(0, earned - 2500))
        if children >= 3 and additional < rest:
            additional = max(additional, dollars(exact("social_security_tax_withheld") + exact("medicare_tax_withheld")) + half - credit)
        additional = min(rest, additional)

        payments = {
            "withheld_on_w2": dollars(exact("federal_tax_withheld", ("W-2",))), "withheld_on_1099": dollars(exact("federal_tax_withheld", tuple(FORMS)[1:])), "estimated_tax_payments": dollars(entered("estimated_tax_payments")),
            "earned_income_credit": credit, "additional_child_tax_credit": additional,
        }
        total_tax = tax - used + self_employment_tax
        return {
            "income": {name: amount for name, amount in lines.items() if amount} | {"total_income": total},
            "adjustments": {"half_of_self_employment_tax": half, "student_loan_interest": loan}, "adjusted_gross_income": income,
            "deduction_used": "itemized" if itemized > standard else "standard", "standard_deduction": standard, "itemized_deductions": schedule_a | {"total": itemized},
            "other_deductions": {"qualified_business_income": business} | extra, "taxable_income": taxable,
            "tax": tax, "child_and_dependent_credit": used, "self_employment_tax": self_employment_tax, "total_tax": total_tax,
            "payments_and_refundable_credits": payments | {"total": sum(payments.values())}, "federal_refund": sum(payments.values()) - total_tax,
        }

    def schedule_1a(self, item: dict, income: int, entered: object, people: list[dict]) -> dict[str, int]:
        """The deductions for tips, overtime, a car loan and people of 65; a separate return has only the car loan's."""
        joint = item["filing_status"] == JOINT
        over = max(0, income - (300000 if joint else 150000)) // 1000 * 100
        found = {"tips": max(0, min(25000, dollars(entered("qualified_tips"))) - over), "overtime": max(0, min(25000 if joint else 12500, dollars(entered("qualified_overtime"))) - over)}
        car = math.ceil(max(0, income - (200000 if joint else 100000)) / 1000) * 200
        each = max(0, 6000 - share("0.06", max(0, income - (150000 if joint else 75000))))
        found["seniors"] = each * sum(day(person["birth_date"], "birth_date") < date(YEAR - 64, 1, 2) for person in people)
        if item["filing_status"] == SEPARATE:
            found = dict.fromkeys(found, 0)
        return found | {"car_loan_interest": max(0, min(10000, dollars(entered("car_loan_interest"))) - car)}

    def earned_credit(self, item: dict, near: list[dict], earned: int, income: int, lines: dict, exempt: int) -> int:
        joint = item["filing_status"] == JOINT
        births = [day(item[who]["birth_date"], "birth_date") for who in ("taxpayer", "spouse") if who == "taxpayer" or joint]
        investment = exempt + lines["taxable_interest"] + lines["ordinary_dividends"] + max(0, lines["capital_gain_or_loss"])
        if item["filing_status"] == SEPARATE or self.claimed(item) or investment > 11950:
            return 0
        children = 0
        for person in near:
            born = day(person["birth_date"], "birth_date")
            young = born.year > YEAR - 19 or person.get("full_time_student", False) and born.year > YEAR - 24
            children += person.get("disabled", False) or young and born > min(births)
        if not children and not any(date(YEAR - 65, 12, 31) < born < date(YEAR - 24, 1, 2) for born in births):
            return 0
        credit = earned_income_credit(earned, children, joint)
        falls = EARNED_CREDIT[min(children, 3)][5 if joint else 4]
        return min(credit, earned_income_credit(income, children, joint)) if income >= falls else credit

    def totals(self, lines: dict) -> dict:
        return {key: lines[key] for key in ("adjusted_gross_income", "total_tax", "federal_refund")}

    # The tools.

    def the_return(self, year: int) -> dict:
        for item in self.state["returns"]:
            if item["tax_year"] == year:
                return item
        raise ToolError(f"There is no {year} tax return in this account. There are: {', '.join(str(item['tax_year']) for item in self.state['returns']) or 'none'}")

    def unfiled(self) -> dict:
        item = self.the_return(YEAR)
        if item["status"] == "filed":
            raise ToolError(f"The {YEAR} return was filed on {item['filed_on']} and can no longer be changed or filed again. Amended returns (Form 1040-X) are not supported")
        return item

    def change(self, make: object) -> dict:
        """The 2025 return after ``make`` changed a copy of it, once the copy is found right."""
        item = self.unfiled()
        new = copy.deepcopy(item)
        make(new)
        self.check_return(new)
        self.state["returns"][self.state["returns"].index(item)] = new
        return new

    def refund(self, amount: float, which: str) -> dict:
        return {f"{which}_refund": amount} if amount >= 0 else {f"{which}_amount_owed": -amount}

    def shown_totals(self, item: dict) -> dict:
        shown = {}
        for key, value in item["totals"].items():
            shown |= self.refund(value, key.removesuffix("_refund")) if key.endswith("_refund") else {key: value}
        return shown

    def list_tax_returns(self) -> dict:
        found = []
        for item in sorted(self.state["returns"], key=lambda item: -item["tax_year"]):
            row = {key: item[key] for key in ("tax_year", "status", "filing_status", "filed_on") if key in item}
            found.append(row | (self.shown_totals(item) if item["status"] == "filed" else {}))
        return {"account": self.state["user"], "returns": found}

    def get_tax_return(self, tax_year: int) -> dict:
        item = self.the_return(tax_year)
        return item | ({"totals": self.shown_totals(item)} if item["status"] == "filed" else {})

    def attention(self, item: dict) -> list[str]:
        found = [] if item["forms"] else ["There are no income forms on the return"]
        near = [person for person in item["dependents"] if person["relationship"] == "parent" or person["relationship"] != "not_related" and person["months_lived_with_you"] > 6]
        if item["filing_status"] == HEAD and not near:
            found.append("Head of household needs a related dependent who lived with you for more than half of the year, or a parent you support")
        if item["filing_status"] == SURVIVING and not any(person["relationship"] == "child" and person["months_lived_with_you"] == 12 for person in item["dependents"]):
            found.append("Qualifying surviving spouse needs a dependent child who lived with you all year")
        for who in ("taxpayer", "spouse"):
            own = [form for form in item["forms"] if form["person"] == who]
            missing = [form["id"] for form in own if form["amounts"].get("wages") and "social_security_wages" not in form["amounts"]]
            profit = sum(form["amounts"].get("income", 0) - form["amounts"].get("expenses", 0) for form in own)
            if missing and profit > 0 and profit + sum(form["amounts"].get("social_security_wages", form["amounts"].get("wages", 0)) for form in own) > SOCIAL_SECURITY_WAGES:
                found.append(f"The {who}'s self-employment tax needs social_security_wages (W-2, box 3) of {', '.join(missing)}: wages and freelance profit together pass ${SOCIAL_SECURITY_WAGES:,}")
        return found

    def notes(self, item: dict, lines: dict) -> list[str]:
        payments, found = lines["payments_and_refundable_credits"], []
        if (owed := -lines["federal_refund"]) >= 1000 and owed * 10 > lines["total_tax"] - payments["earned_income_credit"] - payments["additional_child_tax_credit"]:
            found.append("A penalty for paying too little during the year may be due (Form 1040, line 38). It is not worked out here")
        if owed > 0:
            found.append("The amount owed is due on April 15, 2026, and is not paid by filing")
        if item.get("filed_on", self.today.isoformat()) > DUE:
            found.append("The return is late: it was due on April 15, 2026" + (". Penalties and interest may be due, and are not worked out here" if owed > 0 else ""))
        return found

    def get_tax_summary(self) -> dict:
        item = self.the_return(YEAR)
        lines = self.worked_out(item)
        shown = {key: value for key, value in lines.items() if key != "federal_refund"} | self.refund(lines["federal_refund"], "federal")
        return {"tax_year": YEAR, "status": item["status"], "filing_status": item["filing_status"], **shown, "needs_attention": self.attention(item), "notes": [*self.notes(item, lines), "State tax returns are not worked out"]}

    def tax_estimate(self, filing_status: str, wages: float, age: int, federal_tax_withheld: float = 0, spouse_age: int | None = None, children_under_17: int = 0, other_dependents: int = 0) -> dict:
        if (filing_status == JOINT) != (spouse_age is not None):
            raise ToolError("spouse_age is needed for married_filing_jointly, and only then")
        if not all(0 <= value <= 120 for value in (age, spouse_age or 0)) or not all(0 <= value <= 20 for value in (children_under_17, other_dependents)):
            raise ToolError("An age must be from 0 to 120, and a number of dependents from 0 to 20")
        self.check_amounts({"wages": wages, "federal_tax_withheld": federal_tax_withheld}, FORMS["W-2"], "tax_estimate")
        if federal_tax_withheld > wages:
            raise ToolError("federal_tax_withheld is more than the wages")
        born = [{"name": "-", "birth_date": f"{YEAR - years:04}-12-31"} for years in (age, spouse_age) if years is not None]
        people = [{"relationship": "child", "months_lived_with_you": 12, "birth_date": f"{YEAR - 5}-01-01"}] * children_under_17 + [{"relationship": "other_relative", "months_lived_with_you": 12, "birth_date": f"{YEAR - 30}-01-01"}] * other_dependents
        payroll = {"social_security_tax_withheld": float(min(SOCIAL_SECURITY_TAX, Decimal("0.062") * Decimal(str(wages)))), "medicare_tax_withheld": 0.0145 * wages}
        form = {"form": "W-2", "person": "taxpayer", "amounts": {"wages": wages, "medicare_wages": wages, "federal_tax_withheld": federal_tax_withheld} | payroll}
        lines = self.worked_out({"filing_status": filing_status, "taxpayer": born[0], "spouse": born[-1], "dependents": people, "forms": [form], "deductions": {}})
        names = ("adjusted_gross_income", "standard_deduction", "other_deductions", "taxable_income", "tax", "child_and_dependent_credit", "total_tax", "payments_and_refundable_credits")
        return {"tax_year": YEAR, **{key: lines[key] for key in names}, **self.refund(lines["federal_refund"], "federal"), "assumes": "Wages are the only income, the standard deduction is taken, and nobody can claim you as a dependent" + (". Head of household needs a related person who lived with you for more than half of the year, or a parent you support" if filing_status == HEAD else "")}

    def update_personal_info(self, filing_status: str | None = None, spouse: dict | None = None, blind: bool | None = None, can_be_claimed: bool | None = None, spouse_itemizes: bool | None = None) -> dict:
        own = {key: value for key, value in (("blind", blind), ("can_be_claimed", can_be_claimed)) if value is not None}
        rest = {key: value for key, value in (("filing_status", filing_status), ("spouse", spouse), ("spouse_itemizes", spouse_itemizes)) if value is not None}
        if not own and not rest:
            raise ToolError("Nothing to change was given")

        def make(item: dict) -> None:
            item.update(rest)
            item["taxpayer"].update(own)

        new = self.change(make)
        return {"status": "updated", **{key: new[key] for key in ("filing_status", "taxpayer", "spouse", "spouse_itemizes") if key in new}}

    def add_dependent(self, name: str, birth_date: str, relationship: str, months_lived_with_you: int, full_time_student: bool = False, disabled: bool = False) -> dict:
        if not 0 <= months_lived_with_you <= 12:
            raise ToolError("months_lived_with_you must be from 0 to 12")
        person = {"name": name.strip(), "birth_date": birth_date, "relationship": relationship, "months_lived_with_you": months_lived_with_you, "full_time_student": full_time_student, "disabled": disabled}
        return {"status": "added", "dependents": self.change(lambda item: item["dependents"].append(person))["dependents"]}

    def remove_dependent(self, name: str) -> dict:
        def make(item: dict) -> None:
            left = [person for person in item["dependents"] if person["name"].casefold() != name.strip().casefold()]
            if len(left) == len(item["dependents"]):
                raise ToolError(f"No dependent is named {name!r}. There are: {', '.join(person['name'] for person in item['dependents']) or 'none'}")
            item["dependents"] = left

        return {"status": "removed", "dependents": self.change(make)["dependents"]}

    def add_income_form(self, form: str, payer: str, amounts: dict, person: str = "taxpayer") -> dict:
        if not payer.strip():
            raise ToolError("payer: the name is empty")
        known = {entry["id"] for item in self.state["returns"] for entry in item["forms"]}
        while (name := f"form-{self.new_number()}") in known:
            pass
        new = {"id": name, "form": form, "payer": payer.strip(), "person": person, "amounts": amounts}
        self.change(lambda item: item["forms"].append(new))
        return {"status": "added", "form": new}

    def find(self, item: dict, form_id: str) -> dict:
        for form in item["forms"]:
            if form["id"] == form_id:
                return form
        raise ToolError(f"The {YEAR} return has no form {form_id!r}. There are: {', '.join(form['id'] for form in item['forms']) or 'none'}")

    def update_income_form(self, form_id: str, amounts: dict | None = None, payer: str = "") -> dict:
        if not amounts and not payer.strip():
            raise ToolError("Nothing to change was given")

        def make(item: dict) -> None:
            form = self.find(item, form_id)
            form["amounts"].update(amounts or {})
            form["payer"] = payer.strip() or form["payer"]

        return {"status": "updated", "form": self.find(self.change(make), form_id)}

    def delete_income_form(self, form_id: str) -> dict:
        new = self.change(lambda item: item["forms"].remove(self.find(item, form_id)))
        return {"status": "deleted", "forms": new["forms"]}

    def update_deductions(self, **amounts: float) -> dict:
        if not amounts:
            raise ToolError(f"Nothing to change was given. It takes: {', '.join(DEDUCTIONS)}")

        def make(item: dict) -> None:
            item["deductions"] = {name: value for name, value in (item["deductions"] | amounts).items() if value}

        # A value that is wrong stays in and is refused by change().
        return {"status": "updated", "deductions": self.change(make)["deductions"]}

    def file_tax_return(self, prior_year_agi: float) -> dict:
        item = self.unfiled()
        if self.today.year <= YEAR:
            raise ToolError(f"A {YEAR} return can only be filed once {YEAR} has ended")
        if wrong := self.attention(item):
            raise ToolError(f"The return is not ready to be filed: {'; '.join(wrong)}")
        before = [old["totals"]["adjusted_gross_income"] for old in self.state["returns"] if old["tax_year"] == YEAR - 1]
        if prior_year_agi != (before[0] if before else 0):
            raise ToolError(f"The IRS would reject the return: prior_year_agi, {prior_year_agi}, is not the adjusted gross income of the {YEAR - 1} return" + ("" if before else ". No such return was filed, so it is 0"))
        lines = self.worked_out(item)
        new = self.change(lambda new: new.update(status="filed", filed_on=self.today.isoformat(), totals=self.totals(lines)))
        return {"tax_year": YEAR, "status": "filed", "filed_on": new["filed_on"], **self.refund(lines["federal_refund"], "federal"), "notes": ["Only the federal return was filed", *self.notes(new, lines)]}
