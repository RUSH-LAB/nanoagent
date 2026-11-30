"""The data tools: the bundled table's ingredients, and one ingredient's nutrients and portions."""

from __future__ import annotations

from pathlib import Path

from contract import (
    IngredientInput,
    IngredientListOutput,
    IngredientName,
    IngredientOutput,
    ListIngredientsInput,
    Portion,
)
from plugin.table import PORTION_UNITS, ingredient, nutrients, table


def list_ingredients(given: ListIngredientsInput, workspace: Path) -> IngredientListOutput:
    digest, ingredients = table()
    return IngredientListOutput(
        data_sha256=digest,
        ingredients=[IngredientName(id=item.id, name=item.name) for item in ingredients.values()],
    )


def get_ingredient(given: IngredientInput, workspace: Path) -> IngredientOutput:
    item = ingredient(given.id)
    return IngredientOutput(
        id=item.id,
        name=item.name,
        per_100g=nutrients(item.per_100g),
        portions=[
            Portion(unit=unit, grams=float(item.portions[unit])) for unit in PORTION_UNITS if unit in item.portions
        ],
        piece=item.piece,
        note=item.note,
    )
