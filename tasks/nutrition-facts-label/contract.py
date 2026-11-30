"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    LIST_INGREDIENTS = "list_ingredients"
    GET_INGREDIENT = "get_ingredient"
    MEASURE_RECIPE = "measure_recipe"
    SAVE_LABEL = "save_label"
    PIN_LABEL = "pin_label"


class Task(Enum):
    MAKE_NUTRITION_LABEL = "make-nutrition-label"
    LOOK_UP_INGREDIENT = "look-up-ingredient"


class Unit(Enum):
    G = "g"
    KG = "kg"
    OZ = "oz"
    LB = "lb"
    CUP = "cup"
    TBSP = "tbsp"
    TSP = "tsp"
    PIECE = "piece"


class Nutrient(Enum):
    TOTAL_FAT_G = "total_fat_g"
    SATURATED_FAT_G = "saturated_fat_g"
    TRANS_FAT_G = "trans_fat_g"
    CHOLESTEROL_MG = "cholesterol_mg"
    SODIUM_MG = "sodium_mg"
    TOTAL_CARBOHYDRATE_G = "total_carbohydrate_g"
    DIETARY_FIBER_G = "dietary_fiber_g"
    TOTAL_SUGARS_G = "total_sugars_g"
    ADDED_SUGARS_G = "added_sugars_g"
    PROTEIN_G = "protein_g"


INGREDIENT_ID = "An ingredient id from list_ingredients, e.g. all_purpose_flour"
AMOUNT = "How much, in the unit, a number above 0, e.g. 1.5"
UNIT = (
    "g, kg (1000 g), oz (28.349523125 g), lb (453.59237 g), or cup, tbsp, tsp, piece: the ingredient's own"
    " portion weights (get_ingredient), refused when it has none for that unit"
)
NAME = "The recipe's name, e.g. Banana oat muffins"
SERVINGS = "How many servings the recipe makes, 1 to 100"
SERVING_SIZE = "Grams per serving: the recipe's total grams / servings, to the nearest whole gram (ties up)"
CALORIES = "Calories per serving as declared: under 5 is 0, up to 50 to the nearest 5, above 50 to the nearest 10"
ROWS = (
    "The 10 declared nutrients, one row each, in this order: total_fat_g, saturated_fat_g, trans_fat_g,"
    " cholesterol_mg, sodium_mg, total_carbohydrate_g, dietary_fiber_g, total_sugars_g, added_sugars_g, protein_g"
)
EXACT = "An exact amount: a decimal such as 2.25, or a fraction p/q when the decimal does not end"


@dataclass
class Nutrients(Output):
    calories_kcal: Annotated[float, "Calories, kcal"]
    total_fat_g: Annotated[float, "Total fat, g"]
    saturated_fat_g: Annotated[float, "Saturated fat, g"]
    trans_fat_g: Annotated[float, "Trans fat, g"]
    cholesterol_mg: Annotated[float, "Cholesterol, mg"]
    sodium_mg: Annotated[float, "Sodium, mg"]
    total_carbohydrate_g: Annotated[float, "Total carbohydrate, g"]
    dietary_fiber_g: Annotated[float, "Dietary fiber, g"]
    total_sugars_g: Annotated[float, "Total sugars, g"]
    added_sugars_g: Annotated[float, "Added sugars, g (included in total sugars)"]
    protein_g: Annotated[float, "Protein, g"]


@dataclass
class Portion(Output):
    unit: Annotated[Unit, "cup, tbsp, tsp or piece"]
    grams: Annotated[float, "Grams in 1 of the unit"]


@dataclass
class IngredientName(Output):
    id: Annotated[str, "The ingredient's id"]
    name: Annotated[str, "What it is"]


@dataclass
class ListIngredientsInput(Output):
    pass


@dataclass
class IngredientListOutput(Output):
    data_sha256: Annotated[str, "The sha256 of the bundled ingredient table"]
    ingredients: Annotated[list[IngredientName], "Every ingredient in the table, in the table's order"]


@dataclass
class IngredientInput(Output):
    id: Annotated[str, INGREDIENT_ID]


@dataclass
class IngredientOutput(Output):
    id: Annotated[str, "The ingredient's id"]
    name: Annotated[str, "What it is"]
    per_100g: Annotated[Nutrients, "Its nutrients in 100 g, as the bundled table lists them"]
    portions: Annotated[list[Portion], "The household units it can be measured in, cup, tbsp, tsp, piece order"]
    piece: Annotated[str, "What 1 piece is, e.g. 1 large egg; empty when it has no piece"]
    note: Annotated[str, "How the portions are measured, e.g. cup packed; may be empty"]


@dataclass
class RecipeLine(Output):
    ingredient: Annotated[str, INGREDIENT_ID]
    amount: Annotated[float, AMOUNT]
    unit: Annotated[Unit, UNIT]


@dataclass
class MeasureRecipeInput(Output):
    ingredients: Annotated[list[RecipeLine], "The recipe's ingredient lines, 1 to 10; an ingredient may repeat"]


@dataclass
class MeasuredLine(Output):
    ingredient: Annotated[str, "The line's ingredient id"]
    grams: Annotated[float, "The line's weight in grams"]


@dataclass
class MeasureRecipeOutput(Output):
    lines: Annotated[list[MeasuredLine], "Each line's grams, in the order given"]
    total_grams: Annotated[float, "The whole recipe's grams"]
    totals: Annotated[Nutrients, "The whole recipe's nutrients (all servings together), unrounded"]


@dataclass
class RecipeInput(Output):
    name: Annotated[str, NAME]
    servings: Annotated[int, SERVINGS]
    ingredients: Annotated[list[RecipeLine], "The recipe's ingredient lines, 1 to 10; an ingredient may repeat"]


@dataclass
class NutrientRow(Output):
    nutrient: Annotated[Nutrient, "Which nutrient; its unit is the name's suffix, g or mg"]
    amount: Annotated[float, "The declared amount per serving, rounded by the FDA rule; 5 or 1 when less_than"]
    less_than: Annotated[bool, "True only for a 'less than 5 mg' (cholesterol) or 'less than 1 g' declaration"]
    dv: Annotated[
        int | None,
        "% Daily Value, a whole percent, from the declared amount (0 when less_than);"
        " null for trans_fat_g, total_sugars_g and protein_g",
    ]


@dataclass
class SaveLabelInput(Output):
    name: Annotated[str, NAME]
    servings: Annotated[int, SERVINGS]
    serving_size_g: Annotated[int, SERVING_SIZE]
    calories: Annotated[int, CALORIES]
    rows: Annotated[list[NutrientRow], ROWS]


@dataclass
class LabelOutput(Output):
    name: Annotated[str, NAME]
    servings: Annotated[int, SERVINGS]
    serving_size_g: Annotated[int, SERVING_SIZE]
    calories: Annotated[int, CALORIES]
    rows: Annotated[list[NutrientRow], ROWS]
    path: Annotated[str, "The saved label file, labels/<slug of the name>.json, relative to the workspace"]


@dataclass
class PinnedLine(Output):
    ingredient: Annotated[str, "The line's ingredient id"]
    amount: Annotated[float, "The line's amount, as given"]
    unit: Annotated[Unit, "The line's unit, as given"]
    grams: Annotated[str, "The line's exact grams, a decimal"]


@dataclass
class ExactAmounts(Output):
    grams: Annotated[str, EXACT]
    calories_kcal: Annotated[str, EXACT]
    total_fat_g: Annotated[str, EXACT]
    saturated_fat_g: Annotated[str, EXACT]
    trans_fat_g: Annotated[str, EXACT]
    cholesterol_mg: Annotated[str, EXACT]
    sodium_mg: Annotated[str, EXACT]
    total_carbohydrate_g: Annotated[str, EXACT]
    dietary_fiber_g: Annotated[str, EXACT]
    total_sugars_g: Annotated[str, EXACT]
    added_sugars_g: Annotated[str, EXACT]
    protein_g: Annotated[str, EXACT]


@dataclass
class PinnedLabelOutput(Output):
    name: Annotated[str, "The recipe's name, as given"]
    servings: Annotated[int, "The recipe's servings, as given"]
    data_sha256: Annotated[str, "The sha256 of the bundled ingredient table the label was computed from"]
    lines: Annotated[list[PinnedLine], "Each ingredient line with its exact grams"]
    per_serving: Annotated[ExactAmounts, "The exact, unrounded amounts per serving"]
    serving_size_g: Annotated[int, SERVING_SIZE]
    calories: Annotated[int, CALORIES]
    rows: Annotated[list[NutrientRow], ROWS]


TOOLS = {
    Tool.LIST_INGREDIENTS: (ListIngredientsInput, IngredientListOutput),
    Tool.GET_INGREDIENT: (IngredientInput, IngredientOutput),
    Tool.MEASURE_RECIPE: (MeasureRecipeInput, MeasureRecipeOutput),
    Tool.SAVE_LABEL: (SaveLabelInput, LabelOutput),
    Tool.PIN_LABEL: (RecipeInput, PinnedLabelOutput),
}
TASKS = {
    Task.MAKE_NUTRITION_LABEL: (RecipeInput, LabelOutput),
    Task.LOOK_UP_INGREDIENT: (IngredientInput, IngredientOutput),
}
