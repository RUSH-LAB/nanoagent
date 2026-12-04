import sys


def count_words(path):
    counts = {}
    with open(path) as handle:
        for line in handle:
            for word in line.lower().split():
                word = word.strip(".,!?")
                if word:
                    counts[word] = counts.get(word, 0) + 1
    return counts


def top(counts, n=10):
    ranked = sorted(counts.items(), key=lambda pair: pair[1], reverse=True)
    return ranked[:n]


if __name__ == "__main__":
    try:
        result = count_words(sys.argv[1])
    except FileNotFoundError as error:
        print("cannot read", error)
        sys.exit(1)
    for word, total in top(result):
        print(f"{word}: {total}")
