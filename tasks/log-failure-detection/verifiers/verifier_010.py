"""Use case 010 of log-failure-detection: each job's final status from the jobs the prompt names and its scheduler.log."""

from jobs import answer, check_answer

JOBS = ['index-articles', 'index-articles-archive', 'transcode-clips', 'transcode-clips-hd', 'build-homepage', 'build-homepage-nordic', 'send-newsletter', 'resize-images', 'sync-subscribers', 'export-ad-stats', 'purge-cdn-cache', 'backup-media-store']  # as the prompt names them
EXPECTED = answer("010", JOBS)


def check(run):
    return check_answer(run, EXPECTED)
