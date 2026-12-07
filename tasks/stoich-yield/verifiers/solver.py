"""The student's balancing (from pin_yield's module): the exact smallest positive integer coefficients.

The coefficients are the reaction matrix's rational nullspace (Fraction Gaussian elimination), which
must be one-dimensional and strictly positive; every other quantity is an exact Fraction.
"""

from __future__ import annotations

import math
from fractions import Fraction

from formula import Formula

def nullspace(matrix: list[list[Fraction]], width: int) -> list[list[Fraction]]:
    """A basis of the vectors v with matrix . v = 0, one per free column of its reduced row echelon form."""
    rows = [list(row) for row in matrix]
    pivots: list[int] = []
    for column in range(width):
        rank = len(pivots)
        pivot = next((index for index in range(rank, len(rows)) if rows[index][column] != 0), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        lead = rows[rank][column]
        rows[rank] = [entry / lead for entry in rows[rank]]
        for index, row in enumerate(rows):
            if index != rank and row[column] != 0:
                factor = row[column]
                rows[index] = [entry - factor * top for entry, top in zip(row, rows[rank], strict=True)]
        pivots.append(column)
    basis = []
    for free in (column for column in range(width) if column not in pivots):
        vector = [Fraction(0)] * width
        vector[free] = Fraction(1)
        for rank, column in enumerate(pivots):
            vector[column] = -rows[rank][free]
        basis.append(vector)
    return basis


def integers(vector: list[Fraction]) -> list[int]:
    """``vector`` scaled to the smallest integers with its signs."""
    scale = math.lcm(*(entry.denominator for entry in vector))
    whole = [int(entry * scale) for entry in vector]
    divisor = math.gcd(*whole)
    return [entry // divisor for entry in whole]


def balance(reactants: list[Formula], products: list[Formula]) -> list[int]:
    """The unique smallest positive integer coefficients conserving every element and the charge, reactants
    first; ValueError when there is no such balancing or more than one independent balancing."""
    species = reactants + products
    signs = [1] * len(reactants) + [-1] * len(products)
    elements = sorted({element for formula in species for element in formula.counts})
    matrix = [
        [Fraction(sign * formula.counts.get(element, 0)) for formula, sign in zip(species, signs, strict=True)]
        for element in elements
    ]
    matrix.append([Fraction(sign * formula.charge) for formula, sign in zip(species, signs, strict=True)])
    basis = nullspace(matrix, len(species))
    if not basis:
        raise ValueError(
            "cannot be balanced with positive coefficients: only all-zero coefficients conserve every element and"
            " the charge"
        )
    if len(basis) > 1:
        raise ValueError(
            f"ambiguous: {len(basis)} independent balancings conserve every element and the charge, so the smallest"
            " positive integer coefficients are not unique"
        )
    vector = integers(basis[0])
    if all(entry < 0 for entry in vector):
        vector = [-entry for entry in vector]
    if not all(entry > 0 for entry in vector):
        if next(entry for entry in vector if entry) < 0:
            vector = [-entry for entry in vector]
        shown = ", ".join(f"{formula.text} {entry}" for formula, entry in zip(species, vector, strict=True))
        raise ValueError(f"cannot be balanced with positive coefficients: the only balancing is {shown}")
    return vector
