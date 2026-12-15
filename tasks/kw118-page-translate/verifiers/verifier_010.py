from translate import answer, check_answer, entry, trace_file

ENTRIES = [entry(0, True, 1023, False), entry(1048575, True, 0, True)]
EXPECTED = answer(4096, 1048576, 1024, ENTRIES, trace_file("010", "stack.trace"))


def check(run):
    return check_answer(run, EXPECTED)
