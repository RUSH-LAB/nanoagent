"""Use case 010 of gapmap-concept-normalize: q3_export.csv, plurals merged."""

from concepts import check_file, cleaned, exported, synonyms

# Whether the prompt asks for plurals to be merged, and the file it asks for.
EXPECTED = {"q3_concepts.csv": cleaned(exported("010", "q3_export.csv"), synonyms("010"), True)}


def check(run):
    return check_file(run, EXPECTED)
