"""measure_recipe: every line's grams and the whole recipe's nutrients, so the agent converts no units."""

from __future__ import annotations

from pathlib import Path

from contract import MeasuredLine, MeasureRecipeInput, MeasureRecipeOutput
from plugin.table import line_grams, nutrient_totals, nutrients, six


def measure_recipe(given: MeasureRecipeInput, workspace: Path) -> MeasureRecipeOutput:
    """Exact grams and totals, each rounded half up to 6 decimals only as it is returned."""
    grams = line_grams(given.ingredients)
    return MeasureRecipeOutput(
        lines=[
            MeasuredLine(ingredient=line.ingredient, grams=six(weight))
            for line, weight in zip(given.ingredients, grams)
        ],
        total_grams=six(sum(grams)),
        totals=nutrients(nutrient_totals(given.ingredients, grams)),
    )
