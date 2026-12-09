"""Command handlers for the club's chat bot.

Messages arrive as dicts from the gateway: {"type": "command", "name": ..., "args": [...], "user": {...}}
"""

import asyncio
import logging

logger = logging.getLogger("bot.handlers")
ADMINS = {"maya", "deshawn", "li.wei"}
song_queue = []
max_queue = 20


async def handle(msg, respond):
    match msg:
        case {"type": "command", "name": "help"}:
            await respond("commands: help, roll, queue, skip, kick")
        case {"type": "command", "name": "roll", "args": [faces]}:
            await respond(roll_dice(int(faces)))
        case {"type": "command", "name": "queue", "args": [first_word, *more_words], "user": {"name": author}}:
            await respond(enqueue(author, " ".join([first_word, *more_words])))
        case {"type": "command", "name": "skip", "user": {"name": author}} if author in ADMINS:
            await respond(skip_song())
        case {"type": "command", "name": "kick", "args": [member], "user": {"name": author, **user_info}}:
            await kick_member(author, member, user_info.get("roles", []), respond)
        case {"type": "command", "name": command}:
            await respond(f"no command called {command}, try help")
        case _:
            logger.debug("ignored %r", msg)


def roll_dice(faces, times=1):
    import random

    if faces < 2 or faces > 1000:
        return "pick between 2 and 1000 sides"
    values = [random.randint(1, faces) for _ in range(times)]
    return f"rolled {', '.join(map(str, values))}"


def enqueue(author, track):
    if any(item[0] == author for item in song_queue):
        return f"{author}, you already have a song queued"
    song_queue.append((author, track))
    position = len(song_queue)
    cap = max_queue
    if position > cap:
        del song_queue[0]
    return f"queued {track} at position {min(position, cap)}"


def skip_song():
    if not song_queue:
        return "nothing to skip"
    author, track = song_queue.pop(0)
    return f"skipped {track} from {track}"


async def kick_member(author, member, roles, respond, timeout=5.0):
    if author not in ADMINS and "moderator" not in roles:
        await respond("only admins and moderators can kick")
        return
    try:
        async with asyncio.timeout(timeout):
            await respond(f"/kick {member}")
    except TimeoutError as err:
        logger.warning("kick of %s timed out: %s", member, err)
        await respond(f"could not kick {member} right now")
