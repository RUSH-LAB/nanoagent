from .checks import result


def verify_input(value):
    return result(True, "input is valid")


def verify_output(input_value, output_value, workspace):
    out = output_value
    if out.dataset != input_value.dataset:
        return result(False, f"output describes {out.dataset.value}, not {input_value.dataset.value}")
    years = [row.year for row in out.papers_per_year]
    if years != list(range(out.first_year, out.last_year + 1)):
        return result(False, "papers_per_year must list every year from first_year to last_year once, in order")
    if any(row.papers < 0 for row in out.papers_per_year) or sum(row.papers for row in out.papers_per_year) != out.papers:
        return result(False, "the papers per year must be at least 0 and add up to papers")
    if out.papers_per_year[0].papers < 1 or out.papers_per_year[-1].papers < 1:
        return result(False, "first_year and last_year must each hold a paper")
    if out.concepts < 2:
        return result(False, "a corpus needs at least 2 concepts to hold a pair")
    return result(True, "the corpus is described", first_year=out.first_year, last_year=out.last_year)
