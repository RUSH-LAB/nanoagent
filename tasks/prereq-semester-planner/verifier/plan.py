from .checks import cap_problem, catalog_problem, first_problem, report, result


def verify_input(value):
    problem = first_problem(catalog_problem(value.courses), cap_problem(value.max_credits))
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    credits, problems = report(input_value.courses, input_value.max_credits, input_value.semesters)
    want = {"credits": credits, **problems, "valid": not any(problems.values())}
    got = {
        "credits": output_value.credits,
        "unknown": output_value.unknown,
        "repeated": output_value.repeated,
        "missing": output_value.missing,
        "early": output_value.early,
        "over_cap": output_value.over_cap,
        "empty": output_value.empty,
        "valid": output_value.valid,
    }
    wrong = [name for name in want if got[name] != want[name]]
    if wrong:
        return result(False, f"the check is wrong in {', '.join(wrong)}", expected={name: want[name] for name in wrong})
    return result(True, "the plan is valid" if want["valid"] else "the plan's problems are reported")
