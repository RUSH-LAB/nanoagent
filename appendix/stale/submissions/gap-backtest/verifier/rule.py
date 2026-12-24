"""The exact rules: decimals, gap set ids, frequency, similarity, nesting and gaps, in integers and Fractions only.

src/plugin/rule.py and verifier/rule.py hold this same file, so the tools and the verifier decide alike.
"""

import re
from fractions import Fraction

DECIMAL = re.compile(r"^[0-9]+(?:\.[0-9]{1,3})?$")
DECIMAL_RULE = 'a decimal string in (0, 1] with at most 3 decimal places, e.g. "0.80"'
NON_ALNUM = re.compile(r"[^a-z0-9]+")


def parse_decimal(text):
    """``text`` as a Fraction, or None when it is not DECIMAL_RULE."""
    if not DECIMAL.fullmatch(text):
        return None
    value = Fraction(text)
    return value if 0 < value <= 1 else None


def decimal_text(value):
    """A decimal Fraction of at most 3 places written with exactly 3, e.g. Fraction(7, 10) -> "0.700"."""
    thousandths = value * 1000
    if thousandths.denominator != 1:
        raise ValueError(f"{value} has more than 3 decimal places")
    return f"{thousandths.numerator // 1000}.{thousandths.numerator % 1000:03d}"


def gap_set_id(dataset, first_year, last_year, min_papers, threshold, max_jaccard):
    """A gap set's id, fixed by all its inputs: the dataset name, the years, min_papers and both decimals (Fractions),
    e.g. acl-full-2016-2020-m15-t0.700-j0.010."""
    return (
        f"{dataset}-{first_year}-{last_year}-m{min_papers}"
        f"-t{decimal_text(threshold)}-j{decimal_text(max_jaccard)}"
    )


def frequent(papers, min_papers):
    """Whether a concept with ``papers`` papers in a range is frequent there: at least ``min_papers``."""
    return papers >= min_papers


def similar(dot, norm_a, norm_b, threshold):
    """Whether two embeddings' cosine, dot / sqrt(norm_a * norm_b), is at least ``threshold`` (a Fraction)."""
    return dot >= 0 and dot * dot >= threshold * threshold * norm_a * norm_b


def phrase(name):
    """A concept name's normalized tokens, space-padded: lowercase, every character outside a-z and 0-9 a space,
    and a token longer than 3 characters ending in "s", but not "ss", "us" or "is", without that "s"."""
    tokens = NON_ALNUM.sub(" ", name.lower()).split()
    stems = [t[:-1] if len(t) > 3 and t.endswith("s") and not t.endswith(("ss", "us", "is")) else t for t in tokens]
    return " " + " ".join(stems) + " "


def nested(a, b):
    """Whether one concept's phrase occurs as whole tokens inside the other's, e.g. translation and machine translation."""
    return phrase(a) in phrase(b) or phrase(b) in phrase(a)


def is_gap(intersection, union, max_jaccard):
    """Whether a related pair's Jaccard, intersection / union, is at most ``max_jaccard`` (a Fraction)."""
    return union > 0 and Fraction(intersection, union) <= max_jaccard
