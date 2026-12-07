"""Just enough of slimconfig for the student's generator to import (the generator never builds outputs through it)."""


class Output:
    pass


def plain_output(value):
    return value


def build_output(value, kind):
    return value
