def total(numbers):
    return sum(x for x in numbers if x > 0)


def sum_nested(rows):
    return sum(total(row) for row in rows)
