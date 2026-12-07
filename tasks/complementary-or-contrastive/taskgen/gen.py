"""Writes complementary-or-contrastive's problem-set files from the student's frozen datasets, prints the inline word
lists for the cases that paste them, and checks in code that plausible mistakes change some case's answer.
Run from the worktree with python3."""

import importlib
import json
import sys
from pathlib import Path

TASK = Path.cwd() / "tasks/complementary-or-contrastive"
sys.path.insert(0, str(TASK / "verifiers"))

import phonology  # noqa: E402
import rules  # noqa: E402

DATA = {e["dataset_id"]: e for e in json.loads((Path.cwd() / "submissions/complementary-or-contrastive/src/plugin/data/datasets.json").read_text(encoding="utf-8"))}


def numbered(entry, first=1):
    rows = []
    n = first
    for word in entry["words"]:
        rows.append(f"{n:>3}. {word['form']:<16}'{word['gloss']}'")
        n += 1
    return rows, n


def blank_rows(entry, first):
    return [f"{n:>3}. {blank['form']:<16}'{blank['gloss']}'" for n, blank in enumerate(entry["blanks"], first)]


def problem(title, language, entry, a, b):
    words, n = numbered(entry)
    return [
        title,
        "",
        f"The following data are from {language}, a hypothetical language. Transcriptions are in IPA.",
        "",
        *words,
        "",
        f"(a) Are [{a}] and [{b}] in contrastive or complementary distribution in {language}? If they are contrastive,",
        "give a minimal pair that shows it. If they are in complementary distribution, state the environment in",
        "which each one occurs.",
        "",
        f"(b) If they are in complementary distribution, fill in the blank in each word below with [{a}] or [{b}].",
        "",
        *blank_rows(entry, n),
        "",
    ]


def write():
    folder = TASK / "use-cases/files"
    (folder / "002").mkdir(parents=True, exist_ok=True)
    (folder / "002/LING 210 PS4 problem 3.txt").write_text(
        "\n".join(["LING 210 Introduction to Phonology", "Problem Set 4, due Friday", ""] + problem("Problem 3: Pirenta", "Pirenta", DATA["lang-03"], "r", "d")),
        encoding="utf-8",
    )
    (folder / "003").mkdir(parents=True, exist_ok=True)
    (folder / "003/phonology_hw6.txt").write_text("\n".join(problem("Homework 6: Sukawi", "Sukawi", DATA["lang-06"], "s", "ʃ")), encoding="utf-8")
    (folder / "005").mkdir(parents=True, exist_ok=True)
    (folder / "005/ps5.txt").write_text(
        "\n".join(
            ["Ling 101, Problem Set 5", "Answer both problems. Show your reasoning.", ""]
            + problem("Problem 1: Tenhol", "Tenhol", DATA["lang-16"], "i", "e")
            + problem("Problem 2: Marequi", "Marequi", DATA["lang-20"], "s", "h")
        ),
        encoding="utf-8",
    )


def inline(entry):
    words = ", ".join(f"{w['form']} '{w['gloss']}'" for w in entry["words"])
    blanks = ", ".join(f"{w['form']} '{w['gloss']}'" for w in entry["blanks"])
    return words, blanks


# ---- mistakes ----------------------------------------------------------------------------------------------------
def predict_naive(shown, blanks, a, b, environment):
    """Fill each blank by one environment's contexts alone, whether or not that rule fits every shown word."""
    lines = ["Distribution: complementary"]
    for special, elsewhere in ((a, b), (b, a)):
        found = rules.occurrences(shown, special, elsewhere)
        inside = {rules.context(environment, f, i) for _, f, i in found if f[i] == special}
        outside = {rules.context(environment, f, i) for _, f, i in found if f[i] == elsewhere}
        if inside and not inside & outside:
            break
    for form in blanks:
        key = rules.context(environment, rules.filled(form, elsewhere), form.index("_"))
        lines.append(rules.filled(form, special if key in inside else elsewhere))
    return lines


CASES = {"001": ("ʃ", "s"), "002": ("r", "d"), "003": ("s", "ʃ"), "004": ("e", "i"), "005": ("s", "h")}


def report():
    right = {}
    for case in CASES:
        module = importlib.import_module(f"verifier_{case}")
        right[case] = module.EXPECTED
        print(case, *module.EXPECTED, sep="\n  ")
    inputs = {case: importlib.import_module(f"verifier_{case}").WORDS for case in CASES}
    mistakes = {}
    for environment in rules.Environment:
        mistakes[f"only the {environment.value} context"] = lambda s, bl, a, b, e=environment: predict_naive(s, bl, a, b, e)
    original = rules.syllable_final

    def with_onsets(s, bl, a, b):
        rules.syllable_final = lambda form: [
            i == len(form) - 1 or (form[i] in rules.VOWELS and any(c in rules.VOWELS for c in form[i + 1 :])) for i in range(len(form))
        ]
        try:
            return phonology.solve(s, bl, a, b)[0]
        except ValueError as error:
            return [str(error)]
        finally:
            rules.syllable_final = original

    mistakes["every consonant cluster starts the next syllable"] = with_onsets
    failed = []
    for name, mistake in mistakes.items():
        changed = [case for case, (a, b) in CASES.items() if mistake(*inputs[case], a, b) != right[case]]
        print(f"{name}: changes {changed}")
        failed += [] if changed else [name]
    assert not failed, failed


if __name__ == "__main__":
    write()
    if sys.argv[1:] == ["inline"]:
        for dataset in ("lang-07", "lang-10"):
            print(dataset, *inline(DATA[dataset]), sep="\n")
    else:
        report()
