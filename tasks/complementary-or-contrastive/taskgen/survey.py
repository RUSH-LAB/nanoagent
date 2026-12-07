"""Lists the student's 20 frozen datasets: distribution, fitting rules, minimal pairs and each blank's predictions.
Run from the worktree."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "tasks/complementary-or-contrastive/verifiers"))
from rules import consistent_predictions, fitting_rules, minimal_pairs  # noqa: E402

DATA = json.loads((Path.cwd() / "submissions/complementary-or-contrastive/src/plugin/data/datasets.json").read_text(encoding="utf-8"))
for entry in DATA:
    a, b = entry["target_sounds"]
    forms = [word["form"] for word in entry["words"]]
    pairs = minimal_pairs(forms, a, b)
    rules = [(e.value, s, o) for e, s, o in fitting_rules(forms, a, b)]
    blanks = [sorted(consistent_predictions(forms, a, b, blank["form"])) for blank in entry["blanks"]]
    print(entry["dataset_id"], a, b, entry["distribution"], entry.get("rule", {}), "pairs", len(pairs), "fits", rules, "blanks", blanks, len(forms))
