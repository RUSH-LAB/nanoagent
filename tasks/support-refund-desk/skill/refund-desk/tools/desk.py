"""The store's support desk data, shared by inbox.py, orders.py and helpcenter.py: .support/desk.bin in the folder
they run from, which holds the store's details, the inbox's threads, its orders and its help center articles."""

import json
import sys
import zlib
from pathlib import Path

DATA = Path(".support/desk.bin")


def load(path=DATA):
    """{"store": {...}, "threads": [...], "orders": {number: {...}}, "articles": [...]}."""
    if not Path(path).is_file():
        sys.exit("No support desk here: run the tool from the folder that holds .support/")
    return json.loads(zlib.decompress(Path(path).read_bytes()))
