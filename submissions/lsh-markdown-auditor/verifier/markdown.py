import re

from .checks import result

MOST_CHARACTERS = 200_000
RUN = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
ATX = re.compile(r"^ {0,3}(#{1,6})([ \t].*)$")


def lines_of(text):
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def fence_at(line):
    found = RUN.match(line)
    if found is None:
        return None
    indent, run, info = found.groups()
    if run[0] == "`" and "`" in info:
        return None
    return len(indent), run[0], len(run), info


def heading_at(line):
    found = ATX.match(line)
    if found is None:
        return None
    text = found.group(2).strip(" \t")
    if not text or text[0].isspace():
        return None
    trimmed = text.rstrip("#")
    if trimmed != text and trimmed[-1:] in (" ", "\t"):
        text = trimmed.rstrip(" \t")
    return len(found.group(1)), text


def scan(markdown):
    lines = lines_of(markdown)
    blocks = []
    headings = []
    row = 0
    while row < len(lines):
        opened = fence_at(lines[row])
        if opened is None:
            heading = heading_at(lines[row])
            if heading is not None:
                headings.append((heading[0], heading[1], row + 1))
            row += 1
            continue
        indent, mark, size, info = opened
        first = row + 1
        row += 1
        body = []
        closed = False
        while row < len(lines):
            end = fence_at(lines[row])
            row += 1
            if end is not None and end[1] == mark and end[2] >= size and not end[3].strip():
                closed = True
                break
            text = lines[row - 1]
            spaces = len(text) - len(text.lstrip(" "))
            body.append(text[min(indent, spaces) :])
        words = info.split()
        if words and words[0].lower() == "python":
            blocks.append((first, "\n".join(body), closed))
    return blocks, headings


def verify_input(value):
    if not value.markdown.strip():
        return result(False, "markdown must not be blank")
    if len(value.markdown) > MOST_CHARACTERS:
        return result(False, f"markdown must be at most {MOST_CHARACTERS} characters")
    return result(True, "input accepted")


def verify_output(input_value, output_value, workspace):
    problem = verify_input(input_value)
    if not problem["valid"]:
        return problem
    blocks, headings = scan(input_value.markdown)
    given = [(b.line, b.code, b.closed) for b in output_value.blocks]
    if given != blocks:
        return result(False, "code blocks are not the document's Python blocks", expected=len(blocks), given=len(given))
    for position, block in enumerate(output_value.blocks):
        if block.index != position:
            return result(False, f"block {position} has index {block.index}")
        if block.valid != (block.error == ""):
            return result(False, f"block {position} must have an error message exactly when it is invalid")
    if [(h.level, h.title, h.line) for h in output_value.headings] != headings:
        return result(
            False, "headings are not the document's headings", expected=len(headings), given=len(output_value.headings)
        )
    if output_value.all_valid != all(b.valid and b.closed for b in output_value.blocks):
        return result(False, "all_valid disagrees with the blocks")
    return result(True, "blocks and headings match the document", blocks=len(blocks), headings=len(headings))


def verify_task(arguments, output, reference, workspace):
    judged = verify_output(arguments, output, workspace)
    if not judged["valid"]:
        return judged
    if reference is None:
        return result(False, "no reference answer to compare with")
    wrong = [
        position
        for position, (ours, theirs) in enumerate(zip(output.blocks, reference.blocks))
        if ours.valid != theirs.valid
    ]
    if wrong or len(output.blocks) != len(reference.blocks):
        score = 1 - len(wrong) / max(len(reference.blocks), 1)
        return result(False, "block validity differs from the reference", score=max(score, 0.0), blocks=wrong)
    return result(
        True, "matches the reference audit", blocks=len(output.blocks), invalid=sum(not b.valid for b in output.blocks)
    )
