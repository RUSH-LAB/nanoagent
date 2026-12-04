"""Count words in text files and print the most common ones."""

import re
import sys
from collections import Counter
from dataclasses import dataclass

STOPWORDS = {"the", "a", "an", "and", "or", "of", "to", "in"}
WORD = re.compile(r"[a-z']+")
limit = 10
verbose = False


def main(argv):
    paths = parse_args(argv)
    if not paths:
        print("usage: word_count.py [-v] [--limit N] FILE...")
        return 2
    reset_totals()
    counts = Counter()
    for path in paths:
        counts.update(read_words(path))
    return show_table(counts) if has_words(counts) else show_empty(paths)


@dataclass
class Options:
    limit: int
    min_count: int = 1

    def describe(self):
        return f"top {limit} words, at least {self.min_count} each"


def log(message):
    if verbose:
        print("[word_count]", message, file=sys.stderr)


def parse_args(argv):
    global verbose, limit
    paths = []
    words = iter(argv)
    for arg in words:
        if arg == "-v":
            verbose = True
        elif arg == "--limit":
            limit = int(next(words))
        else:
            paths.append(arg)
    return paths


def reset_totals():
    global word_total, files_read
    word_total = files_read = 0


def read_words(path):
    global word_total, files_read
    files_read += 1
    # words: every word of the file, stopwords dropped
    words = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            words.extend(word for word in WORD.findall(line.lower()) if word not in STOPWORDS)
    word_total += len(words)
    log(f"{path}: {len(words)} words")
    return words


def has_words(counts):
    return sum(counts.values()) > 0


def first_long_word(counts, size=12):
    if any(len(found := word) >= size for word in counts):
        return found
    return None


def make_counter():
    shown = 0

    def bump(step=1):
        nonlocal shown
        shown += step
        return shown

    return bump


def show_table(counts, min=1):
    counter = make_counter()
    options = Options(limit=limit, min_count=min)
    log(options.describe())
    log(f"first long word: {first_long_word(counts)}")
    width = max((len(word) for word in counts), default=4)
    for word, count in counts.most_common(limit):
        if count >= min:
            print(f"{counter():>3}. {word:<{width}} {count:>6}")
    ranked = [word for word, count in counts.items() if count >= min]
    padded = list(map(lambda word, width=width: word.ljust(width), ranked))
    print(f"{len(padded)} distinct words, {word_total} in total, {files_read} files")
    return 0


def show_empty(paths):
    print("no words found →", ", ".join(paths))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
