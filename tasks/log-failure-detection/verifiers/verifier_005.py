"""Use case 005 of log-failure-detection: each job's final status from the jobs the prompt names and its scheduler.log."""

from jobs import answer, check_answer

JOBS = ["train-recommender", "score-churn", "refresh-features", "publish-model"]  # as the prompt names them
EXPECTED = answer("005", JOBS)


def check(run):
    return check_answer(run, EXPECTED)
