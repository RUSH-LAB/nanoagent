from dataclasses import replace

from contract import Case, CaseInput
from plugin.read_case import read_case
from verifier.rules import expected


def test_exact_release_timestamp_is_eligible(tmp_path):
    data = read_case(CaseInput(Case.STANDARD), tmp_path)
    row = data.releases[5]
    assert expected(replace(data, releases=[row]))["rows"][0]["value"] == 0


def test_later_revision_and_future_period_are_ineligible(tmp_path):
    data = read_case(CaseInput(Case.STANDARD), tmp_path)
    assert expected(replace(data, releases=[data.releases[1], data.releases[6]])) == {"rows": []}


def test_identifier_breaks_exact_revision_tie(tmp_path):
    data = read_case(CaseInput(Case.STANDARD), tmp_path)
    first = data.releases[0]
    second = replace(first, id="ZZ", value=77)
    assert expected(replace(data, releases=[first, second]))["rows"][0]["observation_id"] == "ZZ"
