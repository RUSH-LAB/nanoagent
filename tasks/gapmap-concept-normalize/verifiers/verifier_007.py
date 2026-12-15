"""Use case 007 of gapmap-concept-normalize: urban_sensing_export.csv, plurals merged."""

from concepts import check_file, cleaned, exported, synonyms

# Whether the prompt asks for plurals to be merged, and the file it asks for.
EXPECTED = {"urban_concepts.csv": cleaned(exported("007", "urban_sensing_export.csv"), synonyms("007"), True)}


def check(run):
    return check_file(run, EXPECTED)
