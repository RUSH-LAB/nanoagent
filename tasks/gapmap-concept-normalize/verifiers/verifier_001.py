"""Use case 001 of gapmap-concept-normalize: screening_export.csv, plurals merged."""

from concepts import check_file, cleaned, exported, synonyms

# Whether the prompt asks for plurals to be merged, and the file it asks for.
EXPECTED = {"concepts.csv": cleaned(exported("001", "screening_export.csv"), synonyms("001"), True)}


def check(run):
    return check_file(run, EXPECTED)
