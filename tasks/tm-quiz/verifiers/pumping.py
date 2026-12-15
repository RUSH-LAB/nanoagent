"""Languages of the pumping quiz, membership in them, and the pumping game.

A language is the skill's JSON description (a dict). A strategy is the skill's proof: a string pattern whose block
counts depend on the pumping length p, and the pumping values i to try. Everything follows the skill's rules.
"""

from collections import deque
from itertools import product

from automata import from_table, minimize

FAMILIES = ("blocks", "counts", "palindromes", "copies", "squares", "powers")
RELATIONS = ("=", "<", "<=", ">", ">=")
LARGEST_P = 8
# The longest strings a regular answer's DFA is compared on, by alphabet size, and the length two languages are compared up to.
REGULAR_CHECK = {1: 30, 2: 14, 3: 9}
SAME_CHECK = 8


def _holds(total: int, condition: dict) -> bool:
    constant, relation, modulus = condition["constant"], condition["relation"], condition.get("modulus")
    if modulus is not None:
        return (total - constant) % modulus == 0
    return {
        "=": total == constant,
        "<": total < constant,
        "<=": total <= constant,
        ">": total > constant,
        ">=": total >= constant,
    }[relation]


def _conditions_hold(values, conditions) -> bool:
    return all(_holds(sum(c * v for c, v in zip(cond["coefficients"], values)), cond) for cond in conditions)


def member(language: dict, word: str) -> bool:
    """Whether ``word`` is in ``language``."""
    alphabet = language["alphabet"]
    if any(ch not in alphabet for ch in word):
        return False
    family = language["family"]
    if family == "counts":
        return _conditions_hold([word.count(s) for s in alphabet], language["conditions"])
    if family == "palindromes":
        return word == word[::-1] and (not language["even"] or len(word) % 2 == 0)
    if family == "copies":
        half = len(word) // 2
        return len(word) % 2 == 0 and word[:half] == word[half:]
    if family == "powers":
        n = len(word)
        return all(ch == language["symbol"] for ch in word) and n >= 1 and n & (n - 1) == 0
    if family == "squares":
        n = len(word)
        root = int(n**0.5)
        while root * root > n:
            root -= 1
        while (root + 1) * (root + 1) <= n:
            root += 1
        return all(ch == language["symbol"] for ch in word) and root * root == n
    blocks, conditions = language["blocks"], language["conditions"]

    def search(index: int, position: int, exponents: list) -> bool:
        if index == len(blocks):
            return position == len(word) and _conditions_hold(exponents, conditions)
        run = 0
        while position + run < len(word) and word[position + run] == blocks[index]:
            run += 1
        return any(search(index + 1, position + take, exponents + [take]) for take in range(run, -1, -1))

    return search(0, 0, [])


def words(alphabet, longest: int):
    for n in range(longest + 1):
        for letters in product(alphabet, repeat=n):
            yield "".join(letters)


def same_language(one: dict, other: dict) -> str | None:
    """None if the two languages agree on every string up to the comparison length, else the first string they differ on."""
    for word in words(one["alphabet"], SAME_CHECK):
        if member(one, word) != member(other, word):
            return word
    return None


def regular_length(alphabet) -> int:
    return REGULAR_CHECK[len(alphabet)]


def dfa_disagreement(language: dict, dfa) -> str | None:
    """The first string up to the regular check length that ``dfa`` and the language disagree on, or None."""
    for word in words(language["alphabet"], regular_length(language["alphabet"])):
        if dfa.run(word) != member(language, word):
            return word
    return None


def learn_dfa(language: dict, suffix_length: int = 6, depth: int = 10):
    """A minimal DFA for a regular language, from membership: states are residuals told apart by short suffixes."""
    alphabet = tuple(language["alphabet"])
    suffixes = list(words(alphabet, suffix_length))

    def signature(prefix: str) -> tuple:
        return tuple(member(language, prefix + s) for s in suffixes)

    names, delta, queue = {signature(""): ""}, {}, deque([""])
    while queue:
        prefix = queue.popleft()
        if len(prefix) > depth:
            raise RuntimeError("the language does not look regular")
        row = {}
        for symbol in alphabet:
            sig = signature(prefix + symbol)
            if sig not in names:
                names[sig] = prefix + symbol
                queue.append(prefix + symbol)
            row[symbol] = names[sig]
        delta[prefix] = row
    accept = {prefix for prefix in delta if member(language, prefix)}
    return minimize(from_table(alphabet, "", accept, delta))


# The pumping game.


def count_at(count, p: int) -> int:
    c0, c1, c2 = count
    return c0 + c1 * p + c2 * p * p


def build(pattern: list, p: int) -> str:
    return "".join(block["word"] * count_at(block["count"], p) for block in pattern)


def losing_play(language: dict, strategy: dict, p: int):
    """How the strategy loses at ``p``: ("not in", s), ("short", s), ("split", x, y) or None if it wins at p."""
    s = build(strategy["string"], p)
    if not member(language, s):
        return ("not in", s)
    if len(s) < p:
        return ("short", s)
    for x in range(p):
        for y in range(1, p - x + 1):
            if x + y > len(s):
                continue
            head, loop, tail = s[:x], s[x : x + y], s[x + y :]
            if all(member(language, head + loop * i + tail) for i in strategy["pump"]):
                return ("split", x, y)
    return None


def first_loss(language: dict, strategy: dict):
    """The first p up to LARGEST_P where the strategy loses, with how; None if it wins for every p."""
    for p in range(1, LARGEST_P + 1):
        loss = losing_play(language, strategy, p)
        if loss is not None:
            return p, loss
    return None


def refutes(language: dict, pitfall: dict) -> str | None:
    """None if the pitfall's refutation shows its strategy losing, else why not."""
    p = pitfall["p"]
    s = build(pitfall["string"], p)
    if pitfall["x"] is None:
        if not member(language, s) or len(s) < p:
            return None
        return f"at p = {p} its string is in the language and at least p long, so a split is needed"
    x, y = pitfall["x"], pitfall["y"]
    if not member(language, s) or len(s) < p:
        return f"at p = {p} its string is not in the language or shorter than p, so give no split"
    if not (x >= 0 and y >= 1 and x + y <= p and x + y <= len(s)):
        return f"x = {x}, y = {y} is not a legal split at p = {p}"
    head, loop, tail = s[:x], s[x : x + y], s[x + y :]
    for i in pitfall["pump"]:
        if not member(language, head + loop * i + tail):
            return f"pumping with i = {i} on that split leaves the language"
    return None
