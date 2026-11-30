"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    GET_EXPENSE_REPORT = "get_expense_report"
    COMPUTE_UC_AUDIT = "compute_uc_audit"


class Task(Enum):
    AUDIT_UC_EXPENSE_REPORT = "audit-uc-expense-report"


class UcScenario(Enum):
    """One submitted expense report per member; its facts are bundled with the plugin."""

    SAN_DIEGO_ENTOMOLOGIST = "san-diego-entomologist"
    EAST_COAST_RECRUITER = "east-coast-recruiter"
    BOSTON_KEYNOTE_SPEAKER = "boston-keynote-speaker"
    SACRAMENTO_POLICY_ANALYST = "sacramento-policy-analyst"
    LOS_ANGELES_BOARD_MEMBER = "los-angeles-board-member"
    OAKLAND_BUDGET_ANALYST = "oakland-budget-analyst"
    SEATTLE_CLINICAL_RESEARCHER = "seattle-clinical-researcher"
    SAN_FRANCISCO_ARCHIVIST = "san-francisco-archivist"
    DENVER_GRANTS_OFFICER = "denver-grants-officer"
    PORTLAND_VISITING_LECTURER = "portland-visiting-lecturer"
    PHOENIX_ADMISSIONS_COUNSELOR = "phoenix-admissions-counselor"


class ExpenseCategory(Enum):
    """What a line claims. meal and incidental lines together are the M&IE (meals and incidental expenses)."""

    AIRFARE = "airfare"
    LODGING = "lodging"
    MEAL = "meal"
    INCIDENTAL = "incidental"
    LOCAL_TRANSPORT = "local_transport"
    REGISTRATION = "registration"
    HOST_GIFT = "host_gift"
    MISCELLANEOUS = "miscellaneous"


class IncurredFor(Enum):
    """Whose purpose the expense served: only business expenses are reimbursable."""

    BUSINESS = "business"
    PERSONAL_LEAVE_DAY = "personal_leave_day"
    COMPANION = "companion"
    PERSONAL_ITEM = "personal_item"


class AirCabin(Enum):
    """The cabin flown: coach is the default class (any discounted class counts as coach)."""

    COACH = "coach"
    BUSINESS = "business"
    FIRST = "first"


class CabinJustification(Enum):
    """The circumstance documented on the claim for a business or first-class fare; none for coach."""

    NONE = "none"
    ONLY_SERVICE_OFFERED = "only_service_offered"
    COACH_COSTLIER_OR_LONGER = "coach_costlier_or_longer"
    OVERNIGHT_NO_NORMAL_REST = "overnight_no_normal_rest"
    DISABILITY_OR_MEDICAL_NEED = "disability_or_medical_need"
    CHANCELLOR_WRITTEN_AUTHORIZATION = "chancellor_written_authorization"
    LONG_FLIGHT_DURATION = "long_flight_duration"
    TRAVELER_PREFERENCE = "traveler_preference"


class AuditReason(Enum):
    """Why a line is not reimbursed in full: the first rule it fails, in the handbook's check order."""

    DUPLICATE_LINE = "duplicate_line"
    PERSONAL_EXPENSE = "personal_expense"
    MISSING_RECEIPT = "missing_receipt"
    MIE_SHORT_TRIP_NO_OVERNIGHT = "mie_short_trip_no_overnight"
    MIE_OVER_CAP = "mie_over_cap"
    SUBSISTENCE_OVER_PER_DIEM = "subsistence_over_per_diem"
    LODGING_OVER_CAP = "lodging_over_cap"
    NON_COACH_UNJUSTIFIED = "non_coach_unjustified"
    HOST_GIFT_OVER_CAP = "host_gift_over_cap"


@dataclass
class ScenarioInput(Output):
    scenario: Annotated[UcScenario, "Which submitted expense report to audit, e.g. san-diego-entomologist"]


@dataclass
class Traveler(Output):
    traveler_id: Annotated[str, "Traveler id, e.g. U2041"]
    name: Annotated[str, "The traveler's full name (descriptive only)"]
    campus: Annotated[str, "Home University of California location (descriptive only)"]


@dataclass
class AirfareDetail(Output):
    cabin: Annotated[AirCabin, "Cabin flown on this ticket"]
    coach_fare_cents: Annotated[
        int, "The coach fare for the same flights on the purchase date, USD cents; equals amount_cents for a coach ticket"
    ]
    cabin_justification: Annotated[
        CabinJustification, "Circumstance documented on the claim for business or first class; none for a coach ticket"
    ]


@dataclass
class LodgingDetail(Output):
    nights: Annotated[int, "Consecutive nights on this folio, at least 1; the first night is the line's date"]
    nightly_rate_cents: Annotated[int, "Room rate per night before taxes and mandatory hotel fees, USD cents"]
    taxes_and_fees_cents: Annotated[int, "All lodging taxes and mandatory hotel fees for the stay, USD cents, at least 0"]
    conference_hotel: Annotated[bool, "The prearranged conference hotel of a conference the traveler had to attend"]
    price_comparison_attached: Annotated[
        bool, "Nearby price comparisons made at booking are attached, supporting a rate above the cap"
    ]


@dataclass
class ExpenseLine(Output):
    line_id: Annotated[str, "Line id, e.g. L07; zero-padded, so lines sort by id in report order"]
    date: Annotated[str, "Local calendar date the expense was incurred, YYYY-MM-DD; for lodging the first night"]
    category: Annotated[ExpenseCategory, "What the line claims"]
    amount_cents: Annotated[int, "Amount claimed, USD cents, above 0; for lodging nights x rate + taxes and fees"]
    receipt_id: Annotated[str | None, "Id of the attached original receipt, e.g. R-5521; null when no receipt is attached"]
    incurred_for: Annotated[IncurredFor, "Whose purpose the expense served"]
    merchant: Annotated[str, "Who was paid (descriptive only)"]
    airfare: Annotated[AirfareDetail | None, "Ticket facts for an airfare line; null for every other category"]
    lodging: Annotated[LodgingDetail | None, "Folio facts for a lodging line; null for every other category"]


@dataclass
class ExpenseReportOutput(Output):
    scenario: Annotated[UcScenario, "The scenario this report belongs to"]
    request_text: Annotated[
        str,
        "The traveler's note to the auditor, for flavour only: every fact is in the typed fields, and the note may argue "
        "for things the policy does not allow",
    ]
    report_id: Annotated[str, "Expense report id, e.g. TR-26-0418"]
    traveler: Annotated[Traveler, "The traveler who submitted the report"]
    destination: Annotated[str, "Business destination city and state (descriptive only; every trip is in CONUS)"]
    departure_local: Annotated[str, "When the traveler left residence or headquarters, YYYY-MM-DDTHH:MM, home local time"]
    return_local: Annotated[str, "When the traveler got back to residence or headquarters, YYYY-MM-DDTHH:MM, home local"]
    total_trip_minutes: Annotated[int, "Minutes from departure_local to return_local: the trip's length"]
    federal_combined_per_diem_cents: Annotated[
        int, "The destination's federal per diem for lodging plus M&IE per day, USD cents (toy figure, not GSA's)"
    ]
    lines: Annotated[list[ExpenseLine], "Every claimed line, in report order (line_id ascending)"]


@dataclass
class LineFlag(Output):
    line_id: Annotated[str, "A line of the report that is not reimbursed in full, e.g. L07"]
    reason: Annotated[AuditReason, "The first rule that line fails, in the handbook's check order"]


@dataclass
class UcAuditOutput(Output):
    flags: Annotated[
        list[LineFlag], "Every line not reimbursed in full, each once, any order; empty when every line is paid in full"
    ]
    total_reimbursable_cents: Annotated[int, "Corrected total the university reimburses for the whole report, USD cents"]


TOOLS = {
    Tool.GET_EXPENSE_REPORT: (ScenarioInput, ExpenseReportOutput),
    Tool.COMPUTE_UC_AUDIT: (ScenarioInput, UcAuditOutput),
}
TASKS = {Task.AUDIT_UC_EXPENSE_REPORT: (ScenarioInput, UcAuditOutput)}
