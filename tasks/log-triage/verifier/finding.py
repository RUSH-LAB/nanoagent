"""incident (the triage-log reference) and the triage-log task's own check.

The answer has two parts, judged separately: naming the fault is the diagnosis, and citing the
line that shows it is the working. Citing a line that is not in the log at all is worse than
citing the wrong line of it, and scores lower.
"""

from .checks import lines_problem, result, shortened

CITED_WRONG_LINE = 0.5
CITED_NO_LINE = 0.25


def verify_input(value):
    return result(True, f"{value.case.value} is a case")


def _incident_problem(value, label):
    """What is wrong with a log-and-finding, or None."""
    problem = lines_problem(value.lines, f"{label} log")
    if problem:
        return problem
    if not value.evidence:
        return f"{label} finding cites no line"
    held = {line.strip() for line in value.lines}
    missing = [shortened(line) for line in value.evidence if line.strip() not in held]
    if missing:
        return f"{label} finding cites {missing}, which are not in its own log"
    return None


def verify_output(input_value, output_value, workspace):
    if output_value.case is not input_value.case:
        return result(False, f"the finding is for {output_value.case.value}, not {input_value.case.value}")
    problem = _incident_problem(output_value, "the")
    if problem:
        return result(False, problem)
    return result(
        True, f"{input_value.case.value} is {output_value.fault.value}", cites=len(output_value.evidence)
    )


def verify_task(arguments, output, reference, workspace):
    """triage-log: the named fault and the line cited for it, against a finding never shown."""
    if output.case is not arguments.case:
        return result(False, f"the finding is for {output.case.value}, not {arguments.case.value}")
    if reference.case is not arguments.case:
        return result(False, f"the reference finding is for {reference.case.value}, not {arguments.case.value}")
    cited = output.evidence.strip()
    if not cited:
        return result(False, "the finding must cite the line that shows the fault")
    # The verifier does not take the reference tool's word for it either.
    problem = _incident_problem(reference, "the reference")
    if problem:
        return result(False, problem)
    if output.fault is not reference.fault:
        return result(
            False,
            f"the log shows {reference.fault.value}, not {output.fault.value}",
            score=0.0,
            said=output.fault.value,
            shows=reference.fault.value,
        )
    if cited not in {line.strip() for line in reference.lines}:
        return result(
            False,
            f"{reference.fault.value} is right, but the line cited is not in the log: {shortened(cited)}",
            score=CITED_NO_LINE,
            cited=cited,
        )
    if cited not in {line.strip() for line in reference.evidence}:
        return result(
            False,
            f"{reference.fault.value} is right, but {shortened(cited)} is not what shows it",
            score=CITED_WRONG_LINE,
            cited=cited,
        )
    return result(
        True, f"the log shows {reference.fault.value}, and the line cited shows it", lines=len(reference.lines)
    )
