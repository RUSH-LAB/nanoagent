"""pin_agreement, the answer key: a table's raw labels, raters and gaps, the task's rater selection, and the
output the rules give. It refuses invalid data, or a selection of fewer than 2 raters, unsorted, repeated or
naming an unknown rater."""

from __future__ import annotations

from pathlib import Path

from contract import AgreementInput, AgreementOutput, GapResult, Kappa, LabelTotal, PinOutput
from plugin.datasets import gap_list, load
from plugin.rules import agreement, selection_problem


def pin_agreement(given: AgreementInput, workspace: Path) -> PinOutput:
    """The workspace is unused: the data is bundled, and the tool writes nothing."""
    labels, raters, gaps = load(given.dataset)
    problem = selection_problem(raters, given.raters)
    if problem:
        raise ValueError(problem)
    found = agreement(labels, gaps, given.raters)
    expected = AgreementOutput(
        dataset=given.dataset,
        raters=list(given.raters),
        complete_gaps=found["complete_gaps"],
        label_totals=[LabelTotal(**total) for total in found["label_totals"]],
        kappa=Kappa(**found["kappa"]) if found["kappa"] else None,
        gaps=[GapResult(**gap) for gap in found["gaps"]],
    )
    return PinOutput(
        dataset=given.dataset,
        raters=list(given.raters),
        labels=list(labels),
        table_raters=list(raters),
        gaps=gap_list(gaps),
        expected=expected,
    )
