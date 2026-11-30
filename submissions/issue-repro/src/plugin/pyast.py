"""What the tools read from test source with ``ast``: its test ids, and whether a change only added
statements (the judge's rule for existing test modules)."""

from __future__ import annotations

import ast


def collect_test_ids(path: str, source: str) -> set[str]:
    """Every ``test*`` function and method in ``source`` as ``path::Class::name`` test ids (nested
    classes joined with ``::``); empty when the source does not parse."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return set()
    found: set[str] = set()

    def visit(body: list[ast.stmt], prefix: list[str]) -> None:
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
                found.add("::".join([path, *prefix, node.name]))
            elif isinstance(node, ast.ClassDef):
                visit(node.body, [*prefix, node.name])

    visit(tree.body, [])
    return found


def header(node: ast.ClassDef) -> str:
    """A class's dump without its body: its name, bases, keywords and decorators."""
    return ast.dump(
        ast.ClassDef(name=node.name, bases=node.bases, keywords=node.keywords, body=[], decorator_list=node.decorator_list, type_params=getattr(node, "type_params", []))
    )


def preserved(old: list[ast.stmt], new: list[ast.stmt]) -> bool:
    """Whether every statement of ``old`` appears unchanged and in order in ``new``: a module or
    class may only gain statements. A class keeps its header and, recursively, its body."""
    position = 0
    for node in old:
        wanted = ast.dump(node)
        while position < len(new):
            candidate = new[position]
            position += 1
            if isinstance(node, ast.ClassDef) and isinstance(candidate, ast.ClassDef) and candidate.name == node.name:
                if header(candidate) == header(node) and preserved(node.body, candidate.body):
                    break
            elif ast.dump(candidate) == wanted:
                break
        else:
            return False
    return True


def bound_names(node: ast.stmt) -> list[str]:
    """The names a statement binds (or unbinds) in its scope."""
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
        return [node.name]
    if isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Delete)):
        targets = node.targets if isinstance(node, (ast.Assign, ast.Delete)) else [node.target]
        return [name for target in targets for name in target_names(target)]
    if isinstance(node, (ast.Import, ast.ImportFrom)):
        return [(alias.asname or alias.name).split(".")[0] for alias in node.names]
    return []


def target_names(target: ast.expr) -> list[str]:
    """The names an assignment target binds: ``a``, ``a, b``, ``*a``; not ``a.b`` or ``a[b]``, which bind nothing."""
    if isinstance(target, ast.Name):
        return [target.id]
    if isinstance(target, (ast.Tuple, ast.List)):
        return [name for item in target.elts for name in target_names(item)]
    if isinstance(target, ast.Starred):
        return target_names(target.value)
    return []


def holds_tests(node: ast.stmt) -> bool:
    """A ``test*`` function, or a class with a test inside it."""
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return node.name.startswith("test")
    if isinstance(node, ast.ClassDef):
        return any(holds_tests(child) for child in node.body)
    return False


def shadowed(old: list[ast.stmt], new: list[ast.stmt], prefix: tuple[str, ...] = ()) -> list[str]:
    """Existing tests (functions, methods or classes holding tests, by ``Class::name``) whose name an
    addition binds again in the same scope: Python keeps the last binding, so the existing test is
    replaced. Meaningful when :func:`preserved` holds."""
    existing = {node.name for node in old if holds_tests(node)}
    old_classes = {node.name: node for node in old if isinstance(node, ast.ClassDef)}
    old_dumps = [ast.dump(node) for node in old]
    found: list[str] = []
    for node in new:
        old_class = old_classes.get(node.name) if isinstance(node, ast.ClassDef) else None
        if old_class is not None and header(node) == header(old_class) and preserved(old_class.body, node.body):
            del old_classes[node.name]  # the existing class, perhaps grown: look inside it
            found += shadowed(old_class.body, node.body, (*prefix, node.name))
            if ast.dump(old_class) in old_dumps:
                old_dumps.remove(ast.dump(old_class))
            continue
        dump = ast.dump(node)
        if dump in old_dumps:
            old_dumps.remove(dump)  # an existing statement, not an addition
            continue
        found += ["::".join((*prefix, name)) for name in bound_names(node) if name in existing]
    return sorted(set(found))


def added_nodes(old: list[ast.stmt], new: list[ast.stmt]) -> list[ast.stmt]:
    """The statements of ``new`` that ``old`` lacks, descending into classes ``old`` also has: what a
    change added (meaningful when :func:`preserved` holds)."""
    old_dumps = {ast.dump(node) for node in old}
    old_classes = {node.name: node for node in old if isinstance(node, ast.ClassDef)}
    found: list[ast.stmt] = []
    for node in new:
        if isinstance(node, ast.ClassDef) and node.name in old_classes and header(node) == header(old_classes[node.name]):
            found += added_nodes(old_classes[node.name].body, node.body)
        elif ast.dump(node) not in old_dumps:
            found.append(node)
    return found
