import ast
import re
from dataclasses import dataclass, field
from pathlib import Path

from contract import AuditInput, AuditOutput, CodeBlock, Heading

FENCE = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(\S.*?)[ \t]*$")
CLOSING_HASHES = re.compile(r"[ \t]+#+$")


@dataclass
class Fence:
    indent: int
    mark: str
    size: int
    python: bool
    line: int
    body: list[str] = field(default_factory=list)


def split_lines(text: str) -> list[str]:
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def dedent(line: str, width: int) -> str:
    return line[min(width, len(line) - len(line.lstrip(" "))) :]


def check_python(code: str) -> str:
    try:
        ast.parse(code)
    except SyntaxError as error:
        return f"line {error.lineno}: {error.msg}" if error.lineno else error.msg
    except (ValueError, RecursionError) as error:
        return str(error) or type(error).__name__
    return ""


def finish(index: int, fence: Fence, closed: bool) -> CodeBlock:
    code = "\n".join(fence.body)
    error = check_python(code)
    return CodeBlock(index=index, line=fence.line, code=code, closed=closed, valid=not error, error=error)


def opening(line: str, number: int) -> Fence | None:
    found = FENCE.match(line)
    if not found or (found[2][0] == "`" and "`" in found[3]):
        return None
    words = found[3].split()
    python = bool(words) and words[0].lower() == "python"
    return Fence(len(found[1]), found[2][0], len(found[2]), python, number)


def closes(line: str, fence: Fence) -> bool:
    found = FENCE.match(line)
    return bool(found) and found[2][0] == fence.mark and len(found[2]) >= fence.size and not found[3].strip()


def audit_markdown(given: AuditInput, workspace: Path) -> AuditOutput:
    blocks = []
    headings = []
    fence = None
    for number, line in enumerate(split_lines(given.markdown), start=1):
        if fence is None:
            fence = opening(line, number)
            if fence is None:
                heading = HEADING.match(line)
                if heading:
                    headings.append(
                        Heading(level=len(heading[1]), title=CLOSING_HASHES.sub("", heading[2]), line=number)
                    )
        elif closes(line, fence):
            if fence.python:
                blocks.append(finish(len(blocks), fence, True))
            fence = None
        else:
            fence.body.append(dedent(line, fence.indent))
    if fence is not None and fence.python:
        blocks.append(finish(len(blocks), fence, False))
    return AuditOutput(blocks=blocks, headings=headings, all_valid=all(b.valid and b.closed for b in blocks))
