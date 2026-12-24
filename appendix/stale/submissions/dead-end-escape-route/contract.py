"""Each tool's and task's typed input and output (see nanoagent.plugin.v0001.contract): declarations only."""

from dataclasses import dataclass
from enum import Enum
from typing import Annotated

from slimconfig import Output


class Tool(Enum):
    START_EPISODE = "start_episode"
    OPEN_PAGE = "open_page"
    TAKE_ACTION = "take_action"
    MAP_SITE = "map_site"


class Task(Enum):
    ESCAPE_DEAD_END = "escape-dead-end"


class Outcome(Enum):
    MOVED = "moved"
    BROKEN = "broken"


class Failure(Enum):
    BROKEN = "broken"
    DEAD_END = "dead_end"


class RouteStatus(Enum):
    REACHED = "reached"
    OUT_OF_REACH = "out_of_reach"


SEED = "The site's seed, 0 to 1000000: the same seed always builds the same site"
PAGE_ID = "A page id, p followed by two digits, e.g. p00"
ACTION_ID = "An action id on its page, a followed by a digit, e.g. a2"
MAX_STEPS = "The most actions the route may take, 1 to 40"


@dataclass
class SeedInput(Output):
    seed: Annotated[int, SEED]


@dataclass
class TriedAction(Output):
    page_id: Annotated[str, "The page the action is on"]
    action_id: Annotated[str, "The action that was tried before"]
    failure: Annotated[Failure, "How it failed: broken (the link errors) or dead_end (it leads into pages with no way on)"]


@dataclass
class EpisodeOutput(Output):
    seed: Annotated[int, SEED]
    start_page_id: Annotated[str, "The page the route starts on"]
    target_title: Annotated[str, "The title of the page the route must reach"]
    tried: Annotated[list[TriedAction], "The already-tried memory: actions that failed in earlier episodes"]


@dataclass
class PageInput(Output):
    seed: Annotated[int, SEED]
    page_id: Annotated[str, PAGE_ID]


@dataclass
class ActionView(Output):
    action_id: Annotated[str, ACTION_ID]
    label: Annotated[str, "The link's text, as the page shows it"]


@dataclass
class PageOutput(Output):
    page_id: Annotated[str, PAGE_ID]
    title: Annotated[str, "The page's title"]
    is_target: Annotated[bool, "Whether this is the page the route must reach"]
    actions: Annotated[list[ActionView], "The page's actions, in order a0, a1, ..."]


@dataclass
class ActionRef(Output):
    page_id: Annotated[str, PAGE_ID]
    action_id: Annotated[str, ACTION_ID]


@dataclass
class ActionInput(Output):
    seed: Annotated[int, SEED]
    actions: Annotated[list[ActionRef], "The actions to try, 1 to 20 distinct (page_id, action_id) pairs"]


@dataclass
class ActionResult(Output):
    page_id: Annotated[str, "The page the action was taken on"]
    action_id: Annotated[str, "The action taken"]
    outcome: Annotated[Outcome, "moved, or broken: the link errors and the agent stays on the page"]
    next_page_id: Annotated[str, "The page the agent is on after the action; the same page when broken"]
    next_title: Annotated[str, "That page's title"]
    next_is_target: Annotated[bool, "Whether that page is the target"]
    next_actions: Annotated[list[ActionView], "That page's actions, in order a0, a1, ..."]


@dataclass
class ActionOutput(Output):
    results: Annotated[list[ActionResult], "What each action did, in the order given"]


@dataclass
class EscapeInput(Output):
    seed: Annotated[int, SEED]
    max_steps: Annotated[int, MAX_STEPS]


@dataclass
class MappedAction(Output):
    action_id: Annotated[str, ACTION_ID]
    label: Annotated[str, "The link's text"]
    outcome: Annotated[Outcome, "What taking it does"]
    next_page_id: Annotated[str, "Where it leads; its own page when broken"]


@dataclass
class MappedPage(Output):
    page_id: Annotated[str, PAGE_ID]
    title: Annotated[str, "The page's title"]
    actions: Annotated[list[MappedAction], "Every action on the page"]


@dataclass
class SiteMapOutput(Output):
    start_page_id: Annotated[str, "The start page"]
    target_page_id: Annotated[str, "The target page"]
    shortest_steps: Annotated[int, "The fewest actions from start to target that avoid every tried action"]
    pages: Annotated[list[MappedPage], "Every page of the site"]
    tried: Annotated[list[TriedAction], "The already-tried memory"]


@dataclass
class RouteStep(Output):
    page_id: Annotated[str, "The page the action is taken on"]
    action_id: Annotated[str, "The action taken"]
    next_page_id: Annotated[str, "The page take_action reported the agent on afterwards"]


@dataclass
class RouteOutput(Output):
    status: Annotated[RouteStatus, "reached: the steps reach the target; out_of_reach: no route within max_steps"]
    steps: Annotated[list[RouteStep], "The route from the start page, in order; empty when out_of_reach"]
    final_page_id: Annotated[str, "The page the route ends on: the target, or the start page when out_of_reach"]


TOOLS = {
    Tool.START_EPISODE: (SeedInput, EpisodeOutput),
    Tool.OPEN_PAGE: (PageInput, PageOutput),
    Tool.TAKE_ACTION: (ActionInput, ActionOutput),
    Tool.MAP_SITE: (EscapeInput, SiteMapOutput),
}
TASKS = {
    Task.ESCAPE_DEAD_END: (EscapeInput, RouteOutput),
}
