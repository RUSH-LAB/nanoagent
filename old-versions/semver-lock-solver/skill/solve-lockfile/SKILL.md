---
name: solve-lockfile
description: Chooses the lexicographically highest valid version lock for every package in a registry, honoring constraints and yanked releases. Use when asked to pick package versions.
---

# Solve lockfile

## Goal

You are given a registry containing every package and all of its releases. For each release, the data tells you its version, whether it is yanked, and what other packages it requires. Pick exactly one version of every package in the registry so that all constraints are satisfied, then choose the highest possible valid lock.

## Version constraints

- `^x.y.z` allows versions at or above `x.y.z` with the same major version.
- `~x.y.z` allows versions at or above `x.y.z` with the same major and minor versions.
- `=x.y.z` allows only `x.y.z`.
- Versions are compared numerically by each part: for example, `1.10.0` is above `1.9.0`.

## Validity

A lock is valid when:

- every project requirement holds for the chosen version of the required package;
- every requirement of every chosen release holds for the chosen versions of the packages it depends on;
- requirements from releases that were not chosen are ignored;
- no chosen release is yanked.

Every package in the registry must receive a chosen version, even if nothing requires it.

## Highest lock

Order the packages alphabetically by name. Process them in that order. For each package, choose the numerically highest version that still allows a valid lock to be completed for all remaining packages. Once a package’s version is fixed, do not lower it to improve later packages. Earlier packages always outrank later packages.

## Files to write

Write a JSON lockfile at the exact path `locks/<seed>.json` (for example `locks/1.json` for case 1), relative to your working directory. It is one JSON object with exactly these two keys and nothing else:

- `"seed"`: the case number as an integer.
- `"pins"`: a list of objects, one for each package in the registry.
  - `"package"`: the package name.
  - `"version"`: the chosen version string.

Make sure every package appears exactly once in `pins`, sorted by `package`, A to Z, the same pins in the same order as in `answer.json`.

## Process

Use the registry data given in the prompt. You may compute the lock with a script or by reasoning, but the final lockfile must satisfy all rules above. Then report the case number, the lockfile path, and the same pins.

## Your answer

Write `answer.json` in the folder you were started in (your working directory), not in a skill's folder: one JSON object of this shape, each `<...>` replaced by its value (a number, true or false, or null written without quotes).

```json
{
  "seed": <a whole number: the case number, 1 to 100000>,
  "path": "<the path of the file you wrote besides answer.json, relative to your working directory, such as reports/x.json (never absolute)>",
  "pins": [
    {
      "package": "<the package>",
      "version": "<the version chosen>"
    }
  ]
}
```

Its fields:

- `seed` (whole number): The case number, 1 to 100000
- `path` (text): The saved lockfile, relative to your working directory
- `pins` (list): One chosen version per package
  - `package` (text): The package
  - `version` (text): The version chosen

List `pins` sorted by `package`, A to Z (plain character order, as Python's sorted() gives).
