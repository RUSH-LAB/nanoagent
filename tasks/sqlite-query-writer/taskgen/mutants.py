"""Checks that each plausible mistake changes at least one case's answer (the rows the query returns).

    cd tasks/sqlite-query-writer/verifiers && python3 ../taskgen/mutants.py
"""

import importlib
import sys

sys.path.insert(0, ".")
import queries  # noqa: E402

CASES = ["001", "002", "003", "004", "005"]
V = {n: importlib.import_module(f"verifier_{n}") for n in CASES}


def edited(**changes):
    """A mutant: the spec with each named filter's operator or the other keys replaced."""
    def make(spec):
        spec = {**spec, "filters": [dict(f) for f in spec["filters"]]}
        for f in spec["filters"]:
            if (f["column"], f["operator"]) in changes.get("operators", {}):
                f["operator"] = changes["operators"][(f["column"], f["operator"])]
                if f["operator"] == "=" and f["value"] is None:
                    f["value"] = ""
        for key in ("limit", "distinct"):
            if key in changes:
                spec[key] = changes[key](spec[key])
        return spec
    return make


def differs(n, spec=None, sql=None):
    sql = sql or queries.expected(spec)[0]
    got, right = queries.rows(n, sql), queries.rows(n, V[n].EXPECTED[0])
    if not V[n].SPEC["order_by"]:
        got, right = sorted(got, key=repr), sorted(right, key=repr)
    return got != right


MUTANTS = {
    "at least read as more than": edited(operators={("price", ">="): ">", ("published_year", ">="): ">"}),
    "fewer than read as at most": edited(operators={("stock", "<"): "<="}),
    "no email read as an empty one": edited(operators={("email", "IS NULL"): "="}),
    "the limit left out": edited(limit=lambda limit: None),
    "duplicates kept": edited(distinct=lambda distinct: False),
}
failed = False
for name, make in MUTANTS.items():
    wrong = [n for n in CASES if differs(n, spec=make(V[n].SPEC))]
    print(f"{name}: changes {wrong or 'NOTHING'}")
    failed |= not wrong
case_sensitive = {n: V[n].EXPECTED[0].replace('"title" LIKE \'%Guide%\'', "instr(\"title\", 'Guide') > 0") for n in CASES}
wrong = [n for n in CASES if case_sensitive[n] != V[n].EXPECTED[0] and differs(n, sql=case_sensitive[n])]
print(f"guide matched case-sensitively: changes {wrong or 'NOTHING'}")
failed |= not wrong
null_country = {n: V[n].EXPECTED[0].replace("\"country\" != 'USA'", "\"country\" IS NOT 'USA'") for n in CASES}
wrong = [n for n in CASES if null_country[n] != V[n].EXPECTED[0] and differs(n, sql=null_country[n])]
print(f"an unknown country counted as outside the USA: changes {wrong or 'NOTHING'}")
failed |= not wrong
raise SystemExit(failed)
