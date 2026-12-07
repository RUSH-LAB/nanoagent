"""The student's contract types that label.py uses, as plain dataclasses."""

from dataclasses import dataclass
from enum import Enum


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


@dataclass
class NutrientRow:
    nutrient: Nutrient
    amount: float
    less_than: bool
    dv: int | None
