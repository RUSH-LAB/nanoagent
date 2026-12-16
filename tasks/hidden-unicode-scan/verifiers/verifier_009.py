"""Use case 009 of hidden-unicode-scan: bidi overrides/isolates, mid-file BOM, and word joiner in YAML."""

from hidden import answer, check_answer

NAME = "deploy_config.yaml"
EXPECTED = answer("009", NAME)


def check(run):
    return check_answer(run, "009", NAME)
