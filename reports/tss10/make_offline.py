"""The report's offline numbers (no model call made them), as \\Off... macros in offline.tex.

    uv run reports/tss10/make_offline.py

It reads offline/*.json beside it (copies of the files report_tables/make_tables.py reads: the gate, exact against
sketched structures, the held-out handbooks, random selection at equal size, and the proxy token counts; and
quarantine_429.json and quarantine_err2.json, the folder names of the runs that ended in a provider error and were
moved out of outputs/ and re-run: the first batch of gpt-oss 429s, then the later 429s and three 402s of pi) and
gate/deciding_lines.json. offline/comparison_threshold.json and comparison_gpt_threshold.json are the comparison.json and
comparison_gpt.json of the pre-registered design, in which a handbook under 3,500 words was sent whole (saved before the
rule was removed and those runs were moved out); their overall and group numbers become \\OffThr... and \\OffThrGpt...
macros. A share is printed as a percent to 1 place, a count whole.
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILTERS = {"air_price": "Ap", "veto": "V", "reasons": "R", "nonair": "N", "air": "A"}


def load(name: str):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def percent(share: float) -> str:
    return f"{100 * share:.1f}"


def numbers() -> dict[str, str]:
    out: dict[str, str] = {}
    gate = {mode["mode"]: mode for mode in load("offline/gate.json")}
    for mode, name in {"bloom": "Bloom", "air": "Air"}.items():
        out |= {f"Gate{name}Kept": str(gate[mode]["cases_kept"]), f"Gate{name}SentLarge": percent(gate[mode]["share_sent_large"]), f"Gate{name}SentAll": percent(gate[mode]["share_sent"])}
    out["GateCases"] = str(gate["bloom"]["cases"])
    out["GateFacts"] = str(sum(len(task["facts"]) for task in load("gate/deciding_lines.json")["tasks"].values()))
    sketch = load("offline/t1_exact_vs_sketch.json")
    for key, name in FILTERS.items():
        size = sketch["filter_sizes"][key]
        out |= {f"Filter{name}Stems": str(size["stems"]), f"Filter{name}Bits": f"{size['bits_m']:,}", f"Filter{name}Hashes": str(size["hashes_k"])}
    out |= {"SketchWidth": f"{sketch['count_min']['width']:,}", "SketchDepth": str(sketch["count_min"]["depth"]),
            "ExactUnitsDiffering": str(sketch["variants"]["exact sets+exact counts"]["units_differing"]),
            "ExactKept": str(sketch["variants"]["exact sets+exact counts"]["cases_kept"])}
    held = load("offline/t3_heldout.json")["modes"]
    for mode, name in {"bloom, without ipa-travel": "Bloom", "air, without ipa-travel": "Air"}.items():
        out |= {f"Held{name}Sent": percent(held[mode]["share_sent"]), f"Held{name}DroppedWholly": str(held[mode]["dropped_wholly"]), f"Held{name}DroppedAny": str(held[mode]["dropped_any"])}
    out |= {"HeldHandbooks": str(held["bloom, without ipa-travel"]["handbooks"]), "HeldLarge": str(held["bloom, without ipa-travel"]["large"]), "HeldRanges": str(held["bloom, without ipa-travel"]["cited_ranges"])}
    drop = load("offline/t4_random_drop.json")
    out |= {"RandomSeeds": f"{drop['seeds']:,}", "RandomCases": str(drop["modes"]["bloom"]["cases"]), "RandomBloomKept": str(drop["modes"]["bloom"]["mode_cases_kept"]),
            "RandomMeanKept": f"{drop['modes']['bloom']['random_mean_cases_kept']:.1f}", "RandomAllKept": percent(drop["modes"]["bloom"]["random_p_all_kept"]),
            "RandomAirKept": str(drop["modes"]["air"]["mode_cases_kept"]), "RandomAirMeanKept": f"{drop['modes']['air']['random_mean_cases_kept']:.1f}"}
    tokens = load("offline/t5_tokens.json")
    out |= {"ProxyBloomLarge": percent(tokens["totals_large"]["o200k_base"]["bloom/full"]), "ProxyAirLarge": percent(tokens["totals_large"]["o200k_base"]["air/full"]),
            "ProxyBloomAll": percent(tokens["totals_all"]["o200k_base"]["bloom/full"])}
    for file, name in {"quarantine_429": "Quarantined", "quarantine_err2": "Requarantined"}.items():
        moved = load(f"offline/{file}.json")
        out[name] = str(len(moved))
        for harness in ("codex", "pi", "nanoagent", "nanoagent-bloom", "nanoagent-air", "nanoagent-nohandbook"):
            out[f"{name}{''.join(word.capitalize() for word in harness.split('-'))}"] = str(sum(f"--harness-{harness}--harness-version-" in run for run in moved))
    for file, name in {"comparison_threshold": "Thr", "comparison_gpt_threshold": "ThrGpt"}.items():
        old = load(f"offline/{file}.json")["numbers"]
        for key, value in old.items():
            if key.startswith(("All", "Large", "Small", "Verdict", "MarginMet")) or any(key == f"{arm}{end}" for arm in ("Nanoagent", "NanoagentBloom", "NanoagentAir", "NanoagentNohandbook")
                                                                                          for end in ("Right", "Runs", "Version", "LargeShare", "LargeAccuracyCase")):
                out[f"{name}{key}"] = shown(key, value)
    return out


def shown(name: str, value) -> str:
    """A number of a saved comparison as make_comparison.text prints it."""
    if isinstance(value, str):
        return value.replace("_", "\\_")
    if isinstance(value, int):
        return f"{value:,}"
    if name.endswith("SignP"):
        return f"{value:.3g}"
    return f"{value:.1f}"


def main() -> None:
    lines = [f"\\newcommand{{\\Off{name}}}{{{value}}}" for name, value in numbers().items()]
    (HERE / "offline.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote offline.tex ({len(lines)} macros) in {HERE}")


if __name__ == "__main__":
    main()
