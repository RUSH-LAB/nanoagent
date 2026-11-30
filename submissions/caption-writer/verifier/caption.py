"""find_caption, the task's reference, and the task itself: the agent's caption, read against both pictures."""

from .checks import failing, pictures_problem, read_caption, result, verify_pictures


def verify_input(value):
    return verify_pictures(value)


def _works(pictures, caption):
    read, problem = read_caption(caption)
    return problem is None and not failing(pictures.first, read) and bool(failing(pictures.second, read))


def verify_output(input_value, output_value, workspace):
    problem = pictures_problem(input_value)
    if problem:
        return result(False, f"the pictures are unusable: {problem}")
    if not _works(input_value, output_value.caption):
        return result(False, "the caption does not tell the pictures apart", caption=output_value.caption)
    return result(True, "the caption tells the pictures apart", caption=output_value.caption)


def verify_task(arguments, output, reference, workspace):
    problem = pictures_problem(arguments)
    if problem:
        return result(False, f"the pictures are unusable: {problem}")
    if reference is None:
        return result(False, "there is no pinned caption to check against")
    if not _works(arguments, reference.caption):
        return result(False, "the pinned caption does not tell the pictures apart", reference=reference.caption)
    given, one_answer = output.caption, reference.caption
    read, problem = read_caption(given)
    if problem:
        return result(False, problem, given=given, one_answer=one_answer)
    on_first, on_second = failing(arguments.first, read), failing(arguments.second, read)
    if on_first:
        return result(
            False,
            "the caption is not true of the first picture",
            given=given,
            one_answer=one_answer,
            fails_on_first=on_first,
        )
    if not on_second:
        return result(
            False,
            "the caption is also true of the second picture, so it does not tell them apart",
            given=given,
            one_answer=one_answer,
        )
    return result(
        True,
        "the caption is true of the first picture and false of the second",
        given=given,
        one_answer=one_answer,
        fails_on_second=on_second,
    )
