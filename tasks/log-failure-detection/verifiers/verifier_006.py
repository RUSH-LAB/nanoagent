"""Use case 006 of log-failure-detection: each job's final status and number of tries from two exports of one log that overlap."""

from jobs import answer_lines, check_answer, read

JOBS = ['pull-supplier-feeds', 'sync-store-stock', 'recalc-prices', 'publish-price-tags', 'send-reorder-emails', 'archive-receipts']  # as the prompt names them
EVENTS = {*read("006", "scheduler-0000-0230.log"), *read("006", "scheduler-0200-0500.log")}  # an event in both is one
EXPECTED = answer_lines(JOBS, EVENTS, tries=True)


def check(run):
    return check_answer(run, EXPECTED)
