from .checks import change_of, parse, result


def verify_input(value):
    # Any text is a commit message; one that does not parse is simply not conventional.
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    parsed = parse(input_value.message)
    if parsed is None:
        want = (False, None, None, False, None)
    else:
        kind, scope, breaking, description = parsed
        want = (True, kind, scope, breaking, description)
    want = (*want, change_of(parsed))
    got = (
        output_value.conventional,
        output_value.commit_type,
        output_value.scope,
        output_value.breaking,
        output_value.description,
        output_value.change,
    )
    if got != want:
        return result(False, "the parse differs from the conventional commit rules", expected=list(want))
    return result(True, f"a {want[5].value} commit", change=want[5])
