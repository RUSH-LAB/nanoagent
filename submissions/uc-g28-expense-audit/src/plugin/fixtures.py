"""The bundled scenario reports under data/scenarios/."""

from pathlib import Path

from plugin.world import load_scenario, schema_problems

DATA = Path(__file__).resolve().parent / "data"


def scenario(scenario_id):
    """One scenario's report; raises (no fallback) when the file breaks the schema."""
    report = load_scenario(DATA, scenario_id)
    problems = schema_problems(report)
    if problems:
        raise ValueError(f"scenario {scenario_id} is malformed: {problems[0]}")
    return report
