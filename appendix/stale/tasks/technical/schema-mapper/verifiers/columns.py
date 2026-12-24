"""The shared solver of schema-mapper: read a case's customer export and decide each column's field, as the skill
says a careful reader does.

A column's header decides when it names one field (``vocab.CLEAR``) or something that is not a field
(``vocab.NOISE_HEADERS``): the column is that field, or not imported. A vague header (``vocab.VAGUE``) leaves a
group of fields and an opaque one (``vocab.OPAQUE``) leaves every field; then the column's values decide, read
with :func:`value_fits`. Values that are flags, categories or notes fit no field, so such a column is not
imported whatever its header. A column that this reading leaves undecided, or two columns that land on the same
field, mean the case is not fair, and the solver says so instead of guessing.
"""

from __future__ import annotations

import csv
import re
import unicodedata
from pathlib import Path

import vocab
from contract import Field

F = Field
EVERY = frozenset(Field) - {F.UNMAPPED}
UNMAPPED = frozenset({F.UNMAPPED})
FLAGS = frozenset({F.UNMAPPED, None})  # what value_fits returns for yes/no flags: fit no field, whatever the header


def normalized(header: str) -> str:
    """A header without case, spaces and punctuation, so 'Last_Nm', 'last nm' and 'LAST-NM' read alike."""
    return re.sub(r"[\W_]+", "", header.casefold()) or header.strip()


CLEAR = {normalized(h): field for field, headers in vocab.CLEAR.items() for h in headers}
NOISE = {normalized(h) for headers in vocab.NOISE_HEADERS.values() for h in headers}
VAGUE = {normalized(h): group for group, headers in vocab.VAGUE for h in headers}
OPAQUE = re.compile(
    "^(" + "|".join(re.escape(p).replace(r"\{n\}", r"\d+").replace(r"\{n:02d\}", r"\d+") for p in vocab.OPAQUE) + ")$",
    re.IGNORECASE,
)


def header_fits(header: str) -> frozenset[Field]:
    key = normalized(header)
    if key in CLEAR:
        return frozenset({CLEAR[key]})
    if key in NOISE:
        return UNMAPPED
    if key in VAGUE:
        return VAGUE[key]
    snake = re.sub(r"[\W]+", "_", header.strip()).strip("_")
    if OPAQUE.match(header.strip()) or OPAQUE.match(snake):
        return EVERY
    raise ValueError(f"the header {header!r} is in no vocabulary of the skill's kinds of header")


# Values ---------------------------------------------------------------------------------------------------

# Common given names, so a column of single names can be told from a column of surnames.
GIVEN = {
    name.casefold()
    for name in (
        *vocab.GIVEN,
        *"""Aaron Abigail Adam Adrian Aiden Alba Alejandro Alex Alexander Alexandra Alice Alicia Alma Amanda Amelia
        Ana Andrea Andreas Andrew Andrés Angela Anna Anne Anouk Antoine Antonio Arthur Ava Barbara Ben Benjamin
        Bram Brian Bruno Carla Carlos Caroline Catherine Charles Charlotte Chloe Christian Christina Christopher
        Claire Clara Daan Daniel David Dennis Emil Emilia Emma Eric Erik Ethan Eva Fabian Femke Florian Francesca
        Gabriel Giulia Grace Hanna Harper Helena Henry Ian Irene Isabella Jack Jacob James Jan Jana Jasper Jessica
        Joan John Jordi Jorge José Josefine Joshua Juan Julia Julian Juliette Karl Katharina Laia Lars Lea Leon
        Liam Lina Lisa Logan Louis Louise Lucas Luis Luisa Luke Manon Marc Marco Maria Marie Mark Marta Martin
        Mason Matthew Max Maximilian Michael Miguel Moritz Nathan Nicolas Nina Noa Noor Oliver Oscar Paul Paula
        Pedro Peter Pierre Pieter Raquel Robert Ruth Ryan Sam Samuel Sanne Sara Sarah Sebastian Simon Sophia
        Sophie Stefan Susan Thomas Tim Tom Victoria Vincent William Zoe Zoé""".split(),
    )
}
PARTICLES = {"de", "del", "van", "von", "der", "den", "la", "le", "da", "di", "y"}
COMPANY = re.compile(r"\b(GmbH|AG|KG|LLC|Inc\.?|Ltd\.?|SARL|SA|SL|BV|Co\.?|Corp\.?|S\.A\.|S\.L\.)$|^(Atelier|Maison|Bäckerei|Café)\b")
STATES = (
    {s.casefold() for s in vocab.STATE_CODES + vocab.STATE_NAMES}
    | {
        s.casefold()
        for s in """AK AR CT DE GA HI ID IN ME MO MS MT ND NE NH NM OK OR RI SC SD VT WV WY DC Alaska Arkansas
    Connecticut Delaware Georgia Hawaii Idaho Indiana Maine Massachusetts Mississippi Missouri Montana Nebraska
    Oklahoma Pennsylvania Vermont Virginia Washington Wyoming""".split()
    }
    | {"new york", "new jersey", "new mexico", "new hampshire", "north carolina", "south carolina", "north dakota", "south dakota", "west virginia", "rhode island", "pennsylvania", "massachusetts"}
)
COUNTRIES = {c.casefold() for pool in vocab.COUNTRIES.values() for c in pool} | {c.casefold() for c in ("US", "United Kingdom", "UK", "GBR", "Ireland", "IRL", "Sweden", "SWE", "Danmark", "Denmark")}
CITIES = {c.casefold() for c in vocab.CITIES} | {
    c.casefold()
    for c in (
        "Baltimore",
        "Birmingham",
        "Des Moines",
        "Louisville",
        "Raleigh",
        "Phoenix",
        "Wichita",
        "Houston",
        "Dallas",
        "Austin",
        "Portland",
        "Nashville",
        "Milwaukee",
        "Columbus",
        "Detroit",
        "New Orleans",
        "Philadelphia",
        "Los Angeles",
        "San Francisco",
        "Vienna",
        "Wien",
        "Amsterdam",
        "Rotterdam",
        "Utrecht",
        "Paris",
        "Nice",
        "Valencia",
        "Málaga",
        "Graz",
        "Zürich",
        "Bern",
        "Dresden",
        "Düsseldorf",
        "Bremen",
    )
}
FLAG_WORDS = {"y", "n", "yes", "no", "true", "false", "0", "1", "j", "s", "ja", "nein", "oui", "non", "si", "sí", "x", ""}
DATE = re.compile(
    r"^(\d{1,2}[./-]\d{1,2}[./-](\d{4})( \d{2}:\d{2}(:\d{2})?)?|(\d{4})-\d{2}-\d{2}( \d{2}:\d{2}(:\d{2})?)?|[A-Z][a-z]{2} \d{1,2}, (\d{4})"
    r"|\d{1,2}-[A-Z][a-z]{2}-(\d{4}))$"
)
MONEY = re.compile(r"^(\$|€|EUR |USD )?\s?(\d{1,3}([,.]\d{3})+|\d+)([.,]\d{2})?\s?(€|USD|EUR)?$")
PHONE = re.compile(r"^(\+\d{1,3}[ .-]?)?(\(\d{2,4}\)\s?)?\d{1,4}([ .-]\d{2,4}){1,4}$")
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$", re.IGNORECASE)
STREET = re.compile(r"(^\d+[A-Za-z]? \D+)|(\D+ \d+[A-Za-z]?$)|^(Calle|Avenida|C/|Paseo|Gran Vía|rue|avenue)\b", re.IGNORECASE)


def _year(value: str) -> int | None:
    match = DATE.match(value)
    if not match:
        return None
    return int(next(group for group in match.groups()[1:] if group and len(group) == 4))


def _is_name_token(token: str) -> bool:
    return bool(re.fullmatch(r"[^\W\d_][^\W\d_'’-]*\.?|[A-Z]\.", token)) or token.casefold() in PARTICLES


def _plain(value: str) -> str:
    return unicodedata.normalize("NFC", value).strip()


def value_fits(values: list[str]) -> frozenset[Field]:
    """The fields a column's values allow, read from all its non-empty values. A kind that only looks like a
    field (a last-login date, a credit limit, a sales rep's name) also allows not importing the column, so
    only its header can tell it apart."""
    values = [_plain(v) for v in values if _plain(v)]
    if not values:
        return UNMAPPED
    folded = [v.casefold() for v in values]
    distinct = set(folded)
    if all(EMAIL.match(v) for v in values):
        return frozenset({F.EMAIL})
    if distinct <= FLAG_WORDS:
        return FLAGS
    if all(_year(v) for v in values):
        years = [_year(v) for v in values]
        if max(years) <= 2010:
            return frozenset({F.BIRTH_DATE})
        if min(years) >= 2010:
            return frozenset({F.SIGNUP_DATE, F.UNMAPPED})
        raise ValueError(f"dates from {min(years)} to {max(years)} are neither births nor signups")
    if all(re.fullmatch(r"\d{4,5}(-\d{4})?", v) for v in values) and any(len(v) >= 5 for v in values):
        return frozenset({F.POSTAL_CODE})
    if all(re.fullmatch(r"\d{6,12}", v) for v in values):
        return frozenset({F.CUSTOMER_ID, F.UNMAPPED})
    if all(re.fullmatch(r"\d{1,4}", v) for v in values):
        return frozenset({F.LIFETIME_VALUE, F.UNMAPPED})  # points or an order count look like an amount
    if all(re.fullmatch(r"[A-Z]{2}\d?-?\d{4}-?[A-Z]|[A-Z]\d[A-Z]\d{4}[A-Z]|[A-Z]{3,}\d{1,3}|[A-Z]{4,}", v) for v in values):
        return frozenset({F.CUSTOMER_ID, F.UNMAPPED})  # a reference or promo code looks like an id
    if all(re.fullmatch(r"(?=.*\d)(?=.*[A-Za-z])[A-Za-z0-9]{12,18}", v) for v in values):
        return frozenset({F.CUSTOMER_ID, F.UNMAPPED})  # a CRM's record id
    if all(MONEY.match(v) and re.search(r"[.,]\d{2}\s?(€|USD|EUR)?$|^[$€]|EUR|USD", v) for v in values):
        return frozenset({F.LIFETIME_VALUE, F.UNMAPPED})
    if all(PHONE.match(v) and len(re.sub(r"\D", "", v)) >= 9 for v in values):
        return frozenset({F.PHONE})
    if distinct <= COUNTRIES:
        return frozenset({F.COUNTRY})
    if distinct <= STATES:
        return frozenset({F.STATE})
    if distinct <= CITIES:
        return frozenset({F.CITY})
    if all(COMPANY.search(v) for v in values):
        return UNMAPPED
    if all(STREET.search(v) and re.search(r"\d", v) for v in values):
        return frozenset({F.STREET})
    tokens = [re.split(r"[ ,]+", v.replace(", ", " ")) for v in values]
    if all(all(_is_name_token(t) for t in ts) for ts in tokens):
        if all(len([t for t in ts if t.casefold() not in PARTICLES]) >= 2 for ts in tokens):
            return frozenset({F.FULL_NAME, F.UNMAPPED})  # a sales rep's name looks like a customer's
        if all(len(ts) == 1 for ts in tokens) and len(distinct) <= max(2, len(values) // 3):
            return UNMAPPED  # a handful of words repeated: a category
        singles = [ts[0].casefold() for ts in tokens if len(ts) == 1]
        if singles and sum(name in GIVEN for name in singles) * 2 > len(singles):
            return frozenset({F.FIRST_NAME})
        return frozenset({F.LAST_NAME})
    if len(distinct) <= max(3, len(values) // 4):
        return UNMAPPED  # a few labels repeated: a category, tier or channel
    return UNMAPPED  # free text: notes


def careful_reading(header: frozenset[Field], values: frozenset[Field]) -> frozenset[Field]:
    """Not imported when the header names something that is not a field or the values are yes/no flags; the
    field a header names when it names one; otherwise (a vague or opaque header) not imported when the values
    fit no field (categories, notes, company names), else the fields both header and values allow."""
    if header == UNMAPPED or values == FLAGS:
        return UNMAPPED
    if len(header) == 1:
        return header  # a header naming one field decides, however its values are written
    if values == UNMAPPED:
        return UNMAPPED
    return (header & values) - UNMAPPED


def read_export(path: Path) -> tuple[list[str], list[list[str]]]:
    """The export's header and rows, in the delimiter it was saved with (a comma, or a semicolon as a German or
    French spreadsheet saves CSV)."""
    text = path.read_text(encoding="utf-8-sig")
    dialect = csv.Sniffer().sniff(text.splitlines()[0], delimiters=",;\t")
    rows = [row for row in csv.reader(text.splitlines(), dialect) if any(cell.strip() for cell in row)]
    return rows[0], rows[1:]


def mapping(path: Path) -> list[str]:
    """One '<header>: <field>' line per column of the export, in the file's order."""
    headers, rows = read_export(path)
    lines, used = [], {}
    for index, header in enumerate(headers):
        reading = careful_reading(header_fits(header), value_fits([row[index] for row in rows if index < len(row)]))
        if len(reading) != 1:
            raise ValueError(f"{path.name}: column {header!r} reads as {sorted(f.value for f in reading)}")
        (field,) = reading
        if field is not F.UNMAPPED:
            if field in used:
                raise ValueError(f"{path.name}: {header!r} and {used[field]!r} both read as {field.value}")
            used[field] = header
        lines.append(f"{header}: {field.value}")
    return lines
