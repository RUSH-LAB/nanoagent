"""The three NanoAgent verifier entrypoints operate on contract instances."""

from .checks import check_analysis, check_component, read_graph, verdict


def verify_input(tool, value):
    if tool not in {"inspect_component", "analyze_dependencies"}:
        return verdict(False, "unknown tool")
    if value is None:
        return verdict(False, "input is required")
    try:
        names, _ = read_graph(value.graph if tool == "inspect_component" else value)
        if tool == "inspect_component" and value.component not in names:
            return verdict(False, "inspected component must be declared")
    except ValueError as error:
        return verdict(False, str(error))
    return verdict(True, "input is valid")


def verify_output(tool, input_value, output_value, workspace):
    checked = verify_input(tool, input_value)
    if not checked["valid"]:
        return checked
    if tool == "inspect_component":
        return check_component(input_value, output_value)
    return check_analysis(input_value, output_value)


def verify_task(task, arguments, output, reference, workspace):
    if task not in {"plan-installation", "analyze-dependencies"}:
        return verdict(False, "unknown task")
    return check_analysis(arguments, output)
