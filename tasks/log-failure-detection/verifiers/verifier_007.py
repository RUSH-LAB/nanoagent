"""Use case 007 of log-failure-detection: each job's status at the moment the prompt gives, from its scheduler.log."""

from datetime import datetime, timedelta, timezone

from jobs import answer_lines, check_answer, read

JOBS = ['load-claims', 'match-policies', 'score-fraud', 'export-regulator-file', 'snapshot-claims-db', 'send-claim-letters']  # as the prompt names them
MOMENT = datetime(2026, 1, 20, 21, 40, tzinfo=timezone(timedelta(hours=-6)))  # 9:40pm in Chicago, where winter time is UTC-6
EXPECTED = answer_lines(JOBS, [event for event in read("007") if event.timestamp <= MOMENT])


def check(run):
    return check_answer(run, EXPECTED)
