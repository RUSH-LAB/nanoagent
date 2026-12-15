"""DFAs, the quiz's language descriptions, and the operations the key is checked with.

A DFA here is a `Dfa`: its alphabet in order, its states 0..n-1, its start state, its accepting states and a complete
transition table, `delta[state][symbol]`. Every operation follows the skill's rules.
"""

from collections import deque
from dataclasses import dataclass
from itertools import product

KINDS = ("contains", "starts_with", "ends_with", "count_mod", "length_mod", "at_least")


@dataclass(frozen=True)
class Dfa:
    alphabet: tuple[str, ...]
    start: int
    accept: frozenset[int]
    delta: tuple[dict[str, int], ...]
    # Each state's name where the DFA came from a table with named states, else empty.
    names: tuple = ()

    def name(self, state: int) -> str:
        return str(self.names[state]) if state < len(self.names) else f"state {state}"

    @property
    def size(self) -> int:
        return len(self.delta)

    def run(self, word: str) -> bool:
        state = self.start
        for symbol in word:
            state = self.delta[state][symbol]
        return state in self.accept

    def state_after(self, word: str) -> int:
        state = self.start
        for symbol in word:
            state = self.delta[state][symbol]
        return state


def from_table(alphabet, start, accept, delta) -> Dfa:
    """A Dfa from states given by any hashable names, renumbered in order of first reach from the start (BFS in the
    alphabet's order), keeping unreachable states after them in the order given. ``delta`` maps every state to a full
    row; ``None`` as a target means a missing transition, which goes to an added rejecting dead state."""
    alphabet = tuple(alphabet)
    names = list(delta)
    dead = object()
    if any(delta[name].get(symbol) is None for name in names for symbol in alphabet):
        names.append(dead)
        delta = {**delta, dead: {symbol: dead for symbol in alphabet}}
    order, seen, queue = [], {start}, deque([start])
    while queue:
        name = queue.popleft()
        order.append(name)
        for symbol in alphabet:
            target = delta[name].get(symbol)
            target = dead if target is None else target
            if target not in seen:
                seen.add(target)
                queue.append(target)
    order += [name for name in names if name not in seen]
    index = {name: number for number, name in enumerate(order)}
    rows = tuple(
        {symbol: index[dead if delta[name].get(symbol) is None else delta[name][symbol]] for symbol in alphabet} for name in order
    )
    labels = tuple("a dead state" if name is dead else name for name in order)
    return Dfa(alphabet, index[start], frozenset(index[name] for name in accept if name in index), rows, labels)


def _border(word: str, prefix: int, symbol: str) -> int:
    """The longest prefix of ``word`` that is a suffix of word[:prefix] + symbol."""
    text = word[:prefix] + symbol
    for length in range(min(len(word), len(text)), -1, -1):
        if text.endswith(word[:length]):
            return length
    return 0


def condition_dfa(condition: dict, alphabet: tuple[str, ...]) -> Dfa:
    """The DFA of one condition of a language description, negation included."""
    kind = condition["kind"]
    delta, accept = {}, set()
    if kind in ("contains", "ends_with"):
        word = condition["word"]
        for state in range(len(word) + 1):
            if kind == "contains" and state == len(word):
                delta[state] = {symbol: state for symbol in alphabet}
            else:
                delta[state] = {symbol: _border(word, state, symbol) for symbol in alphabet}
        accept = {len(word)}
    elif kind == "starts_with":
        word = condition["word"]
        for state in range(len(word) + 1):
            if state == len(word):
                delta[state] = {symbol: state for symbol in alphabet}
            else:
                delta[state] = {symbol: state + 1 if symbol == word[state] else "dead" for symbol in alphabet}
        delta["dead"] = {symbol: "dead" for symbol in alphabet}
        accept = {len(word)}
    elif kind in ("count_mod", "length_mod"):
        modulus = condition["modulus"]
        counted = condition.get("symbol")
        for state in range(modulus):
            delta[state] = {symbol: (state + 1) % modulus if kind == "length_mod" or symbol == counted else state for symbol in alphabet}
        accept = {condition["remainder"]}
    elif kind == "at_least":
        count, counted = condition["count"], condition["symbol"]
        for state in range(count + 1):
            delta[state] = {symbol: min(count, state + 1) if symbol == counted else state for symbol in alphabet}
        accept = {count}
    else:
        raise ValueError(f"unknown kind {kind!r}")
    if condition.get("negated", False):
        accept = set(delta) - accept
    return from_table(alphabet, 0, accept, delta)


def language_dfa(language: dict) -> Dfa:
    """The minimal DFA of a language description: its conditions combined with and ("all") or or ("any")."""
    alphabet = tuple(language["alphabet"])
    parts = [condition_dfa(condition, alphabet) for condition in language["conditions"]]
    combine = all if language.get("match", "all") == "all" else any
    start = tuple(part.start for part in parts)
    delta, queue = {}, deque([start])
    while queue:
        state = queue.popleft()
        if state in delta:
            continue
        delta[state] = {symbol: tuple(part.delta[s][symbol] for part, s in zip(parts, state)) for symbol in alphabet}
        queue.extend(target for target in delta[state].values() if target not in delta)
    accept = {state for state in delta if combine(s in part.accept for part, s in zip(parts, state))}
    return minimize(from_table(alphabet, start, accept, delta))


def minimize(dfa: Dfa) -> Dfa:
    """The minimal complete DFA of ``dfa``'s language (Moore's refinement over its reachable states)."""
    reachable, queue = {dfa.start}, deque([dfa.start])
    while queue:
        state = queue.popleft()
        for target in dfa.delta[state].values():
            if target not in reachable:
                reachable.add(target)
                queue.append(target)
    block = {state: int(state in dfa.accept) for state in reachable}
    while True:
        signature = {state: (block[state], *(block[dfa.delta[state][symbol]] for symbol in dfa.alphabet)) for state in reachable}
        numbers = {sig: number for number, sig in enumerate(sorted(set(signature.values())))}
        refined = {state: numbers[signature[state]] for state in reachable}
        if len(set(refined.values())) == len(set(block.values())):
            break
        block = refined
    delta = {block[state]: {symbol: block[dfa.delta[state][symbol]] for symbol in dfa.alphabet} for state in reachable}
    accept = {block[state] for state in reachable if state in dfa.accept}
    return from_table(dfa.alphabet, block[dfa.start], accept, delta)


def difference(one: Dfa, other: Dfa) -> str | None:
    """The shortest, then alphabetically first, string one DFA accepts and the other rejects; None if they agree."""
    start = (one.start, other.start)
    seen, queue = {start: ""}, deque([start])
    while queue:
        pair = queue.popleft()
        word = seen[pair]
        if (pair[0] in one.accept) != (pair[1] in other.accept):
            return word
        for symbol in one.alphabet:
            target = (one.delta[pair[0]][symbol], other.delta[pair[1]][symbol])
            if target not in seen:
                seen[target] = word + symbol
                queue.append(target)
    return None


def complement(dfa: Dfa) -> Dfa:
    return Dfa(dfa.alphabet, dfa.start, frozenset(range(dfa.size)) - dfa.accept, dfa.delta)


def mutants(dfa: Dfa):
    """Every DFA one mistake away from ``dfa``: one transition sent to another state, or one state's accepting flipped."""
    for state, symbol in product(range(dfa.size), dfa.alphabet):
        for target in range(dfa.size):
            if target != dfa.delta[state][symbol]:
                rows = list(dfa.delta)
                rows[state] = {**rows[state], symbol: target}
                yield (
                    f"{dfa.name(state)} on {symbol} going to {dfa.name(target)}",
                    Dfa(dfa.alphabet, dfa.start, dfa.accept, tuple(rows)),
                )
    for state in range(dfa.size):
        flipped = "rejecting" if state in dfa.accept else "accepting"
        yield f"{dfa.name(state)} made {flipped}", Dfa(dfa.alphabet, dfa.start, dfa.accept ^ {state}, dfa.delta)


def access_strings(dfa: Dfa) -> list[str]:
    """For each state reachable in ``dfa``, the shortest, then alphabetically first, string that reaches it, in BFS order."""
    seen, queue = {dfa.start: ""}, deque([dfa.start])
    while queue:
        state = queue.popleft()
        for symbol in dfa.alphabet:
            target = dfa.delta[state][symbol]
            if target not in seen:
                seen[target] = seen[state] + symbol
                queue.append(target)
    return list(seen.values())


def alphabet_phrase(alphabet) -> str:
    names = [f"{symbol}'s" for symbol in alphabet]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def condition_phrase(condition: dict) -> str:
    """A condition in the skill's wording, as it follows "that" in the sentence."""
    kind, negated = condition["kind"], condition.get("negated", False)
    if kind in ("contains", "starts_with", "ends_with"):
        verb = {"contains": "contain", "starts_with": "start with", "ends_with": "end with"}[kind]
        body = f"{verb} {condition['word']}"
    elif kind == "count_mod":
        body = f"have a number of {condition['symbol']}'s that leaves remainder {condition['remainder']} when divided by {condition['modulus']}"
    elif kind == "length_mod":
        body = f"have a length that leaves remainder {condition['remainder']} when divided by {condition['modulus']}"
    else:
        body = f"have at least {condition['count']} {condition['symbol']}'s"
    return f"do not {body}" if negated else body


def sentence(language: dict) -> str:
    """The language's sentence, as the handout must state it."""
    joiner = " and " if language.get("match", "all") == "all" else " or "
    conditions = joiner.join(condition_phrase(condition) for condition in language["conditions"])
    return f"all strings of {alphabet_phrase(language['alphabet'])} that {conditions}."
