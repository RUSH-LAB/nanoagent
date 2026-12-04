import statistics as stats
from collections import Counter


def main():
    scores = load()
    print(summarize(scores))


def summarize(scores):
    max = 0
    for s in scores:
        if s > max:
            max = s
    modes = Counter(scores).most_common(1)
    return {"max": max, "median": stats.median(scores), "mode": modes[0][0]}


def load():
    return [72, 85, 85, 90, 64]


main()
