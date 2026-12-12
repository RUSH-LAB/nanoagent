"""The five cases' shared solver: reads a phonology problem as the student has it (a problem set copied into a text
file, or the words pasted into the message) and decides it by the skill's rules.

A word is a tuple of sounds: a letter with every diacritic and modifier letter after it (ʰ, ː, ̪). A rule says "the
sound `special` is found in an environment, `elsewhere` everywhere else". In "before" and "after" the environment is
a set S of neighboring sounds; a target at the word's edge has no neighbor there (BOUNDARY), which no S holds.
"""

import json
import re
import unicodedata
from itertools import combinations
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases"
NUMBERED = re.compile(r"^\s*\d+\.\s+(\S+)\s+'([^']+)'\s*$", re.M)
INLINE = re.compile(r"(\S+) '([^']+)'")
BLANK = "_"
BOUNDARY = "#"
BEFORE, AFTER, INITIAL, FINAL = "before", "after", "word-initially", "word-finally"
ENVIRONMENTS = (BEFORE, AFTER, INITIAL, FINAL)


def sounds(text):
    """The word's sounds: each letter with the diacritics (Mn) and modifier letters (Lm) after it."""
    word = []
    for symbol in unicodedata.normalize("NFC", text):
        if word and unicodedata.category(symbol) in ("Mn", "Lm"):
            word[-1] += symbol
        else:
            word.append(symbol)
    return tuple(word)


def from_problem_set(path, heading=None):
    """(shown words, held-out words with a _) of the problem under ``heading`` (the whole file when None)."""
    text = path.read_text(encoding="utf-8")
    if heading:
        text = text.split(heading, 1)[1].split("\nProblem ", 1)[0]
    return split([form for form, _gloss in NUMBERED.findall(text)])


def from_prompt(case):
    """(shown words, held-out words with a _) as the case's message pastes them, each word followed by its 'gloss'."""
    prompt = json.loads((CASES / f"{case}.json").read_text(encoding="utf-8"))["prompt"]
    return split([form.strip(",.:") for form, _gloss in INLINE.findall(prompt)])


def split(forms):
    words = [sounds(form) for form in forms]
    return [word for word in words if BLANK not in word], [word for word in words if BLANK in word]


def context(environment, word, i):
    """Position i's context: the neighboring sound or BOUNDARY for before and after, else whether it is at that edge."""
    if environment == BEFORE:
        return word[i + 1] if i + 1 < len(word) else BOUNDARY
    if environment == AFTER:
        return word[i - 1] if i > 0 else BOUNDARY
    if environment == INITIAL:
        return i == 0
    return i == len(word) - 1


def minimal_pairs(words, a, b):
    """Every pair of words with as many sounds that differ in exactly one, a in one and b in the other."""
    pairs = []
    for first, second in combinations(words, 2):
        if len(first) == len(second):
            differ = [(x, y) for x, y in zip(first, second) if x != y]
            if len(differ) == 1 and set(differ[0]) == {a, b}:
                pairs.append(("".join(first), "".join(second)))
    return pairs


def fits(environment, special, elsewhere, words):
    """Whether a rule of this environment and direction fits every word: for before and after, the contexts that hold
    (those of special, S) and those that must not (those of elsewhere); True for a position; None when none fits."""
    found = [(word, i) for word in words for i, sound in enumerate(word) if sound in (special, elsewhere)]
    if environment in (INITIAL, FINAL):
        return all(context(environment, word, i) == (word[i] == special) for word, i in found) or None
    inside = {context(environment, word, i) for word, i in found if word[i] == special}
    outside = {context(environment, word, i) for word, i in found if word[i] == elsewhere}
    if BOUNDARY in inside or inside & outside:
        return None
    return inside, outside


def rules(words, a, b):
    """{(special, environment): (the sounds every S holds, the sounds no S holds), or None for a position} of every
    family of rules that fits all the words."""
    found = {}
    for environment in ENVIRONMENTS:
        for special, elsewhere in ((a, b), (b, a)):
            fit = fits(environment, special, elsewhere, words)
            if fit is not None:
                found[special, environment] = None if fit is True else fit
    return found


def predictions(words, a, b, blank):
    """Every sound some rule fitting all the words gives the blank, over every environment, direction and S: an S that
    fits holds every context of special and none of elsewhere, and may or may not hold a context the words never show."""
    predicted = set()
    slot = blank.index(BLANK)
    for environment in ENVIRONMENTS:
        for special, elsewhere in ((a, b), (b, a)):
            fit = fits(environment, special, elsewhere, words)
            if fit is None:
                continue
            key = context(environment, blank, slot)
            if fit is True:
                predicted.add(special if key else elsewhere)
            elif key in fit[0]:
                predicted.add(special)
            elif key in fit[1] or key == BOUNDARY:
                predicted.add(elsewhere)
            else:
                predicted |= {special, elsewhere}
    return predicted


def environment_line(special, environment, fit):
    return " ".join(["Environment:", special, environment, *sorted(fit[0] if fit else ())])


def solve(shown, blanks, a, b):
    """The answer's lines, every minimal pair (empty when complementary) and every rule that fits."""
    pairs = minimal_pairs(shown, a, b)
    if pairs:
        return ["Distribution: contrastive", f"Minimal pair: {pairs[0][0]} {pairs[0][1]}"], pairs, {}
    fitting = rules(shown, a, b)
    if not fitting:
        raise ValueError(f"no minimal pair and no environment fits {a} and {b}")
    special, environment = min(fitting, key=lambda rule: (len(fitting[rule][0]) if fitting[rule] else 0, rule))
    lines = ["Distribution: complementary", environment_line(special, environment, fitting[special, environment])]
    for blank in blanks:
        predicted = predictions(shown, a, b, blank)
        if len(predicted) != 1:
            raise ValueError(f"{''.join(blank)}: the shown words do not decide the blank ({sorted(predicted)})")
        lines.append("".join(predicted.pop() if sound == BLANK else sound for sound in blank))
    return lines, pairs, fitting


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(unicodedata.normalize("NFC", line).split()) for line in found[-1].splitlines() if line.strip()] if found else None


def environment_fits(line, fitting):
    """Whether an Environment line states a rule that fits: its sound and environment, and for before and after an S
    that holds every sound found next to that target and none found next to the other."""
    words = line.removeprefix("Environment: ").split()
    if not line.startswith("Environment: ") or len(words) < 2:
        return False
    special, environment, listed = words[0], words[1], words[2:]
    if (special, environment) not in fitting:
        return False
    fit = fitting[special, environment]
    return not listed if fit is None else bool(listed) and fit[0] <= set(listed) and not fit[1] & set(listed)


def check(run, expected, pairs, fitting):
    """Right when the answer is EXPECTED, with any minimal pair of the shown words in either order, or any
    Environment line that states a rule fitting the shown words."""
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    if not lines or lines[0] != expected[0]:
        return {"correct": False, "reason": f"the answer starts {lines[:1]!r}, not {expected[0]!r}"}
    if pairs:
        if len(lines) != 2 or not lines[1].startswith("Minimal pair: "):
            return {"correct": False, "reason": f"the answer is {lines!r}, not the distribution and one 'Minimal pair:' line"}
        words = tuple(lines[1].removeprefix("Minimal pair: ").split())
        if words in pairs or words[::-1] in pairs:
            return {"correct": True, "reason": f"contrastive, shown by the minimal pair {' '.join(words)}"}
        return {"correct": False, "reason": f"{lines[1]!r} is not a minimal pair of the shown words: {pairs!r}"}
    if len(lines) != len(expected):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(expected)}: {lines!r}"}
    if not environment_fits(lines[1], fitting):
        stated = sorted(environment_line(special, environment, fit) for (special, environment), fit in fitting.items())
        return {"correct": False, "reason": f"{lines[1]!r} states no environment that fits the shown words, such as {stated!r}"}
    wrong = [(got, want) for got, want in zip(lines[2:], expected[2:]) if got != want]
    if wrong:
        return {"correct": False, "reason": f"the filled-in word {wrong[0][0]!r} should be {wrong[0][1]!r}"}
    return {"correct": True, "reason": "the distribution, the environment and every filled-in word are right"}
