"""The plugin's tools: each takes its contract input and the workspace, and reads the seed's site."""

from __future__ import annotations

from pathlib import Path

from contract import (
    ActionInput,
    ActionOutput,
    ActionResult,
    ActionView,
    EpisodeOutput,
    EscapeInput,
    MappedAction,
    MappedPage,
    PageInput,
    PageOutput,
    SeedInput,
    SiteMapOutput,
    TriedAction,
)
from plugin.site import MAX_ACTIONS, action, build_site, shortest_steps


def _tried(site) -> list[TriedAction]:
    return [TriedAction(page_id=page, action_id=act, failure=failure) for page, act, failure in site.tried]


def start_episode(given: SeedInput, workspace: Path) -> EpisodeOutput:
    site = build_site(given.seed)
    return EpisodeOutput(
        seed=given.seed, start_page_id=site.start, target_title=site.titles[site.target], tried=_tried(site)
    )


def open_page(given: PageInput, workspace: Path) -> PageOutput:
    site = build_site(given.seed)
    edges = site.page(given.page_id)
    return PageOutput(
        page_id=given.page_id,
        title=site.titles[given.page_id],
        is_target=given.page_id == site.target,
        actions=[ActionView(action_id=action(index), label=edge.label) for index, edge in enumerate(edges)],
    )


def take_action(given: ActionInput, workspace: Path) -> ActionOutput:
    keys = [(ref.page_id, ref.action_id) for ref in given.actions]
    if not 1 <= len(keys) <= MAX_ACTIONS or len(set(keys)) != len(keys):
        raise ValueError(f"give 1 to {MAX_ACTIONS} distinct actions")
    site = build_site(given.seed)
    edges = [site.edge(page, act) for page, act in keys]  # raises for an action the site does not have
    return ActionOutput(
        results=[
            ActionResult(
                page_id=page,
                action_id=act,
                outcome=edge.outcome,
                next_page_id=edge.target,
                next_title=site.titles[edge.target],
                next_is_target=edge.target == site.target,
                next_actions=[
                    ActionView(action_id=action(index), label=found.label)
                    for index, found in enumerate(site.actions[edge.target])
                ],
            )
            for (page, act), edge in zip(keys, edges, strict=True)
        ]
    )


def map_site(given: EscapeInput, workspace: Path) -> SiteMapOutput:
    """The reference: the whole site, run out of the agent's sight, that the route is checked against."""
    site = build_site(given.seed)
    pages = [
        MappedPage(
            page_id=page,
            title=site.titles[page],
            actions=[
                MappedAction(action_id=action(index), label=edge.label, outcome=edge.outcome, next_page_id=edge.target)
                for index, edge in enumerate(edges)
            ],
        )
        for page, edges in sorted(site.actions.items())
    ]
    return SiteMapOutput(
        start_page_id=site.start,
        target_page_id=site.target,
        shortest_steps=shortest_steps(site),
        pages=pages,
        tried=_tried(site),
    )
