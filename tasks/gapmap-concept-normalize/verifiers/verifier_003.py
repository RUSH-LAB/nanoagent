"""Use case 003 of gapmap-concept-normalize: batch3_export.csv, plurals merged."""

from concepts import check_file, cleaned, exported, synonyms

# Whether the prompt asks for plurals to be merged, and the file it asks for.
EXPECTED = {"concepts.csv": cleaned(exported("003", "batch3_export.csv"), synonyms("003"), True)}


def check(run):
    return check_file(run, EXPECTED)
