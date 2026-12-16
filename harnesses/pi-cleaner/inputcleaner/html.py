"""HTML email to plain text, with each <blockquote> level written as ">" so thread.py can read it."""

from __future__ import annotations

import re
from html.parser import HTMLParser

_TAG = r"(?:html|body|div|p|br|blockquote|table|tr|span)"
_BLOCKS = {"address", "blockquote", "br", "div", "h1", "h2", "h3", "h4", "hr", "li", "p", "pre", "table", "tr", "ul", "ol"}
_HIDDEN = {"head", "script", "style", "title"}


class _Text(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.lines: list[tuple[int, str]] = [(0, "")]
        self.depth = self.hidden = 0

    def _break(self) -> None:
        if self.lines[-1][1].strip():
            self.lines.append((self.depth, ""))
        else:
            self.lines[-1] = (self.depth, "")

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.hidden += tag in _HIDDEN
        self.depth += tag == "blockquote"
        if tag in _BLOCKS:
            self._break()
        elif tag in ("td", "th"):
            self.handle_data(" ")

    def handle_endtag(self, tag: str) -> None:
        self.hidden -= tag in _HIDDEN and self.hidden > 0
        self.depth -= tag == "blockquote" and self.depth > 0
        if tag in _BLOCKS:
            self._break()

    def handle_data(self, data: str) -> None:
        if not self.hidden:
            depth, line = self.lines[-1]
            self.lines[-1] = (depth, line + data.replace("\n", " "))


def from_html(text: str) -> str:
    """The text unchanged unless it is HTML (it starts with a tag, has a closing one
    and at least one more); a message that only mentions a tag is left alone."""
    if not (text.lstrip().startswith("<") and re.search(rf"</{_TAG}\s*>", text, re.I) and len(re.findall(rf"</?{_TAG}\b[^<>]*>", text, re.I)) > 1):
        return text
    parser = _Text()
    parser.feed(text)
    parser.close()
    return "\n".join(f"{'>' * depth} {line.strip()}".strip() for depth, line in parser.lines if line.strip())
