"""Use case 004 of kw118-page-translate: each access's translation or fault."""

from translate import answer, check_answer, table_file, trace_file

# The page size, virtual pages and frames the prompt states, and its files.
EXPECTED = answer(256, 64, 16, table_file("004", "page_table.csv"), trace_file("004", "accesses.trace"))


def check(run):
    return check_answer(run, EXPECTED)
