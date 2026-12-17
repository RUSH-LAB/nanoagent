"""Use case 002 of tc82-transcript-normalizer: the Memphis barbershop: two field transcripts with damaged lines and a Zoom call with a damaged cue."""

from timeline import check_merged, expected

EXPECTED = expected("002")


def check(run):
    return check_merged(run, EXPECTED, "002")
