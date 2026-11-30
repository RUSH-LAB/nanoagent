"""The plugin's fixed rules, restated here because the verifier may not import the plugin's own code.

They must agree with src/plugin/snapshot.py; tests/test_rules.py checks that they do.
"""

import hashlib
import re
from collections import Counter

from contract import Choice, Position, Slot

SNAPSHOT_SHA256 = "810a82bef56a4712ee8157f9a2059b2afce37a798b2f4cd376939e511556f9f9"
BATCHES = 150
NONE_PER_BATCH = 2
MAX_SAME_SLOT = 2
EXCERPT_CHARS = 400
POSITIONS = list(Position)
SLOTS = list(Slot)
# A link to another question, by its id: never shown to the model.
QUESTION_LINK = re.compile(r"(?:/questions/|/q/)\d+")
STOPWORD_TEXT = (
    "a about above after again all also am an and any are as at be been being below between both but by "
    "can could did do does doing down during each few for from further had has have having he her here hers "
    "him his how i if in into is it its itself just me more most my no nor not now of off on once only or other "
    "our out over own same she should so some such than that the their them then there these they this those "
    "through to too under until up very was we were what when where which while who whom why will with would "
    "you your"
)
STOPWORDS = frozenset(STOPWORD_TEXT.split())


def in_range(batch):
    return 0 <= batch < BATCHES


def by_hash(post_ids):
    """Post ids in the order of the SHA-256 of their decimal text: how questions and candidates are ordered."""
    return sorted(post_ids, key=lambda post_id: hashlib.sha256(str(post_id).encode("utf-8")).hexdigest())


def answer_for(original_id, candidate_ids):
    """The right choice: the slot of the original among the candidates, or none when it is left out."""
    if original_id in candidate_ids:
        return Choice(f"c{candidate_ids.index(original_id) + 1}")
    return Choice.NONE


def composition_holds(answers):
    """Exactly NONE_PER_BATCH nones, and no slot the answer more than MAX_SAME_SLOT times."""
    counts = Counter(answers)
    return counts[Choice.NONE] == NONE_PER_BATCH and all(
        n <= MAX_SAME_SLOT for choice, n in counts.items() if choice is not Choice.NONE
    )


def best_constant_accuracy(answers):
    """The accuracy of the best answer that is the same for every question: the largest count over 6."""
    return max(Counter(answers).values()) / len(answers)


def words(text):
    return set(re.findall(r"[a-z0-9]+", text.lower())) - STOPWORDS


def word_overlap(left, right):
    """Jaccard similarity of the two texts' non-stopword word sets, rounded to 2 decimals."""
    a, b = words(left), words(right)
    if not a and not b:
        return 0.0
    return round(len(a & b) / len(a | b), 2)
