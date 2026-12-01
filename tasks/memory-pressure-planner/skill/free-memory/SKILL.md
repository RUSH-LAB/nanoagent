---
name: free-memory
description: Finds which open apps to close with least total reopen time while meeting a memory target. Use when asked how to lower memory by closing apps.
---

# Free memory

## Goal
Pick open apps to close so the machine's used memory is at or below the target memory, while the total time needed to reopen the chosen apps is as small as possible. If no memory must be freed, close nothing. If even closing every closable app frees too little, report that it is not possible.

## Inputs and units
The case gives the operating system's base memory, the target memory, and, for every open app, its memory size, its reopen time, and whether it is protected. The open apps listed are the only open apps. The current used memory is the operating system base memory plus the sum of all open apps' memory sizes. Memory values are in MB and reopen times are in seconds; use them as given, with no rounding.

## Amount that must be freed
Subtract the target memory from the current used memory. The closed apps must free at least that much memory. If the result is zero or negative, close no apps, use a total reopen time of 0, and answer that the case is possible.

## Apps that may be closed
An app may be closed only if it is not protected. Protected apps are the foreground app and any app with unsaved work. Never include a protected app in the set to close. All other open apps are closable.

## Choosing the set
From the closable apps, choose a subset whose total memory size is at least the amount that must be freed. Among all subsets that meet that memory requirement, choose one with the smallest total reopen time. Closing the largest apps first, or following any listed order, is not always cheapest; compare combinations. You may use any calculation method you like.

If several subsets have the same smallest total reopen time, any one is acceptable. The order of the chosen apps does not matter. List each chosen app once. After choosing, check that the sum of their memory sizes is enough and that the resulting used memory is at or below the target.

## Impossible cases
Add the memory sizes of all closable apps. If that total is less than the amount that must be freed, no valid set exists. In that case choose no apps, set the total reopen time to 0, and answer that the case is not possible.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "possible": <true or false: whether closing apps that are not protected can bring used memory to the target or below>,
  "close": [
    "<string>"
  ],
  "reopen_s": <a whole number: the closed apps' reopen_s added up; 0 when none are closed>
}
```

Its fields:

- `possible` (true or false): Whether closing apps that are not protected can bring used memory to the target or below
- `close` (list): Apps to close, each once and none protected, that bring used memory to the target or below with the smallest total reopen time; empty when nothing needs closing or it is not possible
- `reopen_s` (whole number): The closed apps' reopen times added up; 0 when none are closed

List `close` sorted by app name, A to Z in plain character order (uppercase before lowercase).
