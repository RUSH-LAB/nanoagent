"""Use case 002 of gapmap-concept-normalize: included_papers.csv, plurals kept."""

from concepts import check_file, cleaned, exported, synonyms

# Whether the prompt asks for plurals to be merged, and the file it asks for.
EXPECTED = {"paper_concepts.csv": cleaned(exported("002", "included_papers.csv"), synonyms("002"), False)}


def check(run):
    return check_file(run, EXPECTED)
