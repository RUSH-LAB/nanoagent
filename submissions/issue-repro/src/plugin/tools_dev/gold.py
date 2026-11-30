"""The gold reproduction of an instance: SWE-bench's own upstream test, rewritten as additions only, so
that the scripted gold case can play it through write_test and prove the verifier approves it.

From one test module the upstream test patch touches, at most three of the FAIL_TO_PASS tests (the
shortest) are kept:

- a module-level test that is new is copied as it is; one the base already has is copied as
  ``<name>_repro``;
- a test method of a class the base lacks is copied with its class (the class keeps its other
  members, never its other tests); one of a class the base has goes into an appended class
  ``<Class>Repro`` with the same bases, decorators and non-test members;
- module-level helpers, fixtures and imports the patch adds come first, when the copied tests use
  them; an added import of a name the buggy code does not have yet moves into the bodies that use it
  (a module that fails to import would break its existing tests).

The result must parse, keep every statement of the base module in order, and stay within the task's
limits; anything else raises GoldError with the reason."""

from __future__ import annotations

import ast
import re
from collections.abc import Callable
from dataclasses import dataclass, field

from plugin.pyast import collect_test_ids, preserved
from plugin.tools_dev.names import base_id

MAX_TESTS = 3
MAX_LINES = 150


class GoldError(Exception):
    pass


@dataclass
class GoldFile:
    path: str
    mode: str  # append | create
    content: str
    tests: list[str] = field(default_factory=list)
    added_lines: int = 0


def segment(lines: list[str], node: ast.AST) -> list[str]:
    """``node``'s source lines, decorators included."""
    start = min([node.lineno, *(item.lineno for item in getattr(node, "decorator_list", []))])
    return lines[start - 1 : node.end_lineno]


def is_test(node: ast.AST) -> bool:
    return isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test")


def defined(node: ast.stmt) -> set[str]:
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return {node.name}
    if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        return {name.id for target in targets for name in ast.walk(target) if isinstance(name, ast.Name)}
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return {(alias.asname or alias.name).split(".")[0] for alias in node.names}
    return set()


def used(node: ast.AST) -> set[str]:
    """Every name ``node`` reads, plus its functions' argument names (pytest fixtures are arguments)."""
    found = {item.id for item in ast.walk(node) if isinstance(item, ast.Name)}
    for item in ast.walk(node):
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            found |= {arg.arg for arg in [*item.args.posonlyargs, *item.args.args, *item.args.kwonlyargs]}
    return found


def unique(name: str, taken: set[str]) -> str:
    candidate, number = name, 2
    while candidate in taken:
        candidate, number = f"{name}{number}", number + 1
    taken.add(candidate)
    return candidate


def rename_def(lines: list[str], old: str, new: str, *, keyword: str = "def") -> list[str]:
    pattern = re.compile(rf"^(\s*(?:async\s+)?{keyword}\s+){re.escape(old)}\b")
    for index, line in enumerate(lines):
        if pattern.match(line):
            return [*lines[:index], pattern.sub(rf"\g<1>{new}", line, count=1), *lines[index + 1 :]]
    raise GoldError(f"could not rename {old}")


def with_imports(lines: list[str], node: ast.FunctionDef, imports: list[str], offset: int) -> list[str]:
    """``lines`` (the function's source, starting at file line ``offset``) with ``imports`` at the top of its body."""
    if not imports:
        return lines
    body = node.body
    first = body[1] if len(body) > 1 and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) and isinstance(body[0].value.value, str) else body[0]
    if first.lineno == node.lineno:
        raise GoldError(f"{node.name} has its body on the def line")
    indent = " " * first.col_offset
    at = first.lineno - offset
    return [*lines[:at], *(indent + text for text in imports), *lines[at:]]


# Members a test class needs whatever its tests use: the test framework's hooks and settings.
LIFECYCLE = frozenset({
    "setUp", "tearDown", "setUpClass", "tearDownClass", "setUpTestData", "setup_method", "teardown_method", "setup_class",
    "teardown_class", "asyncSetUp", "asyncTearDown", "databases", "available_apps", "fixtures", "multi_db",
    "serialized_rollback", "reset_sequences", "allow_database_queries", "maxDiff", "urls", "pytestmark",
})  # fmt: skip


def member_names(member: ast.stmt) -> set[str]:
    return defined(member) if not isinstance(member, ast.Expr) else set()


def needed_members(cls: ast.ClassDef, chosen: list[ast.AST]) -> list[ast.stmt]:
    """The members of ``cls`` its copy keeps: the chosen tests, the hooks and settings, and every
    member the kept ones reach through ``self.``, ``cls.`` or the class's own name (transitively)."""
    kept = [member for member in cls.body if member in chosen or member_names(member) & LIFECYCLE or isinstance(member, ast.Expr)]
    names = {cls.name, "self", "cls"}
    while True:
        reached = {
            node.attr for member in kept for node in ast.walk(member)
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in names
        } | {node.id for member in kept for node in ast.walk(member) if isinstance(node, ast.Name)}  # fmt: skip
        more = [member for member in cls.body if member not in kept and not is_test(member) and member_names(member) & reached]
        if not more:
            return [member for member in cls.body if member in kept]
        kept += more


def make(path: str, base: str | None, patched: str, tests: list[str], importable: Callable[[str], bool]) -> GoldFile:
    """The gold for one module: ``tests`` (FAIL_TO_PASS ids in ``path``) as additions to ``base``."""
    lines = patched.splitlines()
    tree = ast.parse(patched)
    base_tree = ast.parse(base) if base is not None else None
    base_top = {name for node in (base_tree.body if base_tree else []) for name in defined(node)}
    base_dumps = {ast.dump(node) for node in (base_tree.body if base_tree else [])}
    top = {node.name: node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    taken = set(base_top) | set(top)

    # Which nodes to copy: (class name or None, test function node).
    chosen: list[tuple[str | None, ast.AST]] = []
    for test in tests:
        parts = base_id(test).split("::")[1:]
        if len(parts) == 1 and parts[0] in top and is_test(top[parts[0]]):
            chosen.append((None, top[parts[0]]))
        elif len(parts) == 2 and isinstance(top.get(parts[0]), ast.ClassDef):
            method = next((node for node in top[parts[0]].body if is_test(node) and node.name == parts[1]), None)
            if method is None:
                raise GoldError(f"{test} is not in the patched module")
            chosen.append((parts[0], method))
        else:
            raise GoldError(f"{test} is nested deeper than a class")

    # Added helpers the copied tests use, transitively (never another test or test class).
    classes = {name for name, _ in chosen if name}
    chosen_nodes = [node for _, node in chosen]
    kept_members = {name: needed_members(top[name], chosen_nodes) for name in classes}
    copied_members = [member for name in classes for member in kept_members[name]]
    wanted = set().union(*(used(node) for _, node in chosen))
    for name in classes:
        wanted |= used(ast.Module(body=[*copied_members, *top[name].bases, *top[name].decorator_list], type_ignores=[]))
    candidates = [
        node for node in tree.body
        if not isinstance(node, (ast.Import, ast.ImportFrom)) and not is_test(node) and ast.dump(node) not in base_dumps
        and not (isinstance(node, ast.ClassDef) and (node.name in classes or any(is_test(member) for member in node.body)))
    ]  # fmt: skip
    helpers: list[ast.stmt] = []
    changed = True
    while changed:
        changed = False
        for node in candidates:
            if node in helpers or not (defined(node) & wanted):
                continue
            if defined(node) & base_top:
                raise GoldError(f"the patch changes the existing helper {', '.join(sorted(defined(node) & base_top))}")
            helpers.append(node)
            wanted |= used(node)
            changed = True
    helpers.sort(key=lambda node: node.lineno)

    # Added imports move into the function bodies that use them, unless something outside a body
    # (a helper, a decorator, a base class, a class attribute) needs one: that one stays at module
    # level, and must import on the buggy code.
    import_of = {name: "\n".join(segment(lines, node)) for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom)) and ast.dump(node) not in base_dumps for name in defined(node)}
    outside: set[str] = set()
    for node in helpers:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            outside |= used(ast.Module(body=[*node.decorator_list, *node.args.defaults, *(d for d in node.args.kw_defaults if d)], type_ignores=[]))
        else:
            outside |= used(node)
    for name in classes:
        cls = top[name]
        outside |= used(ast.Module(body=[*cls.bases, *cls.decorator_list, *(member for member in kept_members[name] if not isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)))], type_ignores=[]))
        for member in kept_members[name]:
            if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)):
                outside |= used(ast.Module(body=list(member.decorator_list), type_ignores=[]))
    for _, node in chosen:
        outside |= used(ast.Module(body=list(node.decorator_list), type_ignores=[]))
    early = sorted({import_of[name] for name in outside if name in import_of})
    for text in early:
        if not importable(text):
            raise GoldError(f"a name the buggy code lacks is needed outside a test body: {text}")
    late = {name: text for name, text in import_of.items() if text not in early}

    def late_for(node: ast.AST) -> list[str]:
        return sorted({late[name] for name in used(node) if name in late})

    blocks: list[list[str]] = []
    if early:
        blocks.append(early)
    for node in helpers:
        text = segment(lines, node)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            text = with_imports(text, node, late_for(node), min([node.lineno, *(d.lineno for d in node.decorator_list)]))
        blocks.append(text)
    for name, group in groupby_class(chosen):
        if name is None:
            for node in group:
                text = with_imports(segment(lines, node), node, late_for(node), min([node.lineno, *(d.lineno for d in node.decorator_list)]))
                if base is not None and node.name in base_top:
                    text = rename_def(text, node.name, unique(f"{node.name}_repro", taken))
                blocks.append(text)
            continue
        cls = top[name]
        start = min([cls.lineno, *(d.lineno for d in cls.decorator_list)])
        first = cls.body[0]
        header = lines[start - 1 : min([first.lineno, *(d.lineno for d in getattr(first, "decorator_list", []))]) - 1]
        if base is not None and name in base_top:
            header = rename_def(header, name, unique(f"{name}Repro", taken), keyword="class")
        body: list[str] = []
        for member in kept_members[name]:
            if is_test(member) and member not in group:
                continue
            member_start = min([member.lineno, *(d.lineno for d in getattr(member, "decorator_list", []))])
            text = segment(lines, member)
            if isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef)):
                text = with_imports(text, member, late_for(member), member_start)
            body += ["", *text] if body else text
        blocks.append([*header, *body])

    added = "\n\n\n".join("\n".join(block) for block in blocks) + "\n"
    if base is None:
        content, mode, final = added, "create", added
    else:
        content, mode = "\n\n" + added, "append"
        final = base + ("" if base.endswith("\n") or not base else "\n") + content
    try:
        final_tree = ast.parse(final)
    except SyntaxError as error:
        raise GoldError(f"the gold does not parse: {error}") from None
    if base_tree is not None and not preserved(base_tree.body, final_tree.body):
        raise GoldError("the gold does not keep the base module")
    new = sorted(collect_test_ids(path, final) - (collect_test_ids(path, base) if base is not None else set()))
    added_lines = len(content.splitlines()) - (2 if mode == "append" else 0)
    if not new or len(new) > MAX_TESTS + 2:
        raise GoldError(f"the gold has {len(new)} new tests")
    if added_lines > MAX_LINES:
        raise GoldError(f"the gold adds {added_lines} lines (at most {MAX_LINES})")
    return GoldFile(path=path, mode=mode, content=content, tests=new, added_lines=added_lines)


def groupby_class(chosen: list[tuple[str | None, ast.AST]]) -> list[tuple[str | None, list[ast.AST]]]:
    groups: dict[str | None, list[ast.AST]] = {}
    for name, node in chosen:
        groups.setdefault(name, []).append(node)
    order = sorted(groups, key=lambda name: min(node.lineno for node in groups[name]))
    return [(name, groups[name]) for name in order]


def build(base_files: dict[str, str | None], patched: dict[str, str], f2p: list[str], importable: Callable[[str], bool]) -> GoldFile:
    """The gold for an instance: from the module holding the shortest FAIL_TO_PASS test, up to
    MAX_TESTS of its FAIL_TO_PASS tests, shortest first. Tries each module in turn."""
    by_file: dict[str, list[tuple[int, str]]] = {}
    for test in f2p:
        path = test.split("::", 1)[0]
        if path not in patched:
            continue
        tree = ast.parse(patched[path])
        size = 10**6
        parts = base_id(test).split("::")[1:]
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == parts[-1]:
                size = node.end_lineno - node.lineno + 1
                break
        by_file.setdefault(path, []).append((size, test))
    if not by_file:
        raise GoldError("no FAIL_TO_PASS test is in the files the test patch changes")
    errors = []
    for path in sorted(by_file, key=lambda item: min(by_file[item])):
        picked = sorted({base_id(test) for _, test in sorted(by_file[path])}, key=lambda test: min(size for size, other in by_file[path] if base_id(other) == test))[:MAX_TESTS]
        try:
            return make(path, base_files.get(path), patched[path], picked, importable)
        except (GoldError, SyntaxError) as error:
            errors.append(f"{path}: {error}")
    raise GoldError("; ".join(errors))
