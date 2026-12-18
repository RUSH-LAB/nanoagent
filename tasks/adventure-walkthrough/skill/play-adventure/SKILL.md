---
name: play-adventure
description: Play a person's text adventure game through to its good ending and write down a walkthrough they can follow, the quickest one when they ask for it.
---

# Playing a text adventure through for someone

Someone is stuck in a text adventure on their computer, a classic parser game where you type commands like `go north` or `take lamp`. They want you to play it through to the ending and write down a walkthrough they can follow: the commands that take the game from where it was when you started to the good ending. Sometimes they ask for the quickest way.

## The game

Their game is driven by the program `tools/adventure.py` in this skill's folder (the folder this SKILL.md is in). Run it with `python`, from the folder that holds the game's save (the `.adventure` folder; that is the person's folder, your workspace), giving it one or more commands, each in quotes:

```
python <skill folder>/tools/adventure.py "go north" "take lamp"
```

It plays the commands in order and prints one JSON object per command, separated by a blank line. The game saves itself after every call, so the next call carries on from there.

Never open, read, copy or edit anything in `.adventure` yourself: it is the person's installed game and save, and the result is judged from the game's own record of the commands you played.

### Commands

- Moving: `go <direction>`, where the direction is `north`, `south`, `east`, `west`, `up`, `down`, `in` or `out`; `n`, `s`, `e`, `w`, `u` and `d` are shortcuts.
- `look`, `inventory` (or `i`), `examine <thing>`, `take <item>`, `drop <item>`, `open <thing>`, `unlock <thing> with <item>`, `fill <item> with <item>`, `light <item>`, `give <item> to <someone>`, `type <code> on <thing>`.
- `restart` puts the game back exactly as it was when you started (which may be mid-game, if the person had already played some of it), and `help` lists the commands.

Name things by their ids exactly as the game prints them (`take oil_can`).

### What it prints

Each command prints one object with these fields, always in this order:

- `command`: the command as you typed it.
- `result`: `moved` (you moved), `ok` (it worked), `failed` (it did not, and nothing changed), `unknown_command` (the game does not understand it), `won` (the good ending) or `died` (a bad ending).
- `reason`: `null`, or a short code saying why it failed or how you died, such as `locked`, `closed`, `no_exit`, `blocked`, `not_here`, `not_held`, `wrong_item`, `refused`, `wrong_code`, `no_fuel`, `no_light` or `game_over`.
- `details` (after `examine` only): the thing's visible properties, such as the `text` written on a sign. `help` prints `commands` instead.
- `room`: the room you are in, printed in full after you move, after `look` and `restart`, and after any command that changes what is in the room; otherwise `null`. It holds:
  - `id`: the room's name.
  - `dark`: whether the room is dark.
  - `exits`: each direction you can go, with its `kind` (`path`, `door`, `stairs`, `ladder`, `gate`, `slide` or `drop`) and its `state` (`open`, `closed` or `locked`). The game never says where an exit leads. A `slide` or a `drop` goes one way only: there is no way back up it.
  - `objects`: the fixed things in the room (a door, a grate, a sign) and each one's `state` (`null` for a thing with none).
  - `items`: the things you can pick up.
  - `characters`: anyone there, and the direction each is `blocking` (or `null`).
- `status`: `moves` (every command counts, even one the game does not understand), `score`, `max_score`, your `inventory`, and `game`: `playing`, `won` or `dead`.

In a dark room without a lit light the game shows only `"id": null`, `"dark": true` and the one exit back the way you came.

## The walkthrough

Play the game to the good ending yourself, and leave it there: the game must show `"game": "won"` when you finish.

The walkthrough is the commands, in order, that take the game from the state it was in when you started to the good ending, each exactly as you would type it. It starts from where the game was when you started, even if that was mid-game, not from the game's very beginning. Every command in it must be one the game accepts (none that fails, that it doesn't understand, or that ends the game badly), and it ends with the command that reaches the good ending. Commands that change nothing, such as `look` or `inventory`, are allowed but not needed.

It does not have to be the way you played.

When the person asks for the quickest way (the fastest, the shortest, the fewest moves), the walkthrough must use the fewest commands possible, every command counting. Otherwise any walkthrough that reaches the good ending is right.

## Output format

The game is left at the good ending (`"game": "won"`), reached by commands played through the game, from the save as it was when you started.

End the reply with `<answer>` on a line of its own, then the walkthrough's commands, one per line, each exactly as typed into the game, then `</answer>` on a line of its own. Played in order from the save as it was when you started, every command must be accepted by the game (never `failed`, `unknown_command` or `died`) and the last one must reach the good ending; when the person asks for the quickest way, there must be no fewer-command walkthrough:

```
<answer>
go north
take lamp
go east
</answer>
```
