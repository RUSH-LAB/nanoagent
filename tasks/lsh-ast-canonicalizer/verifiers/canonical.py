"""The canonical text of a Python file, by the rules of canonicalize-snippet's SKILL.md: each variable, one name in
one scope, renamed in place to func_N or var_N, numbered by its first appearance."""

import ast
import io
import re
import tokenize

COMPREHENSIONS = (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)


class Scope:
    def __init__(self, kind, parent):
        self.kind, self.parent = kind, parent
        self.bound = {}  # name -> whether a def binds it
        self.declared = {}  # name -> "global" or "nonlocal"


def canonical(source):
    """``source`` with its variables renamed; ValueError when the skill says to stop instead."""
    try:
        tree = ast.parse(source)
    except SyntaxError as error:
        raise ValueError(f"not valid Python: {error}") from error
    lines = io.StringIO(source, newline="").readlines()
    names = sorted((token.start, token.string) for token in tokenize.generate_tokens(io.StringIO(source).readline) if token.type == tokenize.NAME)
    starts = [start for start, _ in names]
    module = Scope("module", None)
    appearances = []  # (scope, name, where it is written, where it counts)
    kept = set()  # class names and imported names

    def at(line, offset):
        """The (line, character column) of AST's (line, UTF-8 byte offset)."""
        return line, len(lines[line - 1].encode()[:offset].decode())

    def token_after(position):
        """The index in ``names`` of the first name token at or after ``position``."""
        return next(index for index, start in enumerate(starts) if start >= position)

    def appear(scope, name, position, counts=None):
        appearances.append((scope, name, position, counts or (position, name)))

    def bind(scope, name, position, is_def=False):
        scope.bound[name] = scope.bound.get(name, False) or is_def
        appear(scope, name, position)

    def visit_all(nodes, scope):
        for node in nodes:
            if node is not None:
                visit(node, scope)

    def function(node, scope, body):
        arguments = node.args
        visit_all(arguments.defaults + arguments.kw_defaults, scope)
        every = arguments.posonlyargs + arguments.args + [arguments.vararg] + arguments.kwonlyargs + [arguments.kwarg]
        every = [argument for argument in every if argument is not None]
        visit_all([argument.annotation for argument in every], scope)
        inner = Scope("function", scope)
        for argument in every:
            bind(inner, argument.arg, at(argument.lineno, argument.col_offset))
        visit_all(body, inner)

    def visit(node, scope):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            visit_all(node.decorator_list + [node.returns], scope)
            index = token_after(at(node.lineno, node.col_offset))
            index += names[index][1] == "async"
            bind(scope, node.name, names[index + 1][0], is_def=True)
            function(node, scope, node.body)
        elif isinstance(node, ast.Lambda):
            function(node, scope, [node.body])
        elif isinstance(node, ast.ClassDef):
            visit_all(node.decorator_list + node.bases + node.keywords, scope)
            kept.add(node.name)
            visit_all(node.body, Scope("class", scope))
        elif isinstance(node, COMPREHENSIONS):
            visit(node.generators[0].iter, scope)
            inner = Scope("comprehension", scope)
            for number, generator in enumerate(node.generators):
                visit_all([generator.target] + ([generator.iter] if number else []) + generator.ifs, inner)
            visit_all([node.key, node.value] if isinstance(node, ast.DictComp) else [node.elt], inner)
        elif isinstance(node, ast.NamedExpr):
            target = scope
            while target.kind == "comprehension":
                target = target.parent
            bind(target, node.target.id, at(node.target.lineno, node.target.col_offset))
            visit(node.value, scope)
        elif isinstance(node, ast.Name):
            position = at(node.lineno, node.col_offset)
            if isinstance(node.ctx, ast.Load):
                appear(scope, node.id, position)
            else:
                bind(scope, node.id, position)
        elif isinstance(node, (ast.Global, ast.Nonlocal)):
            start = at(node.lineno, node.col_offset)
            index = token_after(start)
            for offset, name in enumerate(node.names, 1):
                scope.declared[name] = "global" if isinstance(node, ast.Global) else "nonlocal"
                appear(scope, name, names[index + offset][0], (start, name))
        elif isinstance(node, ast.ExceptHandler):
            visit_all([node.type], scope)
            if node.name:
                index = token_after(at(node.type.end_lineno, node.type.end_col_offset))
                bind(scope, node.name, names[index + 1][0])
            visit_all(node.body, scope)
        elif isinstance(node, ast.MatchAs) and node.name:
            visit_all([node.pattern], scope)
            line, column = at(node.end_lineno, node.end_col_offset)
            bind(scope, node.name, (line, column - len(node.name)))
        elif isinstance(node, ast.MatchStar) and node.name:
            bind(scope, node.name, names[token_after(at(node.lineno, node.col_offset))][0])
        elif isinstance(node, ast.MatchMapping) and node.rest:
            visit_all(node.keys + node.patterns, scope)
            end = at(node.end_lineno, node.end_col_offset)
            bind(scope, node.rest, max(start for start, name in names if name == node.rest and start < end))
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            kept.update(alias.asname or alias.name.split(".")[0] for alias in node.names)
        else:
            visit_all(ast.iter_child_nodes(node), scope)

    visit_all(tree.body, module)

    # a def or assignment of a name declared global binds the module's variable
    for scope, name, _, _ in appearances:
        if scope.declared.get(name) == "global" and name in scope.bound:
            module.bound[name] = module.bound.get(name, False) or scope.bound[name]

    def local(scope, name):
        return name in scope.bound and name not in scope.declared

    def resolve(scope, name):
        if scope.declared.get(name) == "global":
            return module if local(module, name) else None
        if local(scope, name):
            return scope
        scope = scope.parent
        while scope is not None:
            if scope.kind == "module":
                return scope if local(scope, name) else None
            if scope.kind != "class" and (local(scope, name) or name in scope.declared):
                return resolve(scope, name)
            scope = scope.parent
        return None

    first = {}  # (scope, name) -> where it first counts
    renamed = []  # (where it is written, (scope, name))
    for scope, name, position, counts in appearances:
        owner = resolve(scope, name)
        if owner is None or name in kept or re.fullmatch(r"__[A-Za-z0-9_]+__", name):
            continue
        variable = (owner, name)
        first[variable] = min(first.get(variable, counts), counts)
        renamed.append((position, variable))
    numbers = {}
    for kind in ("func", "var"):
        ordered = sorted(((counts, variable) for variable, counts in first.items() if (kind == "func") == variable[0].bound[variable[1]]), key=lambda item: item[0])
        numbers.update({variable: f"{kind}_{number}" for number, (_, variable) in enumerate(ordered)})
    at_position = {position: variable for position, variable in renamed}
    for start, name in names:
        if re.fullmatch(r"(var|func)_\d+", name) and start not in at_position:
            raise ValueError(f"line {start[0]} already uses {name} for something that is not renamed")
    for (line, column), variable in sorted(at_position.items(), reverse=True):
        text = lines[line - 1]
        assert text[column:column + len(variable[1])] == variable[1], (line, column, variable[1])
        lines[line - 1] = text[:column] + numbers[variable] + text[column + len(variable[1]):]
    return "".join(lines)
