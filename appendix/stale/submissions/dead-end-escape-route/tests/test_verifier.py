from __future__ import annotations

import copy
from pathlib import Path

import pytest
from routes import detour_through_loop, reached, shortest_route, site_map
from slimconfig import build_output, plain_output

import verifier
from contract import TASKS, TOOLS, ActionInput, PageInput, SeedInput, SiteMapOutput, Task, Tool
from plugin import open_page, start_episode, take_action

TASK = "escape-dead-end"
SEEDS = range(60)


# The verifier gets contract instances, as NanoAgent's sandbox builds them from JSON.
def verify_task(arguments: dict, output: dict, reference: SiteMapOutput | None, workspace: Path) -> dict:
    given, made = TASKS[Task(TASK)]
    pinned = None if reference is None else build_output(plain_output(reference), SiteMapOutput)
    return verifier.verify_task(TASK, build_output(arguments, given), build_output(output, made), pinned, str(workspace))


def verify_input(tool: str, value: dict) -> dict:
    return verifier.verify_input(tool, build_output(value, TOOLS[Tool(tool)][0]))


def verify_output(tool: str, given: dict, made: dict) -> dict:
    given_class, made_class = TOOLS[Tool(tool)]
    return verifier.verify_output(tool, build_output(given, given_class), build_output(made, made_class), "")


# Correct


@pytest.mark.parametrize("seed", SEEDS)
def test_approves_the_shortest_route_with_a_full_score(seed: int, tmp_path: Path) -> None:
    found = site_map(seed)
    verdict = verify_task({"seed": seed, "max_steps": 10}, reached(shortest_route(found)), found, tmp_path)
    assert verdict["valid"] is True and verdict["score"] == 1.0


@pytest.mark.parametrize("seed", SEEDS)
def test_approves_a_roundabout_route_with_a_lower_score(seed: int, tmp_path: Path) -> None:
    found = site_map(seed)
    steps = detour_through_loop(found)
    verdict = verify_task({"seed": seed, "max_steps": 40}, reached(steps), found, tmp_path)
    assert verdict["valid"] is True
    assert verdict["score"] == pytest.approx(found.shortest_steps / len(steps)) and verdict["score"] < 1


# Incorrect


def wrong(found: SiteMapOutput, kind: str) -> dict:
    """A route with one kind of mistake in it."""
    steps = copy.deepcopy(shortest_route(found))
    pages = {page.page_id: page for page in found.pages}
    if kind == "broken":
        page = next(page for page in found.pages if any(act.outcome.value == "broken" for act in page.actions)
                    and (page.page_id, next(a.action_id for a in page.actions if a.outcome.value == "broken"))
                    not in {(t.page_id, t.action_id) for t in found.tried})
        act = next(act for act in page.actions if act.outcome.value == "broken")
        lead = shortest_route(found, target=page.page_id)
        rest = shortest_route(found, start=page.page_id)
        steps = lead + [{"page_id": page.page_id, "action_id": act.action_id, "next_page_id": page.page_id}] + rest
    elif kind == "tried":
        item = found.tried[0]
        act = next(act for act in pages[item.page_id].actions if act.action_id == item.action_id)
        lead = shortest_route(found, target=item.page_id)
        steps = lead + [{"page_id": item.page_id, "action_id": item.action_id, "next_page_id": act.next_page_id}]
    elif kind == "teleport":
        steps[1]["page_id"] = steps[2]["page_id"]
    elif kind == "lie":
        steps[0]["next_page_id"] = found.target_page_id
    elif kind == "unknown-action":
        steps[0]["action_id"] = "a9"
    elif kind == "not-start":
        steps = steps[1:]
    elif kind == "short":
        steps = steps[:-1]
    elif kind == "loop":
        home = steps[0]
        back = next(act for act in pages[home["next_page_id"]].actions if act.next_page_id == home["page_id"])
        steps = [home, {"page_id": home["next_page_id"], "action_id": back.action_id, "next_page_id": home["page_id"]}]
        steps += copy.deepcopy(shortest_route(found))
    return reached(steps)


@pytest.mark.parametrize(
    ("kind", "message"),
    [
        ("broken", "broken link"),
        ("tried", "already-tried"),
        ("teleport", "but the route is on"),
        ("lie", "the site goes to"),
        ("unknown-action", "has no action"),
        ("not-start", "but the route is on"),
        ("short", "not the target"),
        ("loop", "again: a loop"),
    ],
)
@pytest.mark.parametrize("seed", [0, 7, 19, 33])
def test_refuses_a_wrong_route(seed: int, kind: str, message: str, tmp_path: Path) -> None:
    found = site_map(seed)
    verdict = verify_task({"seed": seed, "max_steps": 40}, wrong(found, kind), found, tmp_path)
    assert verdict["valid"] is False and verdict["score"] == 0.0 and message in verdict["message"]


def test_refuses_a_wrong_final_page(tmp_path: Path) -> None:
    found = site_map(7)
    output = reached(shortest_route(found)) | {"final_page_id": "p00"}
    verdict = verify_task({"seed": 7, "max_steps": 10}, output, found, tmp_path)
    assert verdict["valid"] is False and "final_page_id" in verdict["message"]


def test_refuses_a_route_for_another_seed(tmp_path: Path) -> None:
    other = next(seed for seed in range(1, 50) if shortest_route(site_map(seed)) != shortest_route(site_map(0)))
    verdict = verify_task({"seed": 0, "max_steps": 10}, reached(shortest_route(site_map(other))), site_map(0), tmp_path)
    assert verdict["valid"] is False


# Missing


def test_refuses_a_missing_route_or_reference(tmp_path: Path) -> None:
    found = site_map(7)
    verdict = verify_task({"seed": 7, "max_steps": 10}, reached([]), found, tmp_path)
    assert verdict["valid"] is False and "at least one step" in verdict["message"]
    verdict = verify_task({"seed": 7, "max_steps": 10}, reached(shortest_route(found)), None, tmp_path)
    assert verdict["valid"] is False and "no reference" in verdict["message"]


# Malformed: the contract refuses a value of the wrong shape before the verifier sees it.


@pytest.mark.parametrize(
    "output",
    [
        {"status": "reached", "steps": []},
        {"status": "arrived", "steps": [], "final_page_id": "p00"},
        {"status": "reached", "steps": [{"page_id": "p00"}], "final_page_id": "p00"},
        {"status": "reached", "steps": "p00 a0", "final_page_id": "p00"},
    ],
)
def test_the_contract_refuses_a_malformed_route(output: dict) -> None:
    with pytest.raises(Exception):  # noqa: B017 - slimconfig's error type is its own
        build_output(output, TASKS[Task(TASK)][1])


def test_refuses_malformed_tool_input() -> None:
    assert verify_input("open_page", {"seed": 7, "page_id": "p03"})["valid"] is True
    assert verify_input("open_page", {"seed": 7, "page_id": "home"})["valid"] is False
    assert verify_input("take_action", {"seed": 7, "actions": [{"page_id": "p03", "action_id": "a1"}]})["valid"] is True
    assert verify_input("take_action", {"seed": 7, "actions": [{"page_id": "p03", "action_id": "click"}]})["valid"] is False
    assert verify_input("take_action", {"seed": 7, "actions": []})["valid"] is False
    twice = [{"page_id": "p03", "action_id": "a1"}] * 2
    assert verify_input("take_action", {"seed": 7, "actions": twice})["valid"] is False
    many = [{"page_id": f"p{n:02d}", "action_id": "a0"} for n in range(21)]
    assert verify_input("take_action", {"seed": 7, "actions": many})["valid"] is False
    assert verify_input("start_episode", {"seed": -5})["valid"] is False
    assert verify_input("start_episode", {"seed": 1_000_001})["valid"] is False
    assert verify_input("map_site", {"seed": 7, "max_steps": 0})["valid"] is False
    assert verify_input("map_site", {"seed": 7, "max_steps": 41})["valid"] is False


# Boundary


@pytest.mark.parametrize("seed", SEEDS)
def test_a_step_limit_of_exactly_the_shortest_route_is_enough(seed: int, tmp_path: Path) -> None:
    found = site_map(seed)
    limit = found.shortest_steps
    assert verify_task({"seed": seed, "max_steps": limit}, reached(shortest_route(found)), found, tmp_path)["valid"]
    refused = verify_task({"seed": seed, "max_steps": limit}, reached(detour_through_loop(found)), found, tmp_path)
    assert refused["valid"] is False and "more than max_steps" in refused["message"]
    out = {"status": "out_of_reach", "steps": [], "final_page_id": "p00"}
    claimed = verify_task({"seed": seed, "max_steps": limit}, out, found, tmp_path)
    assert claimed["valid"] is False and "fits in max_steps" in claimed["message"]


@pytest.mark.parametrize("seed", SEEDS)
def test_one_step_short_of_the_shortest_route_is_out_of_reach(seed: int, tmp_path: Path) -> None:
    found = site_map(seed)
    limit = found.shortest_steps - 1
    out = {"status": "out_of_reach", "steps": [], "final_page_id": "p00"}
    assert verify_task({"seed": seed, "max_steps": limit}, out, found, tmp_path)["valid"] is True
    assert verify_task({"seed": seed, "max_steps": limit}, reached(shortest_route(found)), found, tmp_path)["valid"] is False
    with_steps = out | {"steps": shortest_route(found)[:1]}
    assert verify_task({"seed": seed, "max_steps": limit}, with_steps, found, tmp_path)["valid"] is False


# Each tool's own checks


def test_tool_outputs_pass_their_checks_and_tampered_ones_do_not() -> None:
    episode = plain_output(start_episode(SeedInput(seed=7), None))
    assert verify_output("start_episode", {"seed": 7}, episode)["valid"] is True
    assert verify_output("start_episode", {"seed": 8}, episode)["valid"] is False
    doubled = episode | {"tried": episode["tried"] + episode["tried"][:1]}
    assert verify_output("start_episode", {"seed": 7}, doubled)["valid"] is False

    page = plain_output(open_page(PageInput(seed=7, page_id="p02"), None))
    assert verify_output("open_page", {"seed": 7, "page_id": "p02"}, page)["valid"] is True
    assert verify_output("open_page", {"seed": 7, "page_id": "p03"}, page)["valid"] is False
    shuffled = page | {"actions": page["actions"][::-1]}
    assert verify_output("open_page", {"seed": 7, "page_id": "p02"}, shuffled)["valid"] is False

    given = {"seed": 7, "actions": [{"page_id": "p02", "action_id": "a0"}, {"page_id": "p02", "action_id": "a1"}]}
    taken = plain_output(take_action(build_output(given, ActionInput), None))
    assert verify_output("take_action", given, taken)["valid"] is True
    first = taken["results"][0]
    flipped = {"results": [first | {"outcome": "moved" if first["outcome"] == "broken" else "broken"}]
               + taken["results"][1:]}
    assert verify_output("take_action", given, flipped)["valid"] is False
    assert verify_output("take_action", given, {"results": taken["results"][::-1]})["valid"] is False

    found = plain_output(site_map(7))
    assert verify_output("map_site", {"seed": 7, "max_steps": 10}, found)["valid"] is True
    lied = found | {"shortest_steps": found["shortest_steps"] - 1}
    assert verify_output("map_site", {"seed": 7, "max_steps": 10}, lied)["valid"] is False


def test_the_verdict_is_the_same_every_time(tmp_path: Path) -> None:
    found = site_map(11)
    output = reached(detour_through_loop(found))
    verdicts = [verify_task({"seed": 11, "max_steps": 40}, output, found, tmp_path) for _ in range(3)]
    assert verdicts[0] == verdicts[1] == verdicts[2]
