"""Validate truth assignments or independently replay complete refutation certificates."""

from contract import Validity

from .formulas import circuit, evaluate, read_argument, require
from .proofs import assignment, check_refutation


def verdict(valid, message, **details):
    return {"valid": valid, "score": 1.0 if valid else 0.0, "message": message, "details": details}


def verify_input(tool, value):
    if tool != "evaluate_argument":
        return verdict(False, "unknown tool")
    try:
        read_argument(value)
    except ValueError as error:
        return verdict(False, str(error))
    return verdict(True, "argument is well-formed within classical propositional logic")


def check_result(given, made):
    if made is None:
        return verdict(False, "missing argument result")
    try:
        names, programs = read_argument(given)
        require(made.argument == given, "returned formalization differs from the supplied argument")
        baseline, counterexample_query = circuit(names, programs)
        if made.premises_consistent:
            require(not made.inconsistency_certificate, "a consistent argument cannot include an inconsistency proof")
            model = assignment(made.consistency_witness, names)
            require(
                all(evaluate(formula, model) for formula in programs[:-1]), "consistency witness falsifies a premise"
            )
        else:
            require(not made.consistency_witness, "inconsistent premises cannot have a consistency witness")
            check_refutation(baseline, made.inconsistency_certificate, len(names))
        if made.validity == Validity.INVALID:
            require(
                made.premises_consistent and not made.validity_certificate,
                "invalidity requires consistent premises and a counterexample",
            )
            model = assignment(made.counterexample, names)
            require(all(evaluate(formula, model) for formula in programs[:-1]), "counterexample falsifies a premise")
            require(not evaluate(programs[-1], model), "counterexample does not falsify the conclusion")
        else:
            require(not made.counterexample, "valid arguments cannot include counterexamples")
            check_refutation(counterexample_query, made.validity_certificate, len(names))
    except (ValueError, KeyError, IndexError) as error:
        return verdict(False, str(error))
    return verdict(
        True,
        "validity and consistency are supported by checked witnesses or refutations",
        validity=made.validity.value,
        premises_consistent=made.premises_consistent,
        validity_proof_nodes=len(made.validity_certificate),
        inconsistency_proof_nodes=len(made.inconsistency_certificate),
    )


def verify_output(tool, input_value, output_value, workspace):
    return check_result(input_value, output_value) if tool == "evaluate_argument" else verdict(False, "unknown tool")


def verify_task(task, arguments, output, reference, workspace):
    return check_result(arguments, output) if task == "argument-validity" else verdict(False, "unknown task")
