from translate import answer, check_answer, table_file, trace_file

EXPECTED = answer(4096, 32, 8, table_file("007", "mappings.csv"), trace_file("007", "copy.trace"))


def check(run):
    return check_answer(run, EXPECTED)
