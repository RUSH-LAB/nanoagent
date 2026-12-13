"""Use case 008 of log-failure-detection: each job's final status from one log per machine, one of whose clocks was wrong."""

from datetime import timedelta

from jobs import answer_lines, check_answer, merge

JOBS = ['fetch-radar-scenes', 'align-scenes', 'mosaic-tiles', 'detect-flood-edges', 'publish-map-layers', 'mail-field-teams']  # as the prompt names them
RIGHT, FAST = timedelta(0), timedelta(minutes=-11)  # the prompt: worker-b's clock was 11 minutes too fast
CLOCKS = {"scheduler.log": RIGHT, "worker-a.log": RIGHT, "worker-b.log": FAST, "worker-c.log": RIGHT}
EXPECTED = answer_lines(JOBS, merge("008", CLOCKS))


def check(run):
    return check_answer(run, EXPECTED)
