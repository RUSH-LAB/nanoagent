"""list_snippets, and the list-snippets task: the snippets are the bundled briefing, sized, with a receipt."""

from pathlib import Path

from . import rules
from .checks import plain, read_json, result

RECEIPT_KEYS = ("briefing", "briefing_sha256", "snippets", "written_at")
SNIPPET_KEYS = ("id", "importance", "text", "tokens")


def receipt_path(workspace, briefing):
    return Path(workspace) / rules.RECEIPTS / f"{briefing}.json"


def receipt_problem(receipt, briefing):
    """What is wrong with ``receipt`` as list_snippets's record of reading ``briefing``, or None."""
    if not isinstance(receipt, dict) or sorted(receipt) != sorted(RECEIPT_KEYS):
        return "the receipt does not hold exactly briefing, briefing_sha256, snippets and written_at"
    if receipt["briefing"] != briefing:
        return f"the receipt is for {receipt['briefing']!r}"
    problem = rules.stamp_problem(receipt["written_at"])
    if problem:
        return f"the receipt's written_at is not a UTC time: {problem}"
    snippets = receipt["snippets"]
    if not isinstance(snippets, list) or not all(
        isinstance(snippet, dict)
        and tuple(sorted(snippet)) == SNIPPET_KEYS
        and isinstance(snippet["id"], str)
        and isinstance(snippet["text"], str)
        and all(isinstance(snippet[key], int) and not isinstance(snippet[key], bool) for key in ("importance", "tokens"))
        for snippet in snippets
    ):
        return "the receipt's snippets are not records of id, importance, tokens and text"
    problem = rules.briefing_problem(briefing, snippets)
    if problem:
        return f"the receipt's snippets are not the bundled {briefing}: {problem}"
    if receipt["briefing_sha256"] != rules.sha256(snippets):
        return "the receipt's snippets do not match their own sha256"
    return None


def read_receipt(workspace, briefing):
    """``(receipt, problem)``: the receipt list_snippets wrote for the briefing, or why there is none."""
    path = receipt_path(workspace, briefing)
    receipt = read_json(path)
    if receipt is None:
        return None, f"no readable receipt at {rules.RECEIPTS}/{path.name}: list_snippets was not called for this briefing"
    problem = receipt_problem(receipt, briefing)
    if problem:
        return None, f"the receipt {rules.RECEIPTS}/{path.name} was altered after list_snippets: {problem}"
    return receipt, None


def output_problem(given, made, workspace):
    if made["briefing"] != given["briefing"]:
        return f"the snippets are for {made['briefing']!r}, not the requested {given['briefing']!r}"
    receipt, problem = read_receipt(workspace, given["briefing"])
    if problem:
        return problem
    if made["briefing_sha256"] != receipt["briefing_sha256"] or made["snippets"] != receipt["snippets"]:
        return "the snippets listed are not the receipt's"
    return None


def verify_input(value):
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    problem = output_problem(plain(input_value), plain(output_value), workspace)
    if problem:
        return result(False, problem)
    return result(True, "the snippets are the bundled briefing", snippets=len(output_value.snippets))


def verify_task(arguments, output, reference, workspace):
    problem = output_problem(plain(arguments), plain(output), workspace)
    if problem:
        return result(False, problem)
    return result(True, f"the {len(output.snippets)} snippets of {output.briefing.value} are listed, unchanged", snippets=len(output.snippets))
