"""Writes bpe-tokenize's five cases: each tokenizer.json is a real Hugging Face tokenizers file (BPE model, Metaspace
pre-tokenizer) holding the merge rules and vocabulary the student's train and build_case make from the case's corpus.
Checks that the real library tokenizes every case's text exactly as the student's encoder does, and that every
plausible mistake changes some case's answer.

    uv run --with tokenizers==0.22.1 python make_cases.py <the task's folder>
"""
import itertools
import json
import shutil
import sys
from pathlib import Path

from tokenizers import Tokenizer, decoders, models, pre_tokenizers

TASK = Path(sys.argv[1])
sys.path.insert(0, str(TASK / "verifiers"))
from bpe import WORD_START, encode_word, join_pair, train, word_symbols, words  # noqa: E402
from tokens import answer  # noqa: E402

ARTICLE = (
    "the cat sat on the mat the rat ate the hat that cat sat on the rat "
    "the cat and the rat ate at the mat"
)
TOKENIZERS = (
    "a tokenizer splits text into tokens and a model reads the tokens as ids "
    "the merges of byte pair encoding join the most frequent pairs first so common words become single tokens "
    "while rare words stay split into smaller pieces the order of the merges matters because an earlier merge "
    "can take a symbol that a later merge would need tokens tokens merges merges words words"
)
# (corpus, merges, text, what, prompt): the student's cases 1, 2, 3, 5 and 6 (its case 4 turns on repeated spaces,
# where its rule and the real Metaspace pre-tokenizer differ).
CASES = [
    ("low " * 5 + "lower " * 2 + "newest " * 6 + "widest " * 3, 10, "lowest newer wider low",
     "the textbook corpus, words seen and unseen in training",
     "For my NLP homework we had to train a BPE tokenizer with 10 merges on the textbook corpus (low five times, lower twice, newest six times, widest three times). I've attached mine. What tokens and ids does it give for \"lowest newer wider low\"? I want to check what I worked out by hand."),
    ("aaa aaa aaa aaaa banana banana bandana", 6, "aaaaa banana aa aaa",
     "runs of one letter, where a pair overlaps itself",
     "I'm playing with a toy tokenizer to see how BPE copes with repeated letters. It's attached. How does it tokenize \"aaaaa banana aa aaa\", and what are the ids?"),
    (ARTICLE, 12, "the café cat ate 42 hats!",
     "characters the vocabulary does not hold",
     "We keep a tiny tokenizer for unit tests, trained on a couple of sentences about a cat and a rat (attached). I need the exact tokens and ids it gives for \"the café cat ate 42 hats!\" so I can write the expected output into a test."),
    (TOKENIZERS, 40, "the merger of rarer tokens is lending common pieces to words",
     "a longer text under 40 rules, where taking the longest token or merging by position goes wrong",
     "Can you run this sentence through the attached tokenizer by hand and give me the token ids? the merger of rarer tokens is lending common pieces to words"),
    ("the the the the then them there these theme", 12, "The THE the theme thee",
     "upper case the vocabulary does not hold, and whole words that become one token",
     "For a lecture demo I trained a tokenizer only on lower case words starting with the. What does it give for \"The THE the theme thee\"? Tokens and ids please, the tokenizer is attached."),
]


def build(corpus, count):
    """The student's build_case: merges by train, the vocabulary as unk, the sorted characters, then each merge's symbol."""
    rules = train(corpus, count)
    tokens = ["<unk>", *sorted({WORD_START, *"".join(words(corpus))})]
    for left, right in rules:
        if left + right not in tokens:
            tokens.append(left + right)
    return rules, {token: index for index, token in enumerate(tokens)}


def symbols(rules, text):
    ranks = {rule: rank for rank, rule in enumerate(rules, 1)}
    return [symbol for word in words(text) for symbol in encode_word(word_symbols(word), ranks)]


# Plausible mistakes, each giving the text's symbols. Applying the rules once each in rank order is no mistake: a
# trained rule only joins symbols that earlier rules made, so it gives what the least rank first does;
# nor is merging across words, since no rule ends in the word-start mark.
def longest_match(rules, vocab, text):
    out = []
    for word in words(text):
        word = WORD_START + word
        while word:
            size = next((size for size in range(len(word), 0, -1) if word[:size] in vocab), 1)
            out.append(word[:size])
            word = word[size:]
    return out


def first_pair_by_position(rules, vocab, text):
    ranks = set(rules)
    out = []
    for word in words(text):
        pieces = word_symbols(word)
        while (pair := next((pair for pair in itertools.pairwise(pieces) if pair in ranks), None)) is not None:
            pieces = join_pair(pieces, pair)
        out += pieces
    return out


def no_word_start(rules, vocab, text):
    ranks = {rule: rank for rank, rule in enumerate(rules, 1)}
    return [symbol for word in words(text) for symbol in encode_word(list(word), ranks)]


def lower_case(rules, vocab, text):
    return symbols(rules, text.lower())


def unknown_left_out(rules, vocab, text):
    return [symbol for symbol in symbols(rules, text) if symbol in vocab]


MISTAKES = [longest_match, first_pair_by_position, no_word_start, lower_case, unknown_left_out]
changed = {mistake.__name__: [] for mistake in MISTAKES}
for number, (corpus, count, text, what, prompt) in enumerate(CASES, 1):
    case = f"{number:03d}"
    rules, vocab = build(corpus, count)
    tokenizer = Tokenizer(models.BPE(vocab=vocab, merges=rules, unk_token="<unk>"))
    tokenizer.pre_tokenizer = pre_tokenizers.Metaspace(replacement=WORD_START, prepend_scheme="always", split=True)
    tokenizer.decoder = decoders.Metaspace(replacement=WORD_START, prepend_scheme="always", split=True)
    folder = TASK / f"use-cases/files/{case}"
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    tokenizer.save(str(folder / "tokenizer.json"), pretty=True)
    expected = answer(folder / "tokenizer.json", text)
    real = Tokenizer.from_file(str(folder / "tokenizer.json")).encode(text)
    assert expected == [f"{token} {token_id}" for token, token_id in zip(real.tokens, real.ids)], (case, expected, real.tokens)
    right = [symbol if symbol in vocab else "<unk>" for symbol in symbols(rules, text)]
    for mistake in MISTAKES:
        if [symbol if symbol in vocab else "<unk>" for symbol in mistake(rules, vocab, text)] != right:
            changed[mistake.__name__].append(case)
    print(case, expected)
    (TASK / f"use-cases/{case}.json").write_text(json.dumps({
        "prompt": prompt, "verifier": f"verifiers/verifier_{case}.py", "files": {"tokenizer.json": f"use-cases/files/{case}/tokenizer.json"},
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (TASK / f"verifiers/verifier_{case}.py").write_text(f'''"""Use case {case} of bpe-tokenize: {what}."""

from tokens import CASES, answer, check_answer

TOKENIZER = CASES / "files/{case}/tokenizer.json"
TEXT = {text!r}
EXPECTED = answer(TOKENIZER, TEXT)


def check(run):
    return check_answer(run, TOKENIZER, TEXT)
''', encoding="utf-8")

for name, cases in changed.items():
    print(f"{name} changes cases {cases}")
    assert cases, name
