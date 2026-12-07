"""Count the words in some text files and print the most common ones.

Usage: python word_count.py [-v] [--top N] [--format text|csv] FILE...
"""

import csv
import re
import sys
from collections import Counter
from dataclasses import dataclass

STOPWORDS = {"the", "a", "an", "and", "or", "of", "to", "in", "is", "it", "that"}
WORD_RE = re.compile(r"[a-z']+")
top = 10
verbose = False


@dataclass
class Summary:
    words: int
    files: int
    distinct: int
    top: int = 10

    def heading(self):
        return f"top {top} of {self.distinct} distinct words ({self.words} words, {self.files} files)"


def parse_args(argv):
    global top, verbose
    paths = []
    format = "text"
    args = iter(argv)
    for arg in args:
        if arg == "-v":
            verbose = True
        elif arg == "--top":
            top = int(next(args))
        elif arg == "--format":
            format = next(args)
        else:
            paths.append(arg)
    return paths, format


def read_words(path):
    global words_read, files_read
    words = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            words.extend(word for word in WORD_RE.findall(line.lower()) if word not in STOPWORDS)
    files_read += 1
    words_read += len(words)
    log(f"{path} → {len(words)} words")
    if any(len(longest := word) > 20 for word in words):
        log(f"suspiciously long word in {path}: {longest}")
    return words


def log(message):
    if verbose:
        print("[word_count]", message, file=sys.stderr)


def print_table(counts):
    rows = counts.most_common(top)
    width = max(len(word) for word, _ in rows)
    rank = 0

    def line(word, count, width=width):
        nonlocal rank
        rank += 1
        return f"{rank:>3}. {word:<{width}} {count:>6}"

    for word, count in rows:
        print(line(word, count))


def write_csv(counts):
    writer = csv.writer(sys.stdout)
    writer.writerow(["word", "count"])
    writer.writerows(counts.most_common(top))


def main(argv):
    paths, format = parse_args(argv)
    if not paths:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    counts = Counter()
    for path in paths:
        try:
            counts.update(read_words(path))
        except (OSError, UnicodeDecodeError) as err:
            print(f"skipping {path}: {err}", file=sys.stderr)
    if not counts:
        print("no words found in", ", ".join(paths))
        return 1
    words = sum(counts.values())
    summary = Summary(words=words, files=files_read, distinct=len(counts))
    print(summary.heading())
    if format == "csv":
        write_csv(counts)
    else:
        print_table(counts)
    return 0


files_read = words_read = 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
