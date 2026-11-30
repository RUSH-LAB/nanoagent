"""The next-release task: the level the commits need, the raised version, and the changelog groups."""

from contract import Change, Level

from .checks import LEVELS, change_of, parse, raised, result, version, version_problem

NEEDS = {Change.BREAKING: Level.MAJOR, Change.FEATURE: Level.MINOR, Change.FIX: Level.PATCH}


def expected(arguments):
    numbers = version(arguments.current_version)
    groups = {Change.BREAKING: [], Change.FEATURE: [], Change.FIX: []}
    level = Level.NONE
    for message in arguments.commits:
        parsed = parse(message)
        change = change_of(parsed)
        if change in groups:
            groups[change].append(parsed[3])
            need = NEEDS[change]
            if need is Level.MAJOR and numbers[0] == 0:
                need = Level.MINOR
            level = max(level, need, key=LEVELS.index)
    return level, raised(numbers, level), groups[Change.BREAKING], groups[Change.FEATURE], groups[Change.FIX]


def verify_task(arguments, output, reference, workspace):
    problem = version_problem(arguments.current_version)
    if problem:
        return result(False, f"the request is not valid: {problem}")
    level, next_version, breaking, features, fixes = expected(arguments)
    if output.level is not level:
        return result(False, f"the commits need a {level.value} release, not {output.level.value}", expected=level)
    if output.next_version != next_version:
        return result(False, f"the next version is {next_version}, not {output.next_version}", expected=next_version)
    for name, want, got in (("breaking", breaking, output.breaking), ("features", features, output.features), ("fixes", fixes, output.fixes)):
        if got != want:
            return result(False, f"{name} should list {want}", expected=want, got=got)
    return result(True, f"{arguments.current_version} -> {next_version} ({level.value})", level=level)
