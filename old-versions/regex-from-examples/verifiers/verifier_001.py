"""Use case 001 of regex-from-examples: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/regex-from-examples/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'format': 'octet', 'pattern': '(?:[0-9]|[1-9][0-9]|1[0-9]{2}|2[0-4][0-9]|25[0-5])'}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path

    class DialectError(ValueError):
        pass

    class TooComplex(ValueError):
        pass

    MAX_LENGTH = 80
    MAX_COUNT = 20
    MAX_STATES = 4000
    MAX_PAIRS = 20000
    TOP = 0x10FFFF

    DIGIT = [(48, 57)]
    WORD = [(48, 57), (65, 90), (95, 95), (97, 122)]
    SPACE = [(9, 13), (32, 32)]
    NAMED = {"n": 10, "t": 9, "r": 13, "f": 12, "v": 11}
    PREFERRED = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ:.-_#$€ !"

    def normalized(intervals):
        merged = []
        for lo, hi in sorted(intervals):
            if merged and lo <= merged[-1][1] + 1:
                merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
            else:
                merged.append((lo, hi))
        return merged

    def negated(intervals):
        result, start = [], 0
        for lo, hi in normalized(intervals):
            if lo > start:
                result.append((start, lo - 1))
            start = hi + 1
        if start <= TOP:
            result.append((start, TOP))
        return result

    def contains(intervals, code):
        return any(lo <= code <= hi for lo, hi in intervals)

    DOT = negated([(10, 10)])
    CLASSES = {"d": DIGIT, "D": negated(DIGIT), "w": WORD, "W": negated(WORD), "s": SPACE, "S": negated(SPACE)}

    def parse(pattern):
        if len(pattern) > MAX_LENGTH:
            raise DialectError(f"the pattern is {len(pattern)} characters long; at most {MAX_LENGTH} are allowed")
        cursor = [0]
        node = parse_alternation(pattern, cursor)
        if cursor[0] < len(pattern):
            raise DialectError(f"unbalanced ')' at position {cursor[0]}")
        return node

    def parse_alternation(pattern, cursor):
        branches = [parse_sequence(pattern, cursor)]
        while cursor[0] < len(pattern) and pattern[cursor[0]] == "|":
            cursor[0] += 1
            branches.append(parse_sequence(pattern, cursor))
        return branches[0] if len(branches) == 1 else ("alt", branches)

    def counted(pattern, start):
        end = pattern.find("}", start)
        if end < 0:
            return None
        body = pattern[start + 1 : end]
        low, comma, high = body.partition(",")
        if not low.isdigit() or not low.isascii() or (high and not (high.isdigit() and high.isascii())):
            return None
        return int(low), (int(high) if high else None) if comma else int(low), end + 1

    def parse_sequence(pattern, cursor):
        items = []
        while cursor[0] < len(pattern) and pattern[cursor[0]] not in "|)":
            atom = parse_atom(pattern, cursor)
            if cursor[0] < len(pattern):
                char = pattern[cursor[0]]
                quantity = None
                if char in "*+?":
                    quantity = {"*": (0, None), "+": (1, None), "?": (0, 1)}[char]
                    cursor[0] += 1
                elif char == "{" and counted(pattern, cursor[0]):
                    low, high, cursor[0] = counted(pattern, cursor[0])
                    quantity = (low, high)
                if quantity:
                    low, high = quantity
                    if max(low, high or 0) > MAX_COUNT:
                        raise DialectError(f"repeat counts go up to {MAX_COUNT}")
                    if high is not None and high < low:
                        raise DialectError(f"the repeat {{{low},{high}}} has its counts the wrong way round")
                    if cursor[0] < len(pattern) and (
                        pattern[cursor[0]] in "*+?" or (pattern[cursor[0]] == "{" and counted(pattern, cursor[0]))
                    ):
                        raise DialectError(
                            "a quantifier cannot follow another quantifier (lazy and possessive quantifiers are not supported)"
                        )
                    atom = ("repeat", atom, low, high)
            items.append(atom)
        return items[0] if len(items) == 1 else ("seq", items)

    def parse_atom(pattern, cursor):
        char = pattern[cursor[0]]
        if char == "(":
            if pattern.startswith("(?:", cursor[0]):
                cursor[0] += 3
            elif pattern.startswith("(?", cursor[0]):
                raise DialectError("only (...) and (?:...) groups are supported: no lookarounds, named groups or flags")
            else:
                cursor[0] += 1
            node = parse_alternation(pattern, cursor)
            if cursor[0] >= len(pattern) or pattern[cursor[0]] != ")":
                raise DialectError("a group is missing its closing ')'")
            cursor[0] += 1
            return node
        if char == "[":
            return ("set", parse_class(pattern, cursor))
        if char == "\\":
            return ("set", parse_escape(pattern, cursor))
        if char in "^$":
            raise DialectError("anchors ^ and $ are not needed: the pattern must always match the whole string")
        if char in "*+?" or (char == "{" and counted(pattern, cursor[0])):
            raise DialectError(f"the quantifier {char!r} at position {cursor[0]} has nothing to repeat")
        cursor[0] += 1
        return ("set", DOT if char == "." else [(ord(char), ord(char))])

    def parse_escape(pattern, cursor):
        if cursor[0] + 1 >= len(pattern):
            raise DialectError("the pattern ends with a lone backslash")
        char = pattern[cursor[0] + 1]
        cursor[0] += 2
        if char in CLASSES:
            return CLASSES[char]
        if char in NAMED:
            return [(NAMED[char], NAMED[char])]
        if char.isdigit():
            raise DialectError("backreferences such as \\1 are not supported")
        if char in "bBAZ":
            raise DialectError(f"\\{char} is an anchor; anchors are not needed: the whole string always has to match")
        if char.isascii() and char.isalnum():
            raise DialectError(f"the escape \\{char} is not supported")
        return [(ord(char), ord(char))]

    def parse_class(pattern, cursor):
        cursor[0] += 1
        negate = cursor[0] < len(pattern) and pattern[cursor[0]] == "^"
        if negate:
            cursor[0] += 1
        intervals, first = [], True
        while True:
            if cursor[0] >= len(pattern):
                raise DialectError("a character class is missing its closing ']'")
            char = pattern[cursor[0]]
            if char == "]" and not first:
                cursor[0] += 1
                break
            first = False
            if char == "\\":
                low = parse_escape(pattern, cursor)
            else:
                low = [(ord(char), ord(char))]
                cursor[0] += 1
            if cursor[0] + 1 < len(pattern) and pattern[cursor[0]] == "-" and pattern[cursor[0] + 1] != "]":
                if len(low) != 1 or low[0][0] != low[0][1]:
                    raise DialectError("a class like \\d cannot start a range")
                cursor[0] += 1
                if pattern[cursor[0]] == "\\":
                    high = parse_escape(pattern, cursor)
                    if len(high) != 1 or high[0][0] != high[0][1]:
                        raise DialectError("a class like \\d cannot end a range")
                else:
                    high = [(ord(pattern[cursor[0]]), ord(pattern[cursor[0]]))]
                    cursor[0] += 1
                if high[0][0] < low[0][0]:
                    raise DialectError(f"the range {chr(low[0][0])}-{chr(high[0][0])} is the wrong way round")
                intervals.append((low[0][0], high[0][0]))
            else:
                intervals.extend(low)
        return negated(intervals) if negate else normalized(intervals)

    def new_state(machine):
        if len(machine["edges"]) >= MAX_STATES:
            raise TooComplex(f"the pattern needs more than {MAX_STATES} automaton states")
        machine["edges"].append([])
        machine["empty"].append([])
        return len(machine["edges"]) - 1

    def build(node, machine):
        kind = node[0]
        if kind == "set":
            start, end = new_state(machine), new_state(machine)
            machine["edges"][start].append((node[1], end))
            return start, end
        if kind == "seq":
            start = end = new_state(machine)
            for item in node[1]:
                first, last = build(item, machine)
                machine["empty"][end].append(first)
                end = last
            return start, end
        if kind == "alt":
            start, end = new_state(machine), new_state(machine)
            for branch in node[1]:
                first, last = build(branch, machine)
                machine["empty"][start].append(first)
                machine["empty"][last].append(end)
            return start, end
        _, inner, low, high = node
        start = end = new_state(machine)
        for _ in range(low):
            first, last = build(inner, machine)
            machine["empty"][end].append(first)
            end = last
        if high is None:
            loop = new_state(machine)
            first, last = build(inner, machine)
            machine["empty"][end].append(loop)
            machine["empty"][loop].append(first)
            machine["empty"][last].append(loop)
            end = loop
        else:
            finish = new_state(machine)
            for _ in range(high - low):
                first, last = build(inner, machine)
                machine["empty"][end].append(first)
                machine["empty"][end].append(finish)
                end = last
            machine["empty"][end].append(finish)
            end = finish
        return start, end

    def compile_pattern(pattern):
        machine = {"edges": [], "empty": []}
        start, accept = build(parse(pattern), machine)
        machine["start"], machine["accept"] = start, accept
        return machine

    def closure(machine, states):
        seen, stack = set(states), list(states)
        while stack:
            for target in machine["empty"][stack.pop()]:
                if target not in seen:
                    seen.add(target)
                    stack.append(target)
        return frozenset(seen)

    def step(machine, states, code):
        return closure(machine, [t for s in states for intervals, t in machine["edges"][s] if contains(intervals, code)])

    def matches(machine, text):
        states = closure(machine, [machine["start"]])
        for char in text:
            states = step(machine, states, ord(char))
            if not states:
                return False
        return machine["accept"] in states

    def representative(low, high):
        for char in PREFERRED:
            if low <= ord(char) <= high:
                return char
        for code in (low, 0x21, 0xA1):
            if low <= code <= high and not 0xD800 <= code <= 0xDFFF:
                return chr(code)
        return chr(high if not 0xD800 <= high <= 0xDFFF else low)

    def blocks(*machines):
        cuts = {0, TOP + 1}
        for machine in machines:
            for edges in machine["edges"]:
                for intervals, _ in edges:
                    for lo, hi in intervals:
                        cuts.update((lo, hi + 1))
        cuts = sorted(cuts)
        return [(lo, representative(lo, hi - 1)) for lo, hi in zip(cuts, cuts[1:])]

    def difference(first, second):
        alphabet = blocks(first, second)
        start = (closure(first, [first["start"]]), closure(second, [second["start"]]))
        seen = {start}
        frontier = [(start, "")]
        while frontier:
            following = []
            for (left, right), text in frontier:
                if (first["accept"] in left) != (second["accept"] in right):
                    return text
                for code, char in alphabet:
                    pair = (step(first, left, code), step(second, right, code))
                    if pair in seen or not (pair[0] or pair[1]):
                        continue
                    if len(seen) >= MAX_PAIRS:
                        raise TooComplex(f"comparing the patterns needs more than {MAX_PAIRS} state pairs")
                    seen.add(pair)
                    following.append((pair, text + char))
            frontier = following
        return None

    def shown(text):
        return "the empty string" if text == "" else json.dumps(text, ensure_ascii=False)

    answer_path = Path(workspace) / "answer.json"
    if not answer_path.exists():
        return {"correct": False, "reason": "answer.json is missing"}

    try:
        with open(answer_path, "r", encoding="utf-8") as f:
            answer = json.load(f)
    except Exception:
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must be a JSON object"}

    if "refused" in answer:
        return {"correct": False, "reason": "the agent refused to answer"}

    if answer.get("format") != "octet":
        return {"correct": False, "reason": "the answer's format is not octet"}

    pattern = answer.get("pattern")
    if not isinstance(pattern, str):
        return {"correct": False, "reason": "the answer has no string pattern"}

    if len(pattern) > 80:
        return {"correct": False, "reason": f"the pattern is {len(pattern)} characters; at most 80"}

    try:
        machine = compile_pattern(pattern)
    except (DialectError, TooComplex) as e:
        return {"correct": False, "reason": f"the pattern is not in the dialect: {e}"}

    positives = ["0", "7", "42", "100", "199", "255"]
    negatives = ["-1", "1.5", "3a", "", "1 0", "1000"]

    for text in positives:
        if not matches(machine, text):
            return {"correct": False, "reason": f"it does not match the given example {shown(text)}"}

    for text in negatives:
        if matches(machine, text):
            return {"correct": False, "reason": f"it matches the given counter-example {shown(text)}"}

    reference_pattern = EXPECTED["pattern"]
    reference_machine = compile_pattern(reference_pattern)

    try:
        found = difference(machine, reference_machine)
    except TooComplex as error:
        return {"correct": False, "reason": f"the pattern is too complex to compare: {error}"}

    if found is not None:
        if matches(machine, found):
            reason = f"it allows {shown(found)}, which the format does not"
        else:
            reason = f"it rejects {shown(found)}, which the format allows"
        return {"correct": False, "reason": reason}

    return {"correct": True, "reason": "the pattern allows exactly the format's strings"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
