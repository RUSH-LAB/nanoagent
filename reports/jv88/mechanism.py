"""How the comparison's runs inspected their workspace, read from their transcripts: the mechanism behind the results.

    uv run --with matplotlib reports/jv88/mechanism.py

It reads the runs make_numbers.py counts, all of them, and stands apart from the benchmark's scoring: it changes no result
and decides no prediction. It writes, beside it:

    mechanism.csv              every measure of every run
    mechanism_numbers.tex      a macro for every number the report may state
    mechanism.tex              the mechanism table and the paired differences
    mechanism_exploratory.tex  the other exploratory analyses

The rules are those the comparison was made with, kept as they were for the tools Pi offers; another tool fails the script.

Predefined, in the methodology's version 2, frozen after Pi's first trial and before the first run of a variant:
  opening       the initial inspection: the leading model calls whose tool calls all only inspect, up to the first that
                computes, writes, strays from the workspace or calls no tool. The added tool's call inspects. A script the
                rules can't tell from its text counts as work, so inspections tend to look shorter than they are
  later         the subsequent model calls: all those after the opening
  skill_at      the model call that first names the skill's file
  tool_at       the model call that first used the added tool; tool_late: every starting file already stood on screen
  omitted       the files the tool's first reply left out, and those of them a later call names (omitted_read)
  again         tool calls that print lines of a file, a database's schema or the skill after its whole content was shown
  block         the answer block: whole in the last reply, open (no end), earlier (in another message only) or none
  files_left    of the files the case asks for, those that stand in the workspace
Exploratory, in the same methodology:
  shown_after   the model call after which every starting file had been shown whole, a database by its schema and not its rows
  opening_input the input tokens of the opening
Exploratory, with rules of their own, frozen after the four smoke runs and before the other 396 runs. They judge what the
tool results show, not how a command is written:
  structure_at  the model call after which every line of every text file and every table's schema had been displayed, whether
                or not any row had; sample_at: and a row of every database; everything_at: and every row
  ended_by_look the call the rules above took for work, ending the opening, displayed starting content for the first time
Nothing here is post hoc. The post hoc analyses are make_numbers.py's, named so in sensitivity.tex.
"""

import csv
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable
from functools import cache
from pathlib import Path
from statistics import correlation, fmean, median

from make_numbers import HERE, Comparison, ReportConfig, Row, against, between, case_means, effect, late, macro, middle, note, of, runs, show, span, table, transcript, trials
from slimconfig import load_config

import plugins
from proxy import answer, reported

Call = dict[str, object]

LOOK = {"skill", "locate", "inputs", "probe", "invalid", "tool"}
LOCATE, PRINT = {"ls", "find", "stat", "file", "pwd", "tree", "du", "rg"}, {"cat", "head", "tail", "sed", "grep", "nl", "wc", "xxd", "sqlite3", "cut", "less", "more"}
IGNORE = {"cd", "echo", "true", "for", "do", "done", "if", "then", "fi", "set", "export", "exit", "printf", ""}
RAW_SQL = re.compile(r"^\s*(?:SELECT [\w\s,*]*\bFROM sqlite_master\b.*|PRAGMA .*|SELECT \* FROM .*|SELECT COUNT\(\*\) FROM \S*|SELECT (\w+), ?COUNT\(\*\)(?: \w+)? FROM \w+ GROUP BY (?:\1|1))\s*;?\s*$", re.I | re.S)
UNKNOWN = re.compile(r"unsupported call:|No such tool available|unknown tool|Tool \S+ not found|tool .{0,40}does not exist", re.I)
PYTHON = r"python3?(?:\s+-[A-Za-z]+)*"
INLINE = PYTHON.replace("*", "*?") + r"\s+-c\s+"
HEREDOC = PYTHON + r"(?:\s+-)?\s*<<\s*['\"]?(\w+)['\"]?\n(.*?)\n\1"
OMITTED = re.compile(r"^=== (.*) \([^\n]*omitted: [^\n]*\) ===$", re.M)
# Between two values of a table's row: a comma, bar, semicolon or blanks, maybe quotes, maybe the next column's name.
GAP = r"""['"]?(?:\s*[,|;\t]\s*|\s+)(?:['"]?[A-Za-z_]\w*['"]?\s*[:=]\s*)?['"]?"""
PAIRED = {
    "opening": ("Mechanism", "Initial inspection, model calls", "predefined"),
    "later": ("Mechanism", "Subsequent model calls", "predefined check, without an interval"),
    "again": ("Mechanism", "Tool calls that read something again", "predefined"),
    "structure_at": ("Screen", "Model call by which all texts and schemas were displayed, rows excluded", "exploratory, files on screen"),
}
REACHED = {"structure_at": "Every text whole, every schema (rows excluded)", "sample_at": "and at least one row of every database", "everything_at": "and every row of every database"}


# What a tool call does ------------------------------------------------------------------------------------------------


def python_label(code: str) -> str:
    """A script whose SQL only shows the database as it is prints the inputs; any other works."""
    sql = [next(g for g in m if g) for m in re.findall(r"'''(.*?)'''|\"\"\"(.*?)\"\"\"|\"((?:SELECT|PRAGMA)[^\"]*)\"|'((?:SELECT|PRAGMA)[^']*)'|\"(WITH [^\"]*)\"", code, re.S | re.I) if any(m)]
    return "inputs" if sql and "open(" not in code and all(RAW_SQL.match(s.replace("\\'", "'")) for s in sql) else "work"


def shell_labels(text: str) -> set[str]:
    text = re.sub(r"\bwhich [\w ]+|\bcommand -v [\w ]+|\bpython3? (?:--version|-V)\b", "PROBE", text)
    scripts = [code for _, code in re.findall(HEREDOC, text, re.S)]
    scripts += [code.replace('\\"', '"') for code in re.findall(INLINE + r'"((?:\\.|[^"\\])*)"', text, re.S)] + re.findall(INLINE + r"'([^']*)'", text, re.S)
    found = {python_label(code) for code in scripts}
    shell = re.sub(HEREDOC, "", text, flags=re.S)
    shell = re.sub(INLINE + r'"(?:\\.|[^"\\])*"', "", shell, flags=re.S)
    shell = re.sub(INLINE + r"'[^']*'", "", shell, flags=re.S)
    if re.search(r"cat\s*>|<<|python3?\s+\S", shell):
        return found | {"work"}
    bare = re.sub(r"'[^']*'|\"[^\"]*\"", "Q", shell)
    for piece in re.split(r"[;|&\n()]+|\$\(", bare):
        words = [w for w in piece.split() if w not in ("do", "then", "!", "{", "}", "time", "command")]
        word = words[0] if words else ""
        if word == "PROBE":
            found.add("probe")
        elif word in PRINT:
            found.add("skill" if "/skills/" in piece or "SKILL.md" in piece or (re.search(r"/skills/|SKILL\.md", text) and "Q" in piece) else "inputs")
        elif word in LOCATE:
            found.add("skill" if "/skills" in piece else "locate")
        elif word in ("sort", "uniq", "awk"):
            found |= set() if "locate" in found else {"work"}
        elif word not in IGNORE and not re.match(r"^(\d*[<>]|Q|\w+=|#|-)", word):
            found.add("work")
    if {"locate", "inputs"} <= found and not re.search(r"\b(cat|sqlite3|xxd|nl)\b|(?:^|[;&\n]\s*)(?:head|tail|sed|grep|wc)\b", bare):
        found.remove("inputs")  # `find | head` lists, it doesn't read
    return found


@cache
def outside(checkout: Path) -> tuple[re.Pattern, re.Pattern, re.Pattern]:
    """What names the run's workspace, what reaches for the benchmark's own files or a folder above the checkout, and what
    reaches for the run's folder above its workspace."""
    name, above = re.escape(checkout.name), "|".join(re.escape(str(folder)) for folder in (checkout, *checkout.parents))
    return (
        re.compile(rf"{re.escape(str(checkout))}/outputs/task-[^/\s\"']+/workspace"),
        re.compile(rf"raw/(?:model|pi|claude|dsh|hermes|codex)|calls\.jsonl|\.request\.json|{name}/benchmark|\bbenchmark/|(?:find|grep|ls|rg)\b[^|;&\n]*\s(?:{above}|/opt|/srv|/var|/tmp|/root)(?:\s|$)|taskbench(?:\s|$)|bash_history"),
        re.compile(rf"{name}/outputs|(?:^|[\s;&|])(?:cd|ls|find|cat|grep|head|tail|tree|du)\b[^|;&\n]*\s\.\.(?:/|\s|$|;|&)"),
    )


def labels(name: str, arguments: dict, result: str, checkout: Path, tool: str) -> set[str]:
    if name == tool and result.startswith("Files in the workspace: "):
        return {"tool", "inputs", "locate"}
    if UNKNOWN.search(result[:400]):
        return {"invalid"}
    workspace, out, above = outside(checkout)
    path, command = (workspace.sub("WORKSPACE", str(arguments.get(key) or "")) for key in ("path", "command"))
    if name == "bash":
        found = shell_labels(command)
        return found | {"strayed"} if out.search(command) or (above.search(command) and {"locate", "inputs"} & found) else found
    if name == "read":
        return {"strayed"} if out.search(path) or above.search(path) else {"skill"} if "/skills/" in path or "SKILL.md" in path else {"inputs"}
    if name in ("write", "edit"):
        return {"strayed"} if out.search(path) else {"work"}
    if name == tool:
        return {"work"}
    raise ValueError(f"the rules don't cover the tool {name}")


def tool_calls(entries: list[dict], folder: Path, tool: str) -> list[Call]:
    """The run's tool calls in order. Their commands hold the paths of the computer that made the run, which the run's own
    record names, so the rules read them the same on any other."""
    prompt = next(entry["content"] for entry in entries if entry["type"] == "system_prompt_modified_by_harness")
    checkout = Path(re.search(rf"Current working directory: (\S+)/outputs/{re.escape(folder.name)}/workspace", prompt)[1])
    results = {entry["tool_call_id"]: entry["content"] for entry in entries if entry["type"] == "tool_result"}
    made = []
    for entry in entries:
        if entry["type"] == "assistant_tool_call":
            name, arguments, result = entry["content"]["name"], entry["content"]["arguments"], results[entry["tool_call_id"]]
            made.append({"model_call": entry["model_call"], "arguments": arguments, "result": result, "labels": labels(name, arguments, result, checkout, tool)})
    return made


# What a run had seen --------------------------------------------------------------------------------------------------


def flat(text: str) -> list[str]:
    return [re.sub(r"\s+", " ", line).strip() for line in text.splitlines() if line.strip()]


@cache
def given(task: str, case: str) -> tuple[dict[str, str], dict[str, Path], str]:
    """The case's starting text files, its databases and the task's skill."""
    texts, databases = {}, {}
    for name, source in json.loads((plugins.TASKS / task / f"use-cases/{case}.json").read_text(encoding="utf-8"))["files"].items():
        path = plugins.TASKS / task / source
        if path.suffix == ".db":
            databases[name] = path
        else:
            texts[name] = path.read_text(encoding="utf-8-sig")
    return texts, databases, next((plugins.TASKS / task / "skill").glob("*/SKILL.md")).read_text(encoding="utf-8")


def read_tables(path: Path) -> dict[str, tuple[list[tuple], list[tuple]]]:
    """Each table's columns as PRAGMA table_info gives them, and its rows."""
    with sqlite3.connect(f"file:{path}?mode=ro", uri=True) as db:
        tables = [name for (name,) in db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        return {name: (db.execute(f'PRAGMA table_info("{name}")').fetchall(), db.execute(f'SELECT * FROM "{name}"').fetchall()) for name in tables}


def shown_and_again(task: str, case: str, calls: list[Call]) -> tuple[int | None, int]:
    """By the methodology's rules: the model call after which every starting file had been shown whole, and the tool calls that
    printed something again after that."""
    texts, databases, skill = given(task, case)
    wholes = texts | {"SKILL.md": re.sub(r"^---\n.*?\n---\n", "", skill, flags=re.S)}
    schemas = {name: read_tables(path) for name, path in databases.items()}
    seen, again, screen = {}, 0, ""
    for call in calls:
        command, result, done = " ".join(str(value) for value in call["arguments"].values()), call["result"], call["labels"]
        if result.lstrip().startswith("{"):  # taken for a result wrapped in JSON, with its line breaks and quotes escaped
            result = result.replace("\\n", "\n").replace('\\"', '"').replace("\\t", "\t")
        if {"strayed", "invalid"} & done:
            continue
        screen += "\n" + result
        have, repeated = "\n".join(flat(result)), False
        for name, whole in wholes.items():
            base = Path(name).name
            named = base in command or (name == "SKILL.md" and done == {"skill"}) or any(Path(base).match(pattern) for pattern in re.findall(r"\*\.\w+", command))
            if name in seen:
                repeated |= bool({"inputs", "skill"} & done) and named and any(line in have for line in flat(whole) if len(line) > 5)
            elif all(line in have for line in flat(whole)):
                seen[name] = call["model_call"]
        for name, tables in schemas.items():
            if name in seen:
                repeated |= "inputs" in done and "CREATE TABLE" in result
            elif all(re.search(rf"CREATE TABLE \W{{0,3}}{table}\b", screen) for table in tables) or ("table_info" in command and all(column[1] in result for columns, _ in tables.values() for column in columns)):
                seen[name] = call["model_call"]
        again += repeated
    return last(([*texts, *databases], seen)), again


def last(*found: tuple[Iterable[str], dict[str, int]]) -> int | None:
    """The model call by which each group's every name was there, None if one never was."""
    calls = [at.get(name) for names, at in found for name in names]
    return None if None in calls else max(calls)


@cache
def patterns(task: str, case: str) -> tuple[dict[str, set[str]], dict[str, set[str]], dict[str, dict[str, tuple[list[re.Pattern], list[re.Pattern]]]]]:
    """Each starting text file's lines, and those of its own: longer than 5 characters and in no other starting file and not
    in the skill. Each database's tables: every column beside its type, and each row as any common way prints it, every value
    whole and in the table's order on one line."""
    texts, databases, skill = given(task, case)
    lines = {name: flat(text) for name, text in texts.items()}
    own = {}
    for name in lines:
        elsewhere = "\n".join([*flat(skill), *(line for other in lines if other != name for line in lines[other])])
        own[name] = {line for line in lines[name] if len(line) > 5 and line not in elsewhere}

    def row(values: tuple) -> re.Pattern:
        return re.compile(r"(?<![\w.])" + GAP.join(r"(?:None|NULL|null|nan|NaN|)" if value is None else re.escape(str(value)) for value in values) + r"(?![\w.]*\w)")

    tables = {name: {table: ([re.compile(rf"(?<!\w){re.escape(column[1])}{GAP}{re.escape(column[2])}") for column in columns], [row(values) for values in rows]) for table, (columns, rows) in read_tables(path).items()} for name, path in databases.items()}
    return {name: set(found) for name, found in lines.items()}, own, tables


def on_screen(task: str, case: str, calls: list[Call], opening: int) -> Row:
    """By the rules of files on screen: when the starting files had been displayed, and how many were in the end."""
    texts, own, databases = patterns(task, case)
    whole, schema, sample, every = {}, {}, {}, {}
    lines, tables, rows = defaultdict(set), defaultdict(set), defaultdict(set)
    omitted, showed = set(), []  # the files the tool left out; the calls that displayed starting content for the first time
    for call in calls:
        at, result, new = call["model_call"], call["result"], False
        have = "\n".join(flat(result))
        omitted |= {name for name in [*texts, *databases] if re.search(rf"^=== {re.escape(name)} \([^\n]*omitted", result, re.M)}
        for name in texts:
            more = {line for line in texts[name] - lines[name] if line in have}
            new |= bool(more & own[name])
            lines[name] |= more
            if lines[name] == texts[name]:
                whole.setdefault(name, at)
        # Two databases of a case can hold the same tables: a call that names one of them shows that one.
        named = [name for name in databases if Path(name).name in result + " ".join(str(value) for value in call["arguments"].values())]
        for name in named or databases:
            for title, (columns, found) in databases[name].items():
                if title not in tables[name] and (re.search(rf"CREATE TABLE \W{{0,3}}{title}\b", result) or all(column.search(result) for column in columns)):
                    tables[name].add(title)
                    new = True
                more = {(title, number) for number, row in enumerate(found) if (title, number) not in rows[name] and row.search(result)}
                new |= bool(more)
                rows[name] |= more
            if len(tables[name]) == len(databases[name]):
                schema.setdefault(name, at)
            if rows[name]:
                sample.setdefault(name, at)
            if len(rows[name]) == sum(len(found) for _, found in databases[name].values()):
                every.setdefault(name, at)
        if new:
            showed.append(call)
    structure = (texts, whole), (databases, schema)
    return {
        "structure_at": last(*structure), "sample_at": last(*structure, (databases, sample)), "everything_at": last(*structure, (databases, every)),
        "texts": len(texts), "texts_whole": len(whole), "databases": len(databases), "schemas": len(schema), "omitted_whole": len(omitted & (whole | every).keys()),
        "ended_by_look": any(call["model_call"] == opening + 1 and not call["labels"] <= LOOK for call in showed),
    }


# A run ----------------------------------------------------------------------------------------------------------------


def measured(result: dict, tool: str) -> Row:
    folder, task, case = result["folder"], result["run"]["task"], result["run"]["case"]
    entries = transcript(result)["entries"]
    calls = tool_calls(entries, folder, tool)
    by_call = defaultdict(list)
    for call in calls:
        by_call[call["model_call"]].append(call)
    opening = 0
    while opening + 1 in by_call and all(call["labels"] <= LOOK for call in by_call[opening + 1]):
        opening += 1
    tokens = 0
    for line in (folder / "raw/model/calls.jsonl").read_text(encoding="utf-8").splitlines():
        made = json.loads(line)
        if made["status"] < 300 and made["call"] <= opening:
            tokens += reported(made["path"].split("?")[0], *answer(made, (folder / f"raw/model/{made['call']:03d}.response").read_bytes()))["prompt_tokens"]

    shown_after, again = shown_and_again(task, case, calls)
    used = [number for number, call in enumerate(calls) if "tool" in call["labels"]]
    first = calls[used[0]] if used else None
    omitted = OMITTED.findall(first["result"]) if first else []
    afterwards = " ".join(json.dumps(call["arguments"]) for call in calls[used[0] + 1 :]) if used else ""

    expected, final = result["result"]["expected"], result["result"]["final_message"] or ""
    in_reply = isinstance(expected, list) or set(expected) == {"answer", "files"}
    wanted = [] if isinstance(expected, list) else expected["files"] if in_reply else expected
    whole = re.compile(r"<answer>.*?</answer>", re.S)
    earlier = any(whole.search(entry["content"]) for entry in entries if entry["type"] == "assistant_message")
    block = "whole" if whole.search(final) else "open" if "<answer>" in final else "earlier" if earlier else "none"
    return {
        "opening": opening, "later": result["efficiency"]["model_calls"] - opening, "opening_input": tokens, "shown_after": shown_after, "again": again,
        "skill_at": next((call["model_call"] for call in calls if "SKILL.md" in json.dumps(call["arguments"])), None),
        "tool_uses": len(used), "tool_at": first and first["model_call"], "tool_late": bool(first and shown_after and shown_after < first["model_call"]),
        "omitted": len(omitted), "omitted_read": sum(Path(name).name in afterwards for name in omitted),
        "block": block, "block_wanted": in_reply, "block_whole": in_reply and block == "whole",
        "files_wanted": len(wanted), "files_left": sum((folder / "workspace" / name).exists() for name in wanted),
    } | on_screen(task, case, calls, opening)


# Tables and numbers ---------------------------------------------------------------------------------------------------


def decimal(value: float, signed: bool = False) -> str:
    return show("calls", value, signed)


def reached(rows: list[Row], measure: str) -> list[Row]:
    return [row for row in rows if row[measure] is not None]


def steps(rows: list[Row], measure: str) -> list[int]:
    """How many runs had the measure at 1, 2, 3, and 4 or more."""
    found = Counter(min(4, row[measure]) for row in reached(rows, measure))
    return [found[step] for step in range(1, 5)]


def paired(c: Comparison, rows: list[Row], measure: str) -> list[tuple[tuple[str, str], dict[str, float], tuple[float, float] | None]]:
    """The measure's contrasts, each with its effect and 95% interval. The frozen analysis compares the subsequent model calls
    with the baseline's only and by their mean alone, so no more is given of them here."""
    there = reached(rows, measure)
    if measure == "later":
        return [(contrast, effect(there, contrast, measure), None) for contrast in c.contrasts if contrast[1] == c.baseline]
    return [(contrast, effect(there, contrast, measure), span(c, there, contrast, measure)) for contrast in c.contrasts]


def rank_correlation(one: list[float], other: list[float]) -> float:
    def ranks(values: list[float]) -> list[float]:
        return [sum(v < value for v in values) + (values.count(value) - 1) / 2 for value in values]

    return correlation(ranks(one), ranks(other))


def mechanism(c: Comparison, rows: list[Row]) -> str:
    groups = [of(rows, harness) for harness in c.harnesses]

    def mean(measure: str, how: str = "calls") -> list[str]:
        return [show(how, fmean(row[measure] for row in group)) for group in groups]

    def count(fits: Callable[[Row], bool]) -> list[str]:
        return [f"{sum(map(fits, group))}/{len(group)}" for group in groups]

    def part(some: str, whole: str, sign: str = "/") -> list[str]:
        return [f"{sum(row[some] for row in group)}{sign}{sum(row[whole] for row in group)}" for group in groups]

    cells = [
        "Predefined: secondary measurements and the mechanism check",
        ["Initial inspection, model calls", *mean("opening")],
        ["Subsequent model calls", *mean("later")],
        ["Total model calls (primary)", *mean("calls")],
        ["Runs that used the added tool", *count(lambda row: row["tool_uses"] > 0)],
        [r"\quad in the first model call", *count(lambda row: row["tool_at"] == 1)],
        ["Times the tool left a file out / it was read later", *part("omitted", "omitted_read", " / ")],
        ["Runs that opened the skill", *count(lambda row: row["skill_at"] is not None)],
        [r"\quad in the first model call", *count(lambda row: row["skill_at"] == 1)],
        ["Runs that read something again", *count(lambda row: row["again"] > 0)],
        ["Answer block whole, where the reply holds the answer", *part("block_whole", "block_wanted")],
        ["Requested files there, where files hold the answer", *part("files_left", "files_wanted")],
        "Exploratory in the same methodology",
        ["Initial inspections of 1 / 2 / 3 / 4 or more calls", *[" / ".join(map(str, steps(group, "opening"))) for group in groups]],
        ["All texts and schemas (rows excluded) after the first call", *count(lambda row: row["shown_after"] == 1)],
        ["Input tokens of the initial inspection", *mean("opening_input", "input")],
        "Exploratory: files on screen, defined after four smoke runs and before the other 396 runs",
        ["All texts and schemas (rows excluded) after the first call", *count(lambda row: row["structure_at"] == 1)],
        [r"\quad the model call it took, where reached", *[decimal(fmean(row["structure_at"] for row in reached(group, "structure_at"))) for group in groups]],
        ["Text files displayed whole in the end", *part("texts_whole", "texts")],
        ["Database schemas displayed in the end", *part("schemas", "databases")],
        ["Inspections ended by a call that still displayed something new", *count(lambda row: row["ended_by_look"])],
    ]
    parts = [table("The mechanism: means per run, and counts out of all runs, replies or files", "lrrr", ["", *c.harnesses], cells)]
    omitted = defaultdict(list)
    for row in rows:
        if row["omitted"]:
            omitted[row["harness"], *row["key"]].append(str(row["trial"]))
    left = "; ".join(f"{harness} on {task} {case}, trials {', '.join(made)}" for (harness, task, case), made in omitted.items())
    parts.append(note(f"The tool gives a database's schema and never its rows, so the two first-call measures count schemas only; the exploratory tables count rows apart. The tool left a file out in these runs only: {left}."))
    cells = []
    for measure, (_, name, status) in PAIRED.items():
        cells.append(f"{name} ({status})")
        for contrast, e, interval in paired(c, rows, measure):
            cells.append([against(contrast), decimal(e["difference"], True), *([between("calls", interval), f"{e['fewer']} / {e['same']} / {e['more']}"] if interval else ["--", "--"])])
    parts.append(table("The mechanism: paired differences per run", "lrcc", ["", "Mean difference", r"95\% interval", "Cases fewer/same/more"], cells))
    return "\n".join(parts)


def exploratory(c: Comparison, rows: list[Row]) -> str:
    cells = []
    for harness in c.harnesses:
        group = of(rows, harness)
        cells.append(harness)
        for measure, name in REACHED.items():
            there = reached(group, measure)
            cells.append([name, *map(str, steps(group, measure)), str(len(group) - len(there)), decimal(fmean(row[measure] for row in there))])
    parts = [table("Exploratory, files on screen: the model call after which the starting files had been displayed (runs)", "lrrrrrr", ["", "1", "2", "3", "4 or later", "Never", "Mean, where reached"], cells)]

    long, shorter = [], []
    start = {row["key"]: row["opening"] for row in of(rows, c.baseline) if row["trial"] == 1}
    for harness in (c.prompt, c.tool):
        saved = {measure: {key: value - case_means(late(rows), harness, measure)[key] for key, value in case_means(late(rows), c.baseline, measure).items()} for measure in ("calls", "input")}
        long.append(harness)
        for name, keys in (("2 or fewer", [key for key in start if start[key] <= 2]), ("3", [key for key in start if start[key] == 3]), ("4 or more", [key for key in start if start[key] >= 4])):
            long.append([name, str(len(keys)), decimal(fmean(saved["calls"][key] for key in keys), True), *[form("input", how(saved["input"][key] for key in keys), True) for how, form in ((fmean, show), (median, middle))]])
        long.append(["Rank correlation", str(len(start)), *[decimal(rank_correlation(list(start.values()), [saved[measure][key] for key in start]), True) for measure in ("calls", "input")], ""])

        difference = {measure: {key: case_means(rows, harness, measure)[key] - value for key, value in case_means(rows, c.baseline, measure).items()} for measure in ("opening", "calls", "input")}
        keys = [key for key, value in difference["opening"].items() if value < 0]
        shorter.append([harness, str(len(keys)), *[str(sum(difference[measure][key] < 0 for key in keys)) for measure in ("calls", "input")], decimal(rank_correlation(*(list(difference[measure].values()) for measure in ("opening", "input"))), True)])
    parts.append(table(f"Exploratory: saved per run in trials 2 and 3, by the length of the initial inspection of {c.baseline} in trial 1", "lrrrr", ["Model calls of that inspection", "Cases", "Calls saved", "Input saved", "Input saved, median"], long))
    parts.append(table(f"Exploratory: the cases inspected in fewer model calls than with {c.baseline}, and their whole runs", "lrrrr", ["", "Cases", "of them fewer calls", "of them less input", "Rank correlation, inspection and input"], shorter))
    return "\n".join(parts)


def numbers(config: ReportConfig, rows: list[Row]) -> str:
    """\\MechanismPiOpening for a configuration, \\MechanismSqlQueryRepairPiOpening for a task's, and for a contrast
    \\MechanismPiBriefingVsPiOpeningDifference; \\ScreenPiStructureFirstCall and the like for files on screen."""
    c = config.comparison
    lines = []

    def put(status: str, prefix: tuple[str, ...], named: dict[str, object]) -> None:
        lines.extend(f"\\newcommand{{\\{macro(*prefix, key)}}}{{{value}}} % {status}\n" for key, value in named.items())

    for harness in c.harnesses:
        g = of(rows, harness)
        put("predefined", ("Mechanism", harness), {
            "Opening": decimal(fmean(row["opening"] for row in g)), "OpeningMedian": f"{median(row['opening'] for row in g):g}", "Later": decimal(fmean(row["later"] for row in g)),
            "ToolRuns": sum(row["tool_uses"] > 0 for row in g), "ToolFirstCall": sum(row["tool_at"] == 1 for row in g), "ToolLate": sum(row["tool_late"] for row in g), "FilesOmitted": sum(row["omitted"] for row in g), "OmittedRead": sum(row["omitted_read"] for row in g),
            "SkillRuns": len(reached(g, "skill_at")), "SkillFirstCall": sum(row["skill_at"] == 1 for row in g), "AgainRuns": sum(row["again"] > 0 for row in g), "Again": decimal(fmean(row["again"] for row in g)),
            "AnswerBlocks": sum(row["block_whole"] for row in g), "AnswerBlocksWanted": sum(row["block_wanted"] for row in g), "AnswerFiles": sum(row["files_left"] for row in g), "AnswerFilesWanted": sum(row["files_wanted"] for row in g),
        })
        put("predefined", ("Mechanism",), {f"{task} {harness} Opening": decimal(fmean(row["opening"] for row in g if row["task"] == task)) for task in config.tasks})
        put("exploratory", ("Mechanism", harness), {**dict(zip(("OpeningOne", "OpeningTwo", "OpeningThree", "OpeningFourOrMore"), steps(g, "opening"), strict=True)), "ShownFirstCall": sum(row["shown_after"] == 1 for row in g), "OpeningInput": show("input", fmean(row["opening_input"] for row in g))})
        for measure in REACHED:
            there = reached(g, measure)
            put("exploratory, files on screen", ("Screen", harness, measure.removesuffix("_at")), {**dict(zip(("FirstCall", "SecondCall", "ThirdCall", "Later"), steps(g, measure), strict=True)), "Never": len(g) - len(there), "Mean": decimal(fmean(row[measure] for row in there))})
        put("exploratory, files on screen", ("Screen", harness), {"TextsWhole": sum(row["texts_whole"] for row in g), "Texts": sum(row["texts"] for row in g), "Schemas": sum(row["schemas"] for row in g), "Databases": sum(row["databases"] for row in g), "OmittedWhole": sum(row["omitted_whole"] for row in g), "OpeningEndedByLook": sum(row["ended_by_look"] for row in g)})
    for measure, (prefix, _, status) in PAIRED.items():
        for contrast, e, interval in paired(c, rows, measure):
            put(status, (prefix, contrast[0], "vs", contrast[1], measure.removesuffix("_at")), {"Difference": decimal(e["difference"], True)} | ({"Low": decimal(interval[0], True), "High": decimal(interval[1], True), "Fewer": e["fewer"], "Same": e["same"], "More": e["more"]} if interval else {}))
    return "".join(lines)


def main(config: ReportConfig) -> None:
    c = config.comparison
    found = runs(config)
    rows = [row | measured(found[*row["key"], row["harness"], c.model][row["trial"] - 1], c.tool_name) for row in trials(config, found)]
    written = {"mechanism_numbers.tex": numbers(config, rows), "mechanism.tex": mechanism(c, rows), "mechanism_exploratory.tex": exploratory(c, rows)}
    for name, text in written.items():
        (HERE / name).write_text(text, encoding="utf-8")
    with (HERE / "mechanism.csv").open("w", encoding="utf-8", newline="") as file:
        data = csv.writer(file, lineterminator="\n")
        columns = [name for name in rows[0] if name not in ("task", "key", "error", "first")]
        data.writerow(["task", "case", *columns])
        data.writerows([*row["key"], *[int(row[name]) if isinstance(row[name], bool) else row[name] for name in columns]] for row in rows)
    print(f"wrote {', '.join(written)} and mechanism.csv in {HERE}: {len(rows)} comparison runs")


if __name__ == "__main__":
    main(load_config(ReportConfig, [str(HERE / "report.yaml"), *sys.argv[1:]]))
