import ast
from pathlib import Path

from contract import AuditInput, AuditOutput, CodeBlock, Heading


def fence_of(line):
    bare = line.lstrip(" ")
    if len(line) - len(bare) > 3 or bare[:1] not in ("`", "~"):
        return None
    mark = bare[0]
    size = len(bare) - len(bare.lstrip(mark))
    info = bare[size:]
    if size < 3 or (mark == "`" and "`" in info):
        return None
    return len(line) - len(bare), mark, size, info


def heading_of(line):
    bare = line.lstrip(" ")
    if len(line) - len(bare) > 3:
        return None
    level = len(bare) - len(bare.lstrip("#"))
    rest = bare[level:]
    if not 1 <= level <= 6 or rest[:1] not in (" ", "\t"):
        return None
    rest = rest.strip(" \t")
    if not rest or rest[0].isspace():
        return None
    kept = len(rest.rstrip("#"))
    if 0 < kept < len(rest) and rest[kept - 1] in (" ", "\t"):
        rest = rest[:kept].rstrip(" \t")
    return level, rest


def syntax_error(code):
    try:
        compile(code, "<block>", "exec", ast.PyCF_ONLY_AST)
    except SyntaxError as error:
        return f"line {error.lineno}: {error.msg}" if error.lineno else str(error.msg)
    except (ValueError, RecursionError) as error:
        return str(error) or error.__class__.__name__
    return ""


def reference_audit(given: AuditInput, workspace: Path) -> AuditOutput:
    lines = given.markdown.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    blocks, headings = [], []
    at = 0
    while at < len(lines):
        number = at + 1
        fence = fence_of(lines[at])
        if fence is None:
            found = heading_of(lines[at])
            if found:
                headings.append(Heading(level=found[0], title=found[1], line=number))
            at += 1
            continue
        indent, mark, size, info = fence
        words = info.split()
        python = bool(words) and words[0].lower() == "python"
        body = []
        closed = False
        at += 1
        while at < len(lines):
            ends = fence_of(lines[at])
            if ends and ends[1] == mark and ends[2] >= size and not ends[3].strip():
                closed = True
                at += 1
                break
            line = lines[at]
            lead = len(line) - len(line.lstrip(" "))
            body.append(line[min(indent, lead) :])
            at += 1
        if python:
            code = "\n".join(body)
            error = syntax_error(code)
            blocks.append(
                CodeBlock(index=len(blocks), line=number, code=code, closed=closed, valid=error == "", error=error)
            )
    return AuditOutput(blocks=blocks, headings=headings, all_valid=all(b.valid and b.closed for b in blocks))
