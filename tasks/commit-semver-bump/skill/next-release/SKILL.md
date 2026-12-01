---
name: next-release
description: Determines the next release version and changelog groups from commit messages. Use it when given a version and commits to classify and bump.
---

# Next release

## Task Overview

You are given a current version (three numbers separated by dots, e.g., MAJOR.MINOR.PATCH) and a list of commit messages, each possibly having a header line and a body. You must determine the next release version and group descriptions for the changelog. The commit messages are the complete data; there is no other source.

## Input Rules

- The current version is provided explicitly.
- Commit messages are listed in chronological order (oldest first). Keep that order for all output.
- For each commit, use only the first line as its header; any remaining lines are its body.

## Commit Classification

A commit is *conventional* if its header matches this pattern exactly:

`type(scope)!: description`

- `type`: one or more lowercase letters (e.g., `feat`, `fix`, `perf`, `docs`, `chore`).
- `scope`: optional, one or more lowercase letters, digits, or hyphens, enclosed in parentheses. If present, it must come right after the type.
- `!`: optional, may appear after the type or scope (but before the colon). It marks the commit as breaking.
- After the colon there is exactly one space, then the description: must start with a non‑space character and may contain anything.

Any header that deviates (wrong case, missing space, empty description, bad scope, extra characters, etc.) is **not conventional** and contributes nothing.

A conventional commit is **breaking** if:
- its header contains the `!` before the colon, OR
- any line in its body starts exactly with `BREAKING CHANGE: ` or `BREAKING-CHANGE: ` (note the trailing space after the colon).

Breaking overrides all other classifications.

Otherwise, a conventional commit’s type determines its category:
- `feat` → **feature**
- `fix` or `perf` → **fix**
- any other type → **other** (ignored)

Non‑conventional commits and `other` commits are ignored for both version calculation and changelog groups.

## Determining the Release Level

Compute the highest level required by any commit:

- A breaking commit needs a **major** release.
- A feature commit needs a **minor** release.
- A fix commit needs a **patch** release.
- If no commit requires anything, the level is **none**.

Exception: if the current version’s major part is `0`, then a breaking commit only needs a **minor** release (not major). This exception applies only to the level; a breaking commit still goes in the breaking group.

## Bumping the Version

Given the release level, produce the next version:

- **major**: increment the major number, set minor and patch to `0`.
- **minor**: increment the minor number, set patch to `0`.
- **patch**: increment the patch number.
- **none**: leave the version unchanged.

Versions are exactly three plain numbers without leading zeros, no `v` prefix, no pre‑release or build metadata.

## Building the Changelog Groups

Use the descriptions exactly as they appear after the `': '` (do not include the colon or space). List them in the original commit order (oldest first).

- **Breaking group**: all breaking commits’ descriptions (regardless of type). A breaking commit appears only here, never in the other groups.
- **Features group**: all non‑breaking `feat` commits’ descriptions.
- **Fixes group**: all non‑breaking `fix` or `perf` commits’ descriptions.
- All other commits (non‑conventional, `other` type, or breaking ones already placed) are omitted entirely.

## Output

Your final answer must include the release level (one of `major`, `minor`, `patch`, `none`), the next version (as a string), and the three changelog groups (as lists of descriptions in the required order). The order of these five items is fixed; follow the order given to you in the request. No additional commentary or reasoning is needed.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "level": "<one of major, minor, patch, none>",
  "next_version": "<current_version raised by level>",
  "breaking": [
    "<string>"
  ],
  "features": [
    "<string>"
  ],
  "fixes": [
    "<string>"
  ]
}
```

Its fields:

- `level` (one of `major`, `minor`, `patch`, `none`): The highest any commit needs
- `next_version` (text): current_version raised by level
- `breaking` (list): The descriptions of breaking commits, oldest first
- `features` (list): The descriptions of feature commits that are not breaking, oldest first
- `fixes` (list): The descriptions of fix commits that are not breaking, oldest first
