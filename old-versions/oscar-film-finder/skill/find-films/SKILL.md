---
name: find-films
description: Finds films by year range and award conditions (won, not won, nominated but lost). Use it when asked to list films matching such criteria.
---

# Find films

## Purpose

This skill determines which films satisfy a set of award-related conditions within a given range of film years. The conditions may specify awards a film must have won, awards it must have been nominated for but not won, and awards it must not have won. The answer is a list of matching films, each with its title and its film year (the year whose films the ceremony honored).

## Input

You will receive a description of the data: a list of film years, and for each year, information about films and their award results. The user will also give conditions: which awards must be won, which must be nominated but not won, and which must not be won. These sets may be empty. The year range is given with a start and end year.

## Rules

1. **Order of checks**: First, if the start year is later than the end year, the answer is `invalid_years`. Next, if the start year is before 1928 or the end year after 2025, the answer is `out_of_range`. If either applies, stop and report that status.

2. **Determining candidates**: For each year in the range (inclusive), look at the films for that year. A film becomes a candidate if:
   - It won every award in the "must win" set.
   - For every award in the "must be nominated but lost" set, it was nominated for that award but did not win it.
   - If both the "must win" and "must be nominated but lost" sets are empty, then every film that has any nomination (for any award) in that year is a candidate.

3. **Excluding films that won certain awards**: From the candidate list, keep only those films that did not win any award in the "must not win" set. Note: a film that was not nominated for such an award is considered not to have won it, so it passes.

4. **Result**: Each film that survives the above steps is reported once with its title and its film year. If no films survive, report `no_matches`.

## Notes

- Always use the exact title as it appears in the given data, with the same capitalization, spelling and punctuation.
- The year reported is the film year (the year the ceremony honored).
- If a film appears in multiple years (unlikely but possible), treat each occurrence separately.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "status": "<one of found, no_matches, invalid_years, out_of_range>",
  "films": [
    {
      "title": "<the film's title as the Academy's records give it>",
      "year": <a whole number: the film year of the ceremony whose records meet the conditions>
    }
  ]
}
```

Its fields:

- `status` (one of `found`, `no_matches`, `invalid_years`, `out_of_range`): `found` when at least one film matches, otherwise the status the rules give
- `films` (list): Every film that meets the conditions, each once, sorted by title as stated below; empty unless status is found
  - `title` (text): The film's title as the Academy's records give it
  - `year` (whole number): The film year of the ceremony whose records meet the conditions

List `films` sorted by `title`, A to Z (plain character order, as Python's sorted() gives).
