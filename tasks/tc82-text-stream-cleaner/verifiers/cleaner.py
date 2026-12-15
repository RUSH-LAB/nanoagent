"""A case's shards cleaned as its pipeline config says, by the skill's rules, and the check of a run against them."""

import json
import re
from fractions import Fraction
from pathlib import Path

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"
POST = re.compile(r"\[[^\]]*\] @\S+?: (.*)")
QUOTES = str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"'})


def words(path: Path) -> set[str]:
    lines = (line.strip() for line in path.read_text(encoding="utf-8").splitlines())
    return {line.lower() for line in lines if line and not line.startswith("#")}


def clean(text: str, config: dict, stopwords: set[str], protected: set[str]) -> str:
    contractions = {key.lower(): value for key, value in config["contractions"].items()}
    for step in config["steps"]:
        if step == "strip_urls":
            text = re.sub(r"https?://\S*", "", text, flags=re.I)
        elif step == "strip_mentions":
            text = re.sub(r"@[A-Za-z0-9_]+", "", text)
        elif step == "strip_hashtags":
            text = re.sub(r"#[A-Za-z0-9_]+", "", text)
        elif step == "unhash":
            text = re.sub(r"#(?=[A-Za-z0-9_])", "", text)
        elif step == "normalize_quotes":
            text = text.translate(QUOTES)
        elif step == "lowercase":
            text = text.lower()
        elif step == "strip_punctuation":
            text = "".join(char if char.isalnum() or char == "'" or char.isspace() else " " for char in text)
        elif step == "expand_contractions":
            text = " ".join(token if token.lower() in protected else contractions.get(token.lower(), token) for token in text.split())
        elif step == "remove_stopwords":
            text = " ".join(token for token in text.split() if token.lower() in protected or token.lower() not in stopwords)
        else:
            raise ValueError(f"unknown step {step!r}")
    return " ".join(text.split())


def reduction(before: int, after: int) -> str:
    if not before:
        return "0.0"
    tenths = Fraction(1000 * (before - after), before) + Fraction(1, 2)
    whole = tenths.numerator // tenths.denominator
    return f"{whole // 10}.{whole % 10}"


def line(name: str, posts: int, kept: int, before: int, after: int) -> str:
    return f"{name}: {posts} posts, {kept} kept, {before} tokens to {after}, {reduction(before, after)}% fewer"


def expected(case: str) -> dict:
    folder = CASES / case
    config = json.loads((folder / "pipeline_config.json").read_text(encoding="utf-8"))
    stopwords, protected = words(folder / config["stopwords"]), words(folder / config["protected_terms"])
    answer, files, totals = [], {}, [0, 0, 0, 0]
    for name in config["shards"]:
        texts = [found.group(1) for raw in (folder / name).read_text(encoding="utf-8").splitlines() if (found := POST.fullmatch(raw))]
        cleaned = [clean(text, config, stopwords, protected) for text in texts if not (config["drop_reposts"] and text.startswith("RT @"))]
        kept = [text for text in cleaned if text]
        counts = [len(texts), len(kept), sum(len(text.split()) for text in texts), sum(len(text.split()) for text in kept)]
        totals = [total + count for total, count in zip(totals, counts)]
        answer.append(line(name, *counts))
        files[f"{config['output_dir']}/{name}"] = "".join(text + "\n" for text in kept)
    answer.append(line("Total", *totals))
    return {"answer": answer, "files": files}


def answer_lines(run) -> list[str] | None:
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [line.strip() for line in found[-1].splitlines() if line.strip()] if found else None


def check_cleaned(run, expected: dict, case: str) -> dict:
    workspace = Path(run) / "workspace"
    for original in sorted((CASES / case).iterdir()):
        left = workspace / original.name
        if not left.is_file() or left.read_bytes() != original.read_bytes():
            return {"correct": False, "reason": f"{original.name} was changed or removed"}
    for name, text in expected["files"].items():
        path = workspace / name
        if not path.is_file():
            return {"correct": False, "reason": f"there is no {name}"}
        got = [line.strip() for line in path.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
        for number, (have, want) in enumerate(zip(got, text.splitlines()), 1):
            if have != want:
                return {"correct": False, "reason": f"line {number} of {name} is {have!r} but should be {want!r}"}
        if len(got) != len(text.splitlines()):
            return {"correct": False, "reason": f"{name} has {len(got)} lines, not {len(text.splitlines())}"}
    lines = answer_lines(run)
    if lines is None:
        return {"correct": False, "reason": "the final reply has no <answer> block"}
    for have, want in zip(lines, expected["answer"]):
        if have != want:
            return {"correct": False, "reason": f"the answer has {have!r} where it should have {want!r}"}
    if len(lines) != len(expected["answer"]):
        return {"correct": False, "reason": f"the answer has {len(lines)} lines, not {len(expected['answer'])}"}
    return {"correct": True, "reason": f"the {len(expected['files'])} cleaned shards and the {len(lines)} answer lines are right"}
