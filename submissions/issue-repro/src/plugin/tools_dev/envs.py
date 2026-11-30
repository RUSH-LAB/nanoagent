"""Step 3: one hashed, wheel-only lock per environment and platform.

For every (repository, version) the candidate instances use, the recipe's requirements are compiled
with ``uv pip compile --only-binary :all: --generate-hashes`` for each platform (macOS arm64 and
x86-64, Linux x86-64) and the recipe's Python, with every release after EXCLUDE_NEWER excluded. An
optional extra that has no wheels for some platform is dropped (and recorded) until all three
platforms compile from the same requirement list; the project's own release, used only to steer the
resolution, is then removed from the locks. Writes src/plugin/data/envs.json and build/envs.json."""

from __future__ import annotations

import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from plugin import upstream
from plugin.tools_dev import recipes
from plugin.tools_dev.shared import (
    BUILD,
    DATA,
    EXCLUDED_REPOS,
    PLATFORMS,
    env_id,
    load_dataset,
    log,
    read_json,
    sh,
    sha256_text,
    uv,
    write_json,
)

EXCLUDE_NEWER = "2026-10-01T00:00:00Z"
NAME = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")
MAX_TRIES = 12


def normalized(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def django_extras(commit: str) -> list[str]:
    """The test requirements Django's own tests/requirements/py3.txt lists at ``commit`` that the recipe allows."""
    url = f"https://raw.githubusercontent.com/django/django/{commit}/tests/requirements/py3.txt"
    request = urllib.request.Request(url, headers={"User-Agent": upstream.USER_AGENT})
    with urllib.request.urlopen(request, timeout=60) as response:
        text = response.read().decode("utf-8")
    found = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        match = NAME.match(line)
        if match and normalized(match.group(1)) in recipes.DJANGO_EXTRAS:
            found.append(line)
    return found


def compile_lock(requirements: list[str], python: str, triple: str, work: Path) -> tuple[bool, str]:
    work.mkdir(parents=True, exist_ok=True)
    source = work / "requirements.in"
    source.write_text("\n".join(requirements) + "\n", encoding="utf-8")
    out = work / "lock.txt"
    out.unlink(missing_ok=True)
    command = [
        uv(), "pip", "compile", str(source), "--python-version", python, "--python-platform", triple, "--only-binary", ":all:",
        "--generate-hashes", "--no-header", "--no-annotate", "--exclude-newer", EXCLUDE_NEWER, "--quiet", "-o", str(out),
    ]  # fmt: skip
    result = sh(command, cwd=work, timeout=600)
    if result.returncode:
        return False, result.stderr + result.stdout
    return True, out.read_text(encoding="utf-8")


def culprit(error: str, optional: list[str]) -> str | None:
    """The optional requirement uv's error blames, or None."""
    names = {normalized(NAME.match(item).group(1)): item for item in optional if NAME.match(item)}
    lowered = error.lower()
    for name, item in names.items():
        if re.search(rf"\b{re.escape(name)}\b", lowered.replace("_", "-")):
            return item
    return None


def drop_project(lock: str, dist: str) -> str:
    """The lock without the project's own pin (a requirement line and its hash lines)."""
    if not dist:
        return lock
    kept: list[str] = []
    skipping = False
    for line in lock.splitlines():
        if line and not line[0].isspace():
            match = NAME.match(line)
            skipping = bool(match) and normalized(match.group(1)) == normalized(dist)
        if not skipping:
            kept.append(line)
    return "\n".join(kept).strip() + "\n"


def build_env(repo: str, version: str, extras: list[str] | None) -> dict:
    recipe = recipes.recipe(repo, version, django_extras=extras)
    if recipe is None:
        return {"ok": False, "reason": "no_recipe", "detail": f"no recipe for {repo} {version}"}
    required = [recipe["resolve_with"]] if recipe["resolve_with"] else []
    optional = list(recipe["requirements"]) if repo == "django/django" else []
    fixed = [] if repo == "django/django" else list(recipe["requirements"])
    dropped: list[str] = []
    work = BUILD / "envs" / env_id(repo, version).replace("/", "__")
    for _ in range(MAX_TRIES):
        locks, failure = {}, None
        for platform, triple in PLATFORMS.items():
            ok, text = compile_lock(required + fixed + optional, recipe["python"], triple, work / platform)
            if not ok:
                failure = (platform, text)
                break
            locks[platform] = drop_project(text, recipe["dist"])
        if failure is None:
            recipe["requirements"] = fixed + optional
            recipe["dropped"] = dropped
            recipe["locks"] = {platform: {"sha256": sha256_text(text), "text": text} for platform, text in locks.items()}
            recipe.pop("resolve_with")
            recipe.pop("dist")
            return {"ok": True, "env": recipe}
        blamed = culprit(failure[1], optional)
        if blamed is None:
            return {"ok": False, "reason": "env_unbuildable", "detail": f"{failure[0]}: {failure[1].strip()[-600:]}"}
        optional.remove(blamed)
        dropped.append(f"{blamed} ({failure[0]})")
    return {"ok": False, "reason": "env_unbuildable", "detail": "too many requirements without wheels"}


def main(argv: list[str]) -> int:
    wanted = set(argv)
    rows = load_dataset()
    pairs: dict[tuple[str, str], str] = {}
    for row in rows:
        if row["repo"] in EXCLUDED_REPOS:
            continue
        pairs.setdefault((row["repo"], row["version"]), row["environment_setup_commit"])
    if wanted:
        pairs = {key: value for key, value in pairs.items() if env_id(*key) in wanted or key[0] in wanted}
    log(f"{len(pairs)} environments")

    def one(item):
        (repo, version), commit = item
        extras = django_extras(commit) if repo == "django/django" else None
        try:
            return env_id(repo, version), build_env(repo, version, extras)
        except Exception as error:  # noqa: BLE001 - recorded per environment
            return env_id(repo, version), {"ok": False, "reason": "error", "detail": str(error)[-600:]}

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = dict(pool.map(one, sorted(pairs.items())))
    report = {key: {k: v for k, v in value.items() if k != "env"} | ({"dropped": value["env"]["dropped"], "python": value["env"]["python"]} if value["ok"] else {}) for key, value in results.items()}
    previous = read_json(DATA / "envs.json", {}) if wanted else {}
    envs = {**previous.get("envs", {}), **{key: value["env"] for key, value in results.items() if value["ok"]}}
    texts = {**previous.get("locks", {})}
    for env in envs.values():
        for platform, lock in env["locks"].items():
            if isinstance(lock, dict):  # a freshly built lock: store its text once, by its sha256
                texts[lock["sha256"]] = lock["text"]
                env["locks"][platform] = lock["sha256"]
    used = {sha for env in envs.values() for sha in env["locks"].values()}
    write_json(DATA / "envs.json", {"envs": envs, "locks": {sha: text for sha, text in texts.items() if sha in used}})
    old_report = read_json(BUILD / "envs.json", {}) if wanted else {}
    write_json(BUILD / "envs.json", {**old_report, **report})
    for key, value in sorted(report.items()):
        log(f"{'OK  ' if value['ok'] else 'FAIL'} {key} {value.get('python', '')} dropped={value.get('dropped', [])} {value.get('detail', '')[:200]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
