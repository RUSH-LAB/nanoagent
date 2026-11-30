"""The verdict on a submitted lockfile: named constraints, judged in order."""

from .checks import repeated, result, saved_json
from .rules import best_lock, lock_problems


def as_lock(pins):
    return {pin.package: pin.version for pin in pins}


def key_problem(seed, pinned):
    """Why the answer key can't be trusted, or None. Brute force must reach the solver's answer."""
    if pinned is None:
        return "no answer key was pinned"
    if pinned.seed != seed:
        return f"the answer key is for seed {pinned.seed}, not {seed}"
    best = best_lock(pinned.requirements, pinned.releases)
    if best is None:
        return "no valid lock exists"
    return None if best == as_lock(pinned.pins) else "brute force does not confirm the answer key"


def saved_problem(output, workspace):
    expected = f"locks/{output.seed}.json"
    if output.path != expected:
        return f"the submission names {output.path!r}, not {expected!r}"
    saved = saved_json(workspace, expected)
    if saved is None:
        return f"no lockfile is saved at {expected}: call write_lockfile before submitting"
    try:
        same = saved["seed"] == output.seed and {
            entry["package"]: entry["version"] for entry in saved["pins"]
        } == as_lock(output.pins)
    except (KeyError, TypeError):
        return f"the file at {expected} is not a lockfile"
    return None if same else f"the submission differs from the lockfile saved at {expected}"


def coverage_problem(output, pinned):
    """One pin per package, each a release that exists."""
    named = [pin.package for pin in output.pins]
    known = {release.package for release in pinned.releases}
    if repeated(named):
        return f"pinned more than once: {', '.join(repeated(named))}"
    if known - set(named):
        return f"never pinned: {', '.join(sorted(known - set(named)))}"
    releases = {(release.package, release.version) for release in pinned.releases}
    unknown = [f"{pin.package} {pin.version}" for pin in output.pins if (pin.package, pin.version) not in releases]
    return f"no such release: {', '.join(unknown)}" if unknown else None


def lock_verdict(arguments, output, reference, workspace):
    problem = key_problem(arguments.seed, reference)
    if problem:
        return result(False, f"answer-key: {problem}", score=0.0, failed=["answer-key"])
    if output.seed != arguments.seed:
        return result(False, f"seed: the submission is for seed {output.seed}", score=0.0, failed=["seed"])
    problem = saved_problem(output, workspace)
    if problem:
        return result(False, f"saved: {problem}", score=0.0, failed=["saved"])
    problem = coverage_problem(output, reference)
    if problem:
        return result(False, f"coverage: {problem}", score=0.0, failed=["coverage"])

    lock = as_lock(output.pins)
    broken = lock_problems(reference.requirements, reference.releases, lock)
    if broken:
        return result(False, f"valid-lock: {broken[0]} (+{len(broken) - 1} more)", score=0.0, failed=["valid-lock"])
    best = as_lock(reference.pins)
    if lock == best:
        return result(True, f"All checks hold: the lock is valid and the highest of all valid locks: {lock}")
    same = sum(lock[name] == best[name] for name in best) / len(best)
    message = f"highest-lock: the lock is valid, but a higher one exists: {best}"
    return result(False, message, score=min(0.5 + same / 2, 0.99), failed=["highest-lock"], expected=best)
