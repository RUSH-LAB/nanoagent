"""Use case 008 of dependency-ordering: only the jobs inside a deployment workflow that the pipeline calls for staging and for production."""

from workflows import check_order, expected

EXPECTED = expected("008", "pipeline.yml", inside_calls=True)


def check(run):
    return check_order(run, "008", "pipeline.yml", inside_calls=True)
