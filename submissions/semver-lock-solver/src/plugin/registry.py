"""Builds a registry from its seed, and solves it by backtracking (the verifier uses brute force instead)."""

from __future__ import annotations

from pathlib import Path

from contract import Pin, PinnedRegistryOutput, RegistryOutput, Release, Requirement, SolveInput
from plugin.rng import Rng
from verifier.rules import MAX_SEED, parse, satisfies

PACKAGES = ("anvil", "beacon", "cobalt", "dynamo", "ember", "flint", "garnet", "harbor")
ATTEMPTS = 500


def _versions(rng: Rng) -> list[str]:
    found: set[str] = set()
    while len(found) < rng.between(3, 4):
        found.add(f"{rng.between(1, 3)}.{rng.between(0, 4)}.{rng.between(0, 3)}")
    return sorted(found, key=parse)


def _constraint(rng: Rng, version: str) -> str:
    return rng.pick("^~=") + version


def _attempt(seed: int, attempt: int) -> PinnedRegistryOutput | None:
    rng = Rng(f"registry:{seed}:{attempt}")
    names = sorted(rng.shuffled(PACKAGES)[:5])
    versions = {name: _versions(rng) for name in names}
    witness = {name: rng.pick(versions[name]) for name in names}

    releases = []
    for name in names:
        for version in versions[name]:
            others = rng.shuffled([other for other in names if other != name])[: rng.between(0, 2)]
            fits = version == witness[name]
            depends = [
                Requirement(other, _constraint(rng, witness[other] if fits else rng.pick(versions[other])))
                for other in others
            ]
            yanked = not fits and rng.below(6) == 0
            releases.append(Release(name, version, yanked, depends))
    requirements = [Requirement(name, _constraint(rng, witness[name])) for name in rng.shuffled(names)[:2]]

    lock = solve(requirements, releases)
    newest = {
        name: max((r.version for r in releases if r.package == name and not r.yanked), key=parse) for name in names
    }
    # The task is only worth setting when taking the newest of everything fails.
    if lock is None or lock == newest:
        return None
    return PinnedRegistryOutput(seed, requirements, releases, [Pin(name, lock[name]) for name in names])


def solve(requirements: list[Requirement], releases: list[Release]) -> dict[str, str] | None:
    """Assign packages alphabetically, newest first: the first full lock found is the highest."""
    names = sorted({release.package for release in releases})
    index = {(release.package, release.version): release for release in releases}

    def allowed(lock: dict[str, str]) -> bool:
        needs = [*requirements, *(need for item in lock.items() for need in index[item].depends)]
        return all(need.package not in lock or satisfies(lock[need.package], need.constraint) for need in needs)

    def walk(lock: dict[str, str]) -> dict[str, str] | None:
        if len(lock) == len(names):
            return lock
        name = names[len(lock)]
        options = [release for release in releases if release.package == name and not release.yanked]
        for release in sorted(options, key=lambda item: parse(item.version), reverse=True):
            attempt = {**lock, name: release.version}
            if allowed(attempt):
                found = walk(attempt)
                if found:
                    return found
        return None

    return walk({})


def build_case(seed: int) -> PinnedRegistryOutput:
    if not 1 <= seed <= MAX_SEED:
        raise ValueError(f"seed must be 1 to {MAX_SEED}, got {seed}")
    for attempt in range(ATTEMPTS):
        case = _attempt(seed, attempt)
        if case is not None:
            return case
    raise RuntimeError(f"no usable registry for seed {seed} in {ATTEMPTS} attempts")


def pin_registry(given: SolveInput, workspace: Path) -> PinnedRegistryOutput:
    return build_case(given.seed)


def read_registry(given: SolveInput, workspace: Path) -> RegistryOutput:
    case = build_case(given.seed)
    return RegistryOutput(case.seed, case.requirements, case.releases)
