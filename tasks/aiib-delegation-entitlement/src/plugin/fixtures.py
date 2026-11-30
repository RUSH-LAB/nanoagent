"""The bundled fixtures under data/, loaded once per plugin process."""

from functools import cache
from pathlib import Path

from plugin.rules import load_org
from plugin.world import load_scenario, load_world

DATA = Path(__file__).resolve().parent / "data"


@cache
def world():
    """The toy world (shared-core tables) with the bank's org chart (people, units)."""
    return {**load_world(DATA), **load_org(DATA)}


def scenario(scenario_id):
    return load_scenario(DATA, scenario_id)
