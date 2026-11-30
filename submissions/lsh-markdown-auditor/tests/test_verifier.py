from pathlib import Path

import pytest
from slimconfig import build_output, plain_output

import verifier
from contract import TASKS, TOOLS, AuditInput, Task, Tool
from plugin import audit_markdown, reference_audit

DOC = "# Title\n\n```python\nx = 1\n```\n\n## Next\n\n```python\ndef f(:\n```\n"
ARGS = {"markdown": DOC}


def made(markdown=DOC):
    given = AuditInput(markdown=markdown)
    return plain_output(audit_markdown(given, Path("."))), plain_output(reference_audit(given, Path(".")))


def verify_input(tool, value):
    return verifier.verify_input(tool, build_output(value, TOOLS[Tool(tool)][0]))


def verify_output(tool, arguments, output):
    given, produced = TOOLS[Tool(tool)]
    return verifier.verify_output(tool, build_output(arguments, given), build_output(output, produced), ".")


def verify_task(arguments, output, reference):
    given, produced = TASKS[Task.AUDIT_EXPLANATION]
    return verifier.verify_task(
        "audit-explanation",
        build_output(arguments, given),
        build_output(output, produced),
        None if reference is None else build_output(reference, produced),
        ".",
    )


def test_accepts_the_correct_audit():
    answer, reference = made()
    assert verify_task(ARGS, answer, reference)["valid"] is True
    assert verify_output("audit_markdown", ARGS, answer)["valid"] is True
    assert verify_output("reference_audit", ARGS, reference)["valid"] is True


def test_accepts_a_document_without_blocks_or_headings():
    arguments = {"markdown": "just prose"}
    answer, reference = made("just prose")
    assert answer["blocks"] == [] and answer["headings"] == []
    assert verify_task(arguments, answer, reference)["valid"] is True


def test_accepts_an_unterminated_block():
    arguments = {"markdown": "```python\nx = 1"}
    answer, reference = made("```python\nx = 1")
    assert answer["blocks"][0]["closed"] is False
    assert verify_task(arguments, answer, reference)["valid"] is True


def test_refuses_a_dropped_block():
    answer, reference = made()
    answer["blocks"].pop()
    verdict = verify_task(ARGS, answer, reference)
    assert verdict["valid"] is False and "Python blocks" in verdict["message"]


def test_refuses_an_invented_or_altered_block():
    answer, reference = made()
    answer["blocks"].append(dict(answer["blocks"][0], index=2, line=99))
    assert verify_task(ARGS, answer, reference)["valid"] is False
    altered, _ = made()
    altered["blocks"][1]["code"] = "def f():\n    pass"
    assert verify_task(ARGS, altered, reference)["valid"] is False


def test_refuses_a_wrong_validity_flag_that_stays_consistent():
    answer, reference = made()
    answer["blocks"][1] |= {"valid": True, "error": ""}
    answer["all_valid"] = True
    verdict = verify_task(ARGS, answer, reference)
    assert verdict["valid"] is False and verdict["details"]["blocks"] == [1]
    assert verify_output("audit_markdown", ARGS, answer)["valid"] is True


def test_refuses_a_flag_without_matching_error():
    answer, reference = made()
    answer["blocks"][1]["error"] = ""
    assert verify_task(ARGS, answer, reference)["valid"] is False
    answer, _ = made()
    answer["blocks"][0]["error"] = "oops"
    assert verify_task(ARGS, answer, reference)["valid"] is False


def test_refuses_wrong_headings():
    answer, reference = made()
    answer["headings"][0]["level"] = 2
    assert verify_task(ARGS, answer, reference)["valid"] is False
    answer, _ = made()
    answer["headings"].pop()
    assert verify_task(ARGS, answer, reference)["valid"] is False
    answer, _ = made()
    answer["headings"][1]["line"] += 1
    assert verify_task(ARGS, answer, reference)["valid"] is False


def test_refuses_a_wrong_all_valid():
    answer, reference = made()
    assert verify_task(ARGS, answer | {"all_valid": True}, reference)["valid"] is False


def test_refuses_a_missing_reference():
    answer, _ = made()
    assert verify_task(ARGS, answer, None)["valid"] is False


def test_checks_what_the_types_cannot_say():
    assert verify_input("audit_markdown", {"markdown": "# x"})["valid"] is True
    assert verify_input("audit_markdown", {"markdown": "  \n\n"})["valid"] is False
    assert verify_input("reference_audit", {"markdown": "x" * 200_001})["valid"] is False


@pytest.mark.parametrize("markdown", ["", "   "])
def test_refuses_a_blank_document_in_a_task(markdown):
    answer, reference = made()
    assert verify_task({"markdown": markdown}, answer, reference)["valid"] is False
