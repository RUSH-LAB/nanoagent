"""The plugin's fixed rules, restated here because the verifier may not import the plugin's own code.

They must agree with src/plugin/wdc.py; tests/test_rules.py checks that they do.
"""

import re

from contract import Slot

SOURCE_SHA256 = "4adf972cc973e7ce12ab819a682b66f98708e29fa4a088aca11726a0cbd65c1b"
BATCHES = 390
DESCRIPTION_CHARS = 300
SLOTS = list(Slot)
PAIR_ID = re.compile(r"^\d+#\d+$")


def positives_in(batch):
    """How many same-product pairs batch ``batch`` holds: 2, 3 or 4."""
    return 2 + batch % 3


def in_range(batch):
    return 0 <= batch < BATCHES


def title_overlap(left, right):
    """Jaccard similarity of the two titles' word sets, rounded to 2 decimals."""
    a = set(re.findall(r"[a-z0-9]+", left.lower()))
    b = set(re.findall(r"[a-z0-9]+", right.lower()))
    if not a and not b:
        return 0.0
    return round(len(a & b) / len(a | b), 2)
