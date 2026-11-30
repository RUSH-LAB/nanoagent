from __future__ import annotations

import pytest
from routes import shortest_route, site_map

from contract import ActionInput, ActionRef, Failure, Outcome, PageInput, SeedInput
from plugin import open_page, start_episode, take_action
from plugin.site import build_site, shortest_steps


def test_a_seed_always_builds_the_same_site() -> None:
    assert build_site(42) == build_site(42)
    assert site_map(42) == site_map(42)
    assert build_site(42) != build_site(43)


@pytest.mark.parametrize("seed", range(300))
def test_every_site_has_a_reachable_target_and_its_traps(seed: int) -> None:
    site = build_site(seed)
    assert 4 <= shortest_steps(site) <= 6
    failures = {failure for _, _, failure in site.tried}
    assert failures == {Failure.BROKEN, Failure.DEAD_END}
    broken = [(page, edge) for page, edges in site.actions.items() for edge in edges if edge.outcome is Outcome.BROKEN]
    assert len(broken) == 3 and len(site.tried) == 3  # one broken link is not in the memory
    assert len(shortest_route(site_map(seed))) == shortest_steps(site)


def test_the_tools_agree_with_the_map() -> None:
    episode = start_episode(SeedInput(seed=7), None)
    found = site_map(7)
    assert episode.start_page_id == found.start_page_id == "p00"
    assert episode.tried == found.tried
    for page in found.pages:
        shown = open_page(PageInput(seed=7, page_id=page.page_id), None)
        assert [act.action_id for act in shown.actions] == [act.action_id for act in page.actions]
        assert shown.is_target == (page.page_id == found.target_page_id)
        refs = [ActionRef(page_id=page.page_id, action_id=act.action_id) for act in page.actions]
        taken = take_action(ActionInput(seed=7, actions=refs), None).results
        for act, result in zip(page.actions, taken, strict=True):
            assert (result.outcome, result.next_page_id) == (act.outcome, act.next_page_id)
            landed = open_page(PageInput(seed=7, page_id=result.next_page_id), None)
            assert (result.next_title, result.next_is_target, result.next_actions) == (
                landed.title, landed.is_target, landed.actions)
    target = open_page(PageInput(seed=7, page_id=found.target_page_id), None)
    assert target.title == episode.target_title


def test_the_tools_refuse_what_the_site_does_not_have() -> None:
    with pytest.raises(ValueError, match="no page"):
        open_page(PageInput(seed=7, page_id="p99"), None)
    with pytest.raises(ValueError, match="no action"):
        take_action(ActionInput(seed=7, actions=[ActionRef(page_id="p00", action_id="a9")]), None)
    with pytest.raises(ValueError, match="distinct"):
        take_action(ActionInput(seed=7, actions=[ActionRef(page_id="p00", action_id="a0")] * 2), None)
    with pytest.raises(ValueError, match="distinct"):
        take_action(ActionInput(seed=7, actions=[]), None)
    with pytest.raises(ValueError, match="seed"):
        start_episode(SeedInput(seed=-1), None)
