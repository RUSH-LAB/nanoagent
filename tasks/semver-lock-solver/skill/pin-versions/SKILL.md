---
name: pin-versions
description: Pick one version of every package in a small registry so all semver constraints hold and no yanked release is used, choosing the highest lock with packages taking priority A to Z.
---

# Pinning versions

You get `registry.json`, every package with all its releases (each a `version`, whether it is `yanked`, and its `dependencies`, package to constraint), and `requirements.txt`, the project's own requirements, one `<package> <constraint>` per line.

## Constraints

- `^x.y.z`: at least `x.y.z`, same major version.
- `~x.y.z`: at least `x.y.z`, same major and minor version.
- `=x.y.z`: exactly `x.y.z`.

Compare versions part by part as numbers: `1.12.0` is above `1.3.0`.

## A valid lock

Pick exactly one version of every package in the registry, whether or not anything needs it, such that:

- every project requirement holds for the version picked;
- every dependency of every picked release holds (dependencies of releases you did not pick don't matter);
- no picked release is yanked.

## The highest lock

Among the valid locks, take the highest one with packages in alphabetical order: give the first package the highest version that still leaves a valid lock possible for the rest, then the second package likewise given the first, and so on. An earlier package always outranks every later one. The newest version of each package on its own is usually not valid; you may have to search.

## Output format

End your reply with `<answer>` on a line of its own, then one line per package, A to Z, its name and the version picked as `anvil 1.1.2`, then `</answer>` on a line of its own:

```
<answer>
anvil 1.1.2
beacon 2.1.2
</answer>
```
