"""Use case 002 of kw118-page-translate: each access's translation or fault."""

from translate import answer, check_answer, table_file, trace_file

# The page size, virtual pages and frames the prompt states, and its files.
EXPECTED = answer(4096, 16, 8, table_file("002", "page_table.csv"), trace_file("002", "trace.txt"))


def check(run):
    return check_answer(run, EXPECTED)
