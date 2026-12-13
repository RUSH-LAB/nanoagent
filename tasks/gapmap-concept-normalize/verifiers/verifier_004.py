"""Use case 004 of gapmap-concept-normalize: export_week14.csv, plurals merged."""

from concepts import check_file, cleaned, exported, synonyms

# Whether the prompt asks for plurals to be merged, and the file it asks for.
EXPECTED = {"concepts_week14.csv": cleaned(exported("004", "export_week14.csv"), synonyms("004"), True)}


def check(run):
    return check_file(run, EXPECTED)
