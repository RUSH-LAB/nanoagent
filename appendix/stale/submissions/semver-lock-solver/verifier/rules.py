"""The lockfile rules, and a brute-force search over every possible lock."""

from itertools import product

MAX_SEED = 100_000


def parse(version):
    return tuple(int(part) for part in version.split("."))


def satisfies(version, constraint):
    """Whether ``version`` is allowed by ``^x.y.z``, ``~x.y.z`` or ``=x.y.z``."""
    have, base = parse(version), parse(constraint[1:])
    if constraint[0] == "=":
        return have == base
    if constraint[0] == "^":
        return have >= base and have[0] == base[0]
    if constraint[0] == "~":
        return have >= base and have[:2] == base[:2]
    raise ValueError(f"unknown constraint {constraint!r}")


def lock_problems(requirements, releases, lock):
    """Every rule ``lock`` ({package: version}) breaks: the project's requirements, each chosen
    release's own requirements, and no withdrawn release."""
    chosen = {(release.package, release.version): release for release in releases}
    problems = []
    for need in requirements:
        if not satisfies(lock[need.package], need.constraint):
            problems.append(f"the project needs {need.package} {need.constraint}, not {lock[need.package]}")
    for package, version in lock.items():
        release = chosen[(package, version)]
        if release.yanked:
            problems.append(f"{package} {version} is yanked")
        for need in release.depends:
            if not satisfies(lock[need.package], need.constraint):
                problems.append(f"{package} {version} needs {need.package} {need.constraint}, not {lock[need.package]}")
    return problems


def best_lock(requirements, releases):
    """The valid lock whose versions are highest, comparing packages in alphabetical order; None
    when no lock is valid. Tries every combination."""
    names = sorted({release.package for release in releases})
    versions = [[release.version for release in releases if release.package == name] for name in names]
    valid = [
        dict(zip(names, combination))
        for combination in product(*versions)
        if not lock_problems(requirements, releases, dict(zip(names, combination)))
    ]
    return max(valid, key=lambda lock: [parse(lock[name]) for name in names], default=None)
