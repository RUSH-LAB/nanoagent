"""Use case 005 of concept-cooccurrence-query: eight papers of a reading group, told in the prompt."""

from cooccur import answer, check_answer

# Each paper's concepts and the threshold, as the prompt tells them.
PAPERS = [
    ["machine translation", "neural machine translation", "low-resource languages"],
    ["neural machine translation", "low-resource languages", "data augmentation"],
    ["machine translation", "neural machine translation", "data augmentation"],
    ["low-resource languages", "data augmentation", "neural machine translation"],
    ["sentiment analysis", "low-resource languages"],
    ["machine translation", "neural machine translation", "human evaluation"],
    ["sentiment analysis", "data augmentation", "low-resource languages"],
    ["human evaluation", "machine translation"],
]
MIN_COUNT = 3
EXPECTED = answer("005", PAPERS, MIN_COUNT)


def check(run):
    return check_answer(run, EXPECTED)
