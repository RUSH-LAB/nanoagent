"""The types of the student's contract.py that the solver uses, copied unchanged but for slimconfig's Output base."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated


class Encounter(Enum):
    WILD = "wild"
    WEATHER_WILD = "weather-wild"
    EGG = "egg"
    RESEARCH = "research"
    RAID = "raid"
    WEATHER_RAID = "weather-raid"


@dataclass
class IVInput:
    pokemon: Annotated[str, "Species or Game Master form ID, for example Pikachu or RAICHU_ALOLA"]
    encounter: Annotated[Encounter, "Standard encounter for an unchanged Pokémon"]
    cp: Annotated[int, "Caught Pokémon CP"]
    trainer_level: Annotated[int | None, "Trainer level at capture or egg acquisition, or null"]
    hp: Annotated[int | None, "Maximum HP, or null"]
    stars: Annotated[int | None, "Appraisal stars, with 4 for the pink perfect stamp, or null"]
    attack_iv: Annotated[int | None, "Exact Attack IV from 0 to 15, or null"]
    defense_iv: Annotated[int | None, "Exact Defense IV from 0 to 15, or null"]
    hp_iv: Annotated[int | None, "Exact HP IV from 0 to 15, or null"]


@dataclass
class IVSpread:
    attack: int
    defense: int
    hp: int
    levels: list[int]
