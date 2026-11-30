from .checks import catalog_problem, result


def verify_input(value):
    problem = catalog_problem(value.courses)
    return result(False, problem) if problem else result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    done = input_value.done
    want = [c.code for c in input_value.courses if c.code not in done and all(p in done for p in c.prereqs)]
    if output_value.ready != want:
        return result(False, "the ready courses differ from the catalog's", expected=want)
    return result(True, f"{len(want)} ready courses", ready=len(want))
