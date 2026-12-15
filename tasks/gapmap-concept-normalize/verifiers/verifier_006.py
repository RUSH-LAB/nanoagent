"""Use case 006 of gapmap-concept-normalize: graph_survey_export.csv, plurals kept."""

from concepts import check_file, cleaned, exported, synonyms

# Whether the prompt asks for plurals to be merged, and the file it asks for.
EXPECTED = {"concepts_graph.csv": cleaned(exported("006", "graph_survey_export.csv"), synonyms("006"), False)}


def check(run):
    return check_file(run, EXPECTED)
