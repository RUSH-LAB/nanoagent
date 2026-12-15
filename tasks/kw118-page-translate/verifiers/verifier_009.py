from translate import answer, check_answer, table_file, trace_file

EXPECTED = answer(256, 16, 4, table_file("009", "snapshot.csv"), trace_file("009", "retry.trace"))


def check(run):
    return check_answer(run, EXPECTED)
