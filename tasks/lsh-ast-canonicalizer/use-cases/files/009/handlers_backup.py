"""Command handlers for the club's chat bot.

Messages arrive as dicts from the gateway: {"type": "command", "name": ..., "args": [...], "user": {...}}
"""

import asyncio
import logging

log = logging.getLogger("bot.handlers")
ADMINS = {"maya", "deshawn", "li.wei"}
queue = []
history_size = 20


async def handle(message, reply):
    match message:
        case {"type": "command", "name": "help"}:
            await reply("commands: help, roll, queue, skip, kick")
        case {"type": "command", "name": "roll", "args": [sides]}:
            await reply(roll(int(sides)))
        case {"type": "command", "name": "queue", "args": [first, *rest], "user": {"name": who}}:
            await reply(add_to_queue(who, " ".join([first, *rest])))
        case {"type": "command", "name": "skip", "user": {"name": who}} if who in ADMINS:
            await reply(skip())
        case {"type": "command", "name": "kick", "args": [target], "user": {"name": who, **extra}}:
            await kick(who, target, extra.get("roles", []), reply)
        case {"type": "command", "name": unknown}:
            await reply(f"no command called {unknown}, try help")
        case _:
            log.debug("ignored %r", message)


def roll(sides, rolls=1):
    import random

    if sides < 2 or sides > 1000:
        return "pick between 2 and 1000 sides"
    results = [random.randint(1, sides) for _ in range(rolls)]
    return f"rolled {', '.join(map(str, results))}"


def add_to_queue(who, song):
    if any(entry[0] == who for entry in queue):
        return f"{who}, you already have a song queued"
    queue.append((who, song))
    count = len(queue)
    limit = history_size
    if count > limit:
        del queue[0]
    return f"queued {song} at position {min(count, limit)}"


def skip():
    if not queue:
        return "nothing to skip"
    who, song = queue.pop(0)
    return f"skipped {song} from {who}"


async def kick(who, target, roles, reply, timeout=5.0):
    if who not in ADMINS and "moderator" not in roles:
        await reply("only admins and moderators can kick")
        return
    try:
        async with asyncio.timeout(timeout):
            await reply(f"/kick {target}")
    except TimeoutError as problem:
        log.warning("kick of %s timed out: %s", target, problem)
        await reply(f"could not kick {target} right now")
