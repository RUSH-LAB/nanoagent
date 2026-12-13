"""Use case 008 of gapmap-concept-normalize: scraped_keywords.csv, plurals merged."""

from concepts import check_file, cleaned, exported, synonyms

# Whether the prompt asks for plurals to be merged, and the file it asks for.
EXPECTED = {"scraped_concepts.csv": cleaned(exported("008", "scraped_keywords.csv"), synonyms("008"), True)}


def check(run):
    return check_file(run, EXPECTED)
