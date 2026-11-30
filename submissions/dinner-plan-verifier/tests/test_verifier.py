from dataclasses import replace

import pytest
from slimconfig import plain_output

from contract import DinnerInput, DinnerOutput, Plan, PlanKind, ScheduledStep
from verifier import verify_input, verify_output, verify_task
from verifier.presets import constraints

PLANS = {
    ("roast-chicken", "one-oven"): [
        ("prep-chicken", 1010, None),
        ("roast-chicken", 1020, "oven-1"),
        ("roast-vegetables", 1060, "oven-1"),
        ("cook-rice", 1055, "burner-1"),
    ],
    ("roast-chicken", "two-ovens"): [
        ("prep-chicken", 1025, None),
        ("roast-chicken", 1035, "oven-1"),
        ("roast-vegetables", 1060, "oven-2"),
        ("cook-rice", 1055, "burner-1"),
    ],
    ("baked-pasta", "one-oven"): [
        ("assemble-pasta", 1015, None),
        ("bake-pasta", 1030, "oven-1"),
        ("prep-bread", 1060, None),
        ("bake-bread", 1070, "oven-1"),
        ("cook-beans", 1072, "burner-1"),
    ],
    ("baked-pasta", "two-ovens"): [
        ("assemble-pasta", 1030, None),
        ("bake-pasta", 1045, "oven-1"),
        ("prep-bread", 1060, None),
        ("bake-bread", 1070, "oven-2"),
        ("cook-beans", 1072, "burner-1"),
    ],
}
WORKED = DinnerInput("roast-chicken", "one-oven", 1080)


def plan(menu, kitchen, serving=1080):
    return DinnerOutput(
        Plan(
            PlanKind.SCHEDULE,
            [ScheduledStep(key, start + serving - 1080, equipment) for key, start, equipment in PLANS[menu, kitchen]],
        )
    )


def verify(args, output):
    return verify_task("plan-dinner", args, output, None, None)


def test_worked_and_tie():
    output = plan(WORKED.menu_id, WORKED.kitchen_id)
    verdict = verify(WORKED, output)
    assert verdict["valid"] and verdict["score"] == 1
    assert verdict["details"]["optimal_start"] == 1010
    assert [activity["start"] for activity in verdict["details"]["activities"] if activity["kind"] == "transition"] == [
        1055
    ]
    output.plan.steps[-1] = replace(output.plan.steps[-1], equipment_id="burner-2", start_minute=1050)
    assert verify(WORKED, output)["valid"]


def test_early_and_short_transition():
    output = plan(WORKED.menu_id, WORKED.kitchen_id)
    output.plan.steps[0] = replace(output.plan.steps[0], start_minute=1000)
    verdict = verify(WORKED, output)
    assert not verdict["valid"] and verdict["score"] == 0
    assert verdict["details"]["minutes_lost"] == 10
    output.plan.steps[2] = replace(output.plan.steps[2], start_minute=1059)
    assert "needs 5 minutes" in verify(WORKED, output)["message"]


def test_cook_cannot_overlap_equipment_step():
    args = replace(WORKED, menu_id="baked-pasta")
    output = plan(args.menu_id, args.kitchen_id)
    output.plan.steps[2] = replace(output.plan.steps[2], start_minute=1065)
    output.plan.steps[4] = replace(output.plan.steps[4], start_minute=1068)
    assert "overlaps another step on cook" in verify(args, output)["message"]


def test_infeasibility_is_proved():
    output = DinnerOutput(Plan(PlanKind.INFEASIBLE, None))
    assert verify(replace(WORKED, serving_minute=69), output)["valid"]
    assert not verify(replace(WORKED, serving_minute=70), output)["valid"]
    assert not verify(WORKED, output)["valid"]


@pytest.mark.parametrize(
    "args",
    [
        replace(WORKED, menu_id="other"),
        replace(WORKED, kitchen_id="other"),
        replace(WORKED, serving_minute=1440),
    ],
)
def test_invalid_arguments(args):
    assert not verify_input("inspect_dinner", args)["valid"]


def test_inspection_output_is_pinned():
    fixture = constraints(WORKED)
    assert verify_output("inspect_dinner", WORKED, fixture, None)["valid"]
    fixture.recipes[0].steps[0].duration += 1
    assert not verify_output("inspect_dinner", WORKED, fixture, None)["valid"]


@pytest.mark.parametrize(
    ("menu", "kitchen", "serving", "minutes_early"),
    [(menu, kitchen, serving, 0) for menu, kitchen in PLANS for serving in (1080, 1140)]
    + [("roast-chicken", "one-oven", 1080, 10)],
)
def test_agent_submission_through_nanoagent(menu, kitchen, serving, minutes_early, tmp_path):
    import asyncio
    import json
    from pathlib import Path

    pytest.importorskip("nanoagent")
    from nanoagent.core.agent import Agent, Reply, ToolCall
    from nanoagent.plugin.manifest import load_manifest
    from nanoagent.plugin.tasks import run_task

    args = plain_output(DinnerInput(menu, kitchen, serving))
    submission = plain_output(plan(menu, kitchen, serving))
    submission["plan"]["steps"][0]["start_minute"] -= minutes_early

    class Scripted:
        async def query(self, messages, tools, **kwargs):
            assert {tool["function"]["name"] for tool in tools} == {"inspect_dinner", "submit"}
            if messages[-1]["role"] == "tool":
                return Reply("Dinner planned.")
            return Reply(None, [ToolCall("submit-plan", "submit", json.dumps(submission))])

    manifest = load_manifest(Path(__file__).resolve().parents[1])
    events = []
    outcome = asyncio.run(
        run_task(
            manifest,
            manifest.task("plan-dinner"),
            args,
            tmp_path,
            make_agent=lambda system: Agent(Scripted(), [], system_prompt=system),
            make_decider=None,
            timeout=30,
            on_event=lambda kind, data: events.append((kind, data)),
            stage=lambda folder: None,
        )
    )
    assert [data["name"] for kind, data in events if kind == "task.tool"] == ["submit"]
    assert outcome.verdict.valid == (minutes_early == 0)
    assert outcome.verdict.details["minutes_lost"] == minutes_early
    assert outcome.verdict.details["optimal_start"] == PLANS[menu, kitchen][0][1] + serving - 1080
