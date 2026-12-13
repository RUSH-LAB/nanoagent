"""Use case 009 of gapmap-concept-normalize: clinical_lm_export.csv, plurals merged."""

from concepts import check_file, cleaned, exported, synonyms

# Whether the prompt asks for plurals to be merged, and the file it asks for.
EXPECTED = {"concepts.csv": cleaned(exported("009", "clinical_lm_export.csv"), synonyms("009"), True)}


def check(run):
    return check_file(run, EXPECTED)
