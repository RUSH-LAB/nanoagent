"""The web: a search and a page reader, over the pages a case stores.

Two connectors' tools, each with the name, schema (connector.json), answers and errors of its own server:

  * ``brave_web_search`` of https://github.com/brave/brave-search-mcp-server at 2.2.0 (commit 11c2711, src/tools/web/; MIT);
  * ``fetch`` of https://github.com/modelcontextprotocol/servers, src/fetch at 2026.12.18 (commit 27190e1; MIT).

Both licences are in LICENSE. Left out are Brave's other tools (news, images, videos, places, its models' answers) and fetch's prompt.

What Brave's search does follows its documentation, under https://api-dashboard.search.brave.com/:

  * api-reference/web/search/get: ``offset`` counts pages of ``count`` results; a page's age is that of its published or
    last modified date, ``pd`` 24 hours or less, ``pw`` 7 days, ``pm`` 31, ``py`` 365; a parameter the account's plan does
    not include is ignored, as ``extra_snippets`` is here;
  * documentation/services/web-search: the words found are in <strong>;
  * documentation/resources/search-operators: "a phrase", +, -, site: (with its subdomains), intitle:, inbody:, and AND, OR,
    NOT in capitals.

Where neither documents anything, the choice made here is this:

  * the ranking is BM25 (k1 1.2, b 0.75) over a page's title, counted 3 times, text and description; equals keep the data's
    order. A page is found when it has any one of the query's words, COMMON ones aside, whatever their case, accents, plural or
    the commas in a number, and with or without a hyphen (wifi, Wi-Fi). Chinese, Japanese, Korean and Thai, whose words are
    not told apart, are compared by every two characters that follow each other;
  * a phrase, an operator, and each side of AND must hold, and one side of an OR; the other words then only rank. An
    operator has no space after its colon. Brackets are ignored, and refused after a - or NOT. inpage:, filetype:, ext:, lang:
    and loc: are refused, and so are goggles and summary;
  * country, languages, safesearch, spellcheck and units change nothing. Only web results exist;
  * now is the start of the run's date. A range of dates includes both its ends; a page without a date is in no range;
  * a result's description is the page's own in the data, or the 200 characters of its text with the most words found;
  * an address is the same with http or https, with or without www., a fragment, a last / or what
    only tracks a visitor (utm_, fbclid, gclid), as sites answer them;
  * a page that is not stored cannot be connected to, whether or not its site has others: it is never "not found";
  * every site's robots.txt allows fetching. timeout_ms changes nothing;
  * :class:`Markdown` stands in for Readability.js and markdownify: it keeps a page's <main>, or all of a page without
    one, but for DROPPED and what is hidden, with whole addresses in links. An <aside> is not shown
    but is searched, as a search engine reads the whole page. As there, a cell that spans rows is written in its first row only;
  * the words after a failure that say what to do instead.

The data file: ``pages``, each {url, title, type, content}, maybe with ``date`` (YYYY-MM-DD, published or last modified, by
which freshness filters) and ``description`` (what a search shows of it). ``type`` is one of TYPES and ``content`` the body the
site sends: a page's HTML, or a text. A page that answers with an error has, instead of type and content, its ``status``, 400
to 599: a search finds it by its title and description. No tool changes the data.

To store a real page: open it in a browser, and save its HTML once its scripts have run (document.documentElement.outerHTML),
unedited, as a UTF-8 file under the task's use-cases/apps/. The data names it, ``"content": {"file": "001/page.html"}``, beside
the page's address and date; dates inside the file do not move with a relative case. Then call fetch on it, and read that all
the case needs is there: a page that shows nothing without its scripts is refused, and so is a content that is not of its
type. A PDF, an image or a page over 5 MiB cannot be stored: fetch does not read them.
Store also the pages a person would meet on the way, right and wrong ones, as a search shows only what is stored.
"""

import copy
import json
import math
import re
import unicodedata
from collections import Counter
from datetime import date, timedelta
from functools import lru_cache
from html.parser import HTMLParser
from urllib.parse import quote, unquote, urljoin, urlsplit

from apps import App, ToolError, problem

TYPES = ["text/html", "text/markdown", "text/plain", "text/csv", "application/json", "application/xml"]
TEXT = {"type": "string"}
PAGE = {"url": TEXT, "title": TEXT, "date": TEXT, "description": TEXT, "type": {"enum": TYPES}, "content": TEXT, "status": {"type": "integer", "minimum": 400, "maximum": 599}}
DATA = {
    "type": "object", "required": ["pages"], "additionalProperties": False,
    "properties": {"pages": {"type": "array", "items": {"type": "object", "properties": PAGE, "required": ["url", "title"], "additionalProperties": False}}},
}
# The most of a response fetch reads (server.py, MAX_RESPONSE_BYTES).
MOST_BYTES = 5 * 1024 * 1024
DAYS = {"pd": 1, "pw": 7, "pm": 31, "py": 365}
SNIPPET = 200
# The marks written with a letter: accents, and the vowel signs of Hindi or Thai.
SIGNS = "".join(mark for mark in map(chr, range(0x300, 0x10000)) if unicodedata.category(mark)[0] == "M")
# The letters of the scripts that put no space between words, or, as Korean, write what follows a noun with it.
UNSPACED = "\u0e01-\u0e30\u0e32\u0e33\u0e40-\u0e46\u3005-\u3007\u3040-\u3098\u309b-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af"
WORD = re.compile(rf"\d+(?:,\d{{3}})+(?!\d)|[{UNSPACED}][{SIGNS}]*|[^\W_{UNSPACED}][^\W_{UNSPACED}{SIGNS}]*(?:[{SIGNS}\u200c\u200d]+[^\W_{UNSPACED}{SIGNS}]*)*")
HYPHENED = re.compile(rf"[^\W\d_{UNSPACED}]+(?:[-\u2010\u2011][^\W_{UNSPACED}]+)+")
FIELDS = {"intitle": ("title",), "inbody": ("body",), "": ("title", "body")}
TRACKING = re.compile(r"(utm_\w*|fbclid|gclid)(=|$)")
TERM = re.compile(r'([+-]?)(?:(site|intitle|inbody|inpage|filetype|ext|lang|language|loc|location):(?=[^\s()]))?("[^"]*"|[^\s"()]+)', re.IGNORECASE)

DROPPED = {"head", "title", "script", "style", "noscript", "template", "nav", "footer", "svg", "math", "iframe", "object", "audio", "video", "canvas", "select", "textarea", "dialog"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
PARAGRAPHS = {"p", "ul", "ol", "dl", "table", "blockquote", "pre", "section", "article", "main", "header", "figure", *(f"h{level}" for level in range(1, 7))}
LINES = {"div", "li", "dt", "dd", "tr", "address", "figcaption", "caption", "details", "summary", "form", "fieldset", "legend", "option"}
MARKS = {"strong": "**", "b": "**", "em": "*", "i": "*", "del": "~~", "s": "~~", "strike": "~~"}
# What starts a text of its own.
HOLDS = {"td", "th", "main", "aside"}
# The open elements a start tag closes, up to the element that holds them.
CLOSES = {
    "li": ({"li"}, {"ul", "ol"}), "dt": ({"dt", "dd"}, {"dl"}), "dd": ({"dt", "dd"}, {"dl"}), "tr": ({"tr"}, {"table"}),
    "td": ({"td", "th"}, {"tr", "table"}), "th": ({"td", "th"}, {"tr", "table"}),
    **dict.fromkeys(PARAGRAPHS | {"div"}, ({"p"}, {"td", "th", "li", "div"})),
}


class Markdown(HTMLParser):
    """The Markdown of the HTML page at ``address``, in ``text``."""

    def __init__(self, html: str, address: str) -> None:
        super().__init__()
        self.address = address
        self.out: list[str] = []
        # The open elements, each its name, where its text starts in ``out``, and its attributes.
        self.open: list[tuple[str, int, dict[str, str]]] = []
        # How many are open outside the one being dropped, None when none is.
        self.dropped: int | None = None
        self.lists: list[int | None] = []
        # The open tables, each its rows so far, its row's cells, and whether that row holds a table.
        self.tables: list[dict] = []
        # Where in ``out`` the last list item's text starts, and the texts of the page's <main> and <aside>
        # elements.
        self.item = 0
        self.main: list[str] = []
        self.asides: list[str] = []
        self.feed(html)
        self.close()
        self.end(0)
        self.text = "\n\n".join(filter(None, self.main)) or "".join(self.out).strip()

    def lines(self, count: int) -> None:
        """At least ``count`` line breaks before what comes next, unless that opens a text of its own."""
        first = max([self.item, *(start for name, start, _ in self.open if name in HOLDS)])
        while len(self.out) > first and not self.out[-1].strip(" "):
            self.out.pop()
        if len(self.out) > first:
            last = self.out[-1].rstrip(" ")
            self.out[-1] = last + "\n" * (count - len(last) + len(last.rstrip("\n")))

    def inside(self, *names: str) -> bool:
        return any(name in names for name, *_ in self.open)

    def handle_data(self, data: str) -> None:
        if self.dropped is not None:
            return
        if not self.inside("pre"):
            data = re.sub(r"\s+", " ", data)
            if not self.out or self.out[-1][-1:] in (" ", "\n"):
                data = data.lstrip(" ")
        if data:
            self.out.append(data)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        given = {name: value or "" for name, value in attrs}
        closed, holders = CLOSES.get(tag, (set(), set()))
        for index in range(len(self.open) - 1, -1, -1):
            if self.open[index][0] in closed:
                self.end(index)
                break
            if self.open[index][0] in holders:
                break
        style = re.sub(r"\s", "", given.get("style", "").lower())
        hidden = tag in DROPPED or given.get("role") == "navigation" or "hidden" in given or given.get("aria-hidden") == "true" or re.search(r"(^|;)(display:none|visibility:hidden)", style)
        if self.dropped is not None or hidden:
            if tag not in VOID:
                self.dropped = len(self.open) if self.dropped is None else self.dropped
                self.open.append((tag, len(self.out), given))
            return
        if tag == "br":
            self.lines(1) if not self.inside("pre") else self.out.append("\n")
        elif tag == "hr":
            self.lines(2)
            self.out.append("---")
            self.lines(2)
        elif tag == "img" and given.get("alt", "").strip():
            source = given.get("src", "")
            self.out.append(f"![{' '.join(given['alt'].split())}]({'' if source.startswith('data:') else self.whole(source)})")
        if tag in VOID:
            return
        # A list in a list's item follows it on the next line.
        self.lines(1 if tag in LINES or tag in ("ul", "ol") and self.lists else 2) if tag in PARAGRAPHS | LINES else None
        if tag in ("ul", "ol"):
            self.lists.append((int(given["start"]) if re.fullmatch(r"[0-9]{1,9}", given.get("start", "")) else 1) if tag == "ol" else None)
        elif tag == "li":
            number = self.lists[-1] if self.lists else None
            self.out.append("  " * (len(self.lists) - 1) + ("* " if number is None else f"{number}. "))
            self.item = len(self.out)
            if number is not None:
                self.lists[-1] = number + 1
        elif tag == "table":
            self.tables.append({"rows": 0, "cells": [], "holds": False})
        elif tag == "pre":
            self.out.append("```\n")
        elif re.fullmatch("h[1-6]", tag):
            self.out.append("#" * int(tag[1]) + " ")
        self.open.append((tag, len(self.out), given))

    def handle_endtag(self, tag: str) -> None:
        for index in range(len(self.open) - 1, -1, -1):
            if self.open[index][0] == tag:
                return self.end(index)
            # A stray end tag in a cell does not close what the table is in.
            if self.open[index][0] == "table":
                return

    def end(self, index: int) -> None:
        """Closes the open elements from ``index`` on, the last first."""
        while len(self.open) > index:
            tag, start, given = self.open.pop()
            if self.dropped is not None:
                if len(self.open) == self.dropped:
                    self.dropped = None
                continue
            # What it holds may have taken back the spaces before it.
            start = min(start, len(self.out))
            if tag == "a" or tag in MARKS:
                self.wrap(tag, start, given)
            elif tag in ("td", "th") and self.tables:
                self.tables[-1]["cells"].append(self.taken(start).strip())
                span = given.get("colspan", "")
                self.tables[-1]["cells"] += [""] * (min(int(span), 100) - 1 if re.fullmatch(r"[0-9]{1,9}", span) else 0)
            elif tag == "tr" and self.tables:
                self.row(self.tables[-1])
            elif tag == "li" and self.item == start == len(self.out):
                self.out.pop()
                self.item = 0
            elif tag in ("main", "aside"):
                (self.main if tag == "main" else self.asides).append(self.taken(start).strip())
            elif tag == "table":
                self.row(self.tables.pop())
                if self.tables:
                    self.tables[-1]["holds"] = True
            elif tag in ("ul", "ol"):
                self.lists.pop()
            elif tag == "pre":
                self.lines(1)
                self.out.append("```")
            if tag in PARAGRAPHS | LINES:
                self.lines(1 if tag in LINES or tag in ("ul", "ol") and self.lists else 2)

    def taken(self, start: int) -> str:
        text = "".join(self.out[start:])
        del self.out[start:]
        self.item = min(self.item, start)
        return text

    def whole(self, link: str) -> str:
        try:
            return urljoin(self.address, link.strip())
        except ValueError:
            return link

    def wrap(self, tag: str, start: int, given: dict[str, str]) -> None:
        """The text from ``start`` on as a link or marked, unless it is empty or of several lines."""
        text = self.taken(start)
        inner, link = text.strip(), given.get("href", "").strip()
        if tag == "a":
            inner = " ".join(inner.split())
            marked = f"[{inner}]({self.whole(link)})" if link and not re.match(r"#|javascript:", link, re.IGNORECASE) else text.strip()
        else:
            marked = inner if "\n" in inner else f"{MARKS[tag]}{inner}{MARKS[tag]}"
        if inner:
            self.out.append(text[: len(text) - len(text.lstrip())] + marked + text[len(text.rstrip()) :])
        elif text:
            self.handle_data(text)

    def row(self, table: dict) -> None:
        """The cells of ``table``'s row so far, as a row of Markdown; one under the other when they lay out other tables."""
        cells, holds = table["cells"], table["holds"]
        table["cells"], table["holds"] = [], False
        if holds:
            for cell in filter(None, cells):
                self.lines(2)
                self.out.append(cell)
            self.lines(2)
        elif any(cells):
            self.lines(1)
            self.out.append("| " + " | ".join(" ".join(cell.split()).replace("|", "\\|") for cell in cells) + " |\n")
            if not table["rows"]:
                self.out.append("|" + " --- |" * len(cells) + "\n")
            table["rows"] += 1


@lru_cache(maxsize=1 << 16)
def folded(word: str) -> str:
    """A word as it is compared: no case, accents, commas or plural. What is left of it need not be a word."""
    word = unicodedata.normalize("NFC", "".join(mark for mark in unicodedata.normalize("NFKD", word.casefold()) if not unicodedata.combining(mark))).replace(",", "")
    if len(word) > 3 and word.isascii() and word.isalpha() and word != "news":
        word = word if re.search("[sui]s$", word) else word.removesuffix("s")
        # taxes, dishes and houses, as tax, dish and house.
        word = re.sub("(?<=..)(x|s|z|ch|sh)e$", r"\1", word) if len(word) > 3 else word
    return word[:-2] + "y" if re.fullmatch("[a-z]+ie", word) else word


COMMON = {folded(word) for word in "a an and are as at be by can do does for from how i in is it me my of on or s t that the this to was what when where which who will with you your".split()}


def words(text: str) -> list[str]:
    return [folded(word) for word in WORD.findall(unicodedata.normalize("NFC", text))]


def forms(text: str) -> list[tuple[int, int, str]]:
    """What a search finds in ``text``, which is NFC, and where: its words, those with a hyphen also as one, and, where
    words are not told apart, every two characters."""
    found, last = [], None
    for match in WORD.finditer(text):
        found.append((*match.span(), folded(match[0])))
        unspaced = re.match(f"[{UNSPACED}]", match[0])
        if unspaced and last and last.end() == match.start():
            found.append((last.start(), match.end(), folded(last[0]) + folded(match[0])))
        last = match if unspaced else None
    return sorted([*found, *((*match.span(), folded(re.sub(r"[-\u2010\u2011]", "", match[0]))) for match in HYPHENED.finditer(text))])


def joined(found: list[str]) -> str:
    """The words as one text, in which a phrase's are looked for."""
    return f" {' '.join(found)} "


def plain(markdown: str) -> str:
    """Markdown's text on one line: links without their addresses, and no marks."""
    text = re.sub(r"!?\[([^\]\n]*)\]\([^)\n]*\)", r"\1", markdown)
    return " ".join(re.sub(r"(?m)^\|( --- \|)+$|^\s*(#+ |\* |```)|\\?\|", " ", re.sub(r"\*\*|~~", "", text)).split())


def address(url: str) -> tuple[str, str]:
    """``url`` as fetch writes it, and as pages are told apart. A ValueError when it is not one of a web page."""
    parts = urlsplit(url.strip())
    host = (parts.hostname or "").rstrip(".").encode("idna").decode()
    if parts.scheme not in ("http", "https") or not host or re.search(r"[\s<>\"\\^`{|}%:]", host):
        raise ValueError(f"{url!r} is not the address of a web page")
    port = f":{parts.port}" if parts.port not in (None, 80 if parts.scheme == "http" else 443) else ""
    path, query = parts.path or "/", f"?{parts.query}" if parts.query else ""
    kept = "%/:=&?~+!$,;'@()*[]"
    written = f"{parts.scheme}://{host}{port}{quote(path, kept)}{quote(query, kept)}" + (f"#{quote(parts.fragment, kept)}" if parts.fragment else "")
    asked = "&".join(part for part in parts.query.split("&") if part and not TRACKING.match(part))
    return written, host.removeprefix("www.") + port + unquote(path).rstrip("/") + "?" + unquote(asked)


class Web(App):
    # The data ``pages`` was made from.
    known: dict | None = None

    def check_state(self) -> None:
        if self.state == self.known:
            return
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        if not self.state["pages"]:
            raise ValueError("the data has no pages")
        # What the tools read, by address: each page's ``shown`` text, and what a search compares.
        pages: dict[str, dict] = {}
        for page in self.state["pages"]:
            written, key = address(page["url"])
            if key in pages:
                raise ValueError(f"{page['url']} and {pages[key]['url']} are the same address")
            if not page["title"].strip():
                raise ValueError(f"{page['url']} has an empty title")
            if "date" in page and (date.fromisoformat(page["date"]).isoformat() != page["date"] or page["date"] > self.today.isoformat()):
                raise ValueError(f"{page['url']}: its date {page['date']} is not YYYY-MM-DD, or is after the run's")
            if ("status" in page) == ("content" in page) or ("type" in page) != ("content" in page):
                raise ValueError(f"{page['url']} must have a type and content, or else a status")
            pages[key] = page | self.read(page, written)
        self.pages, self.known = pages, copy.deepcopy(self.state)

    def read(self, page: dict, written: str) -> dict:
        """What the tools need of ``page``: its Markdown as ``shown``, its text on one ``line``, the ``counts`` of its forms,
        its ``length`` in words, and its ``words`` and ``forms``."""
        content = page.get("content", "")
        if "content" in page and not content.strip() or len(content.encode()) > MOST_BYTES:
            raise ValueError(f"{page['url']} has no content, or more than {MOST_BYTES} bytes")
        opens = content.lstrip("\ufeff \t\r\n")[:20].lower()
        if opens.startswith("%pdf") or page.get("type") != "text/html" and opens.startswith(("<!doctype html", "<html")):
            raise ValueError(f"{page['url']} holds a PDF, or HTML that its type does not say")
        if page.get("type") == "application/json":
            try:
                json.loads(content)
            except (ValueError, RecursionError) as error:
                raise ValueError(f"{page['url']} is not JSON: {error}") from error
        shown, asides = content, ""
        if page.get("type") == "text/html":
            read = Markdown(content, written)
            shown, asides = read.text, "\n\n".join(read.asides)
            if not shown:
                raise ValueError(f"{page['url']} has no text: save it after its scripts have run")
            # title.py: the title goes on top, unless the page opens with it.
            first, title = (joined(words(text)) for text in (plain(shown.partition("\n")[0]), page["title"]))
            if first != title and not (shown.startswith("#") and first.strip() and (first in title or title in first)):
                shown = f"# {page['title'].strip()}\n\n{shown}"
        line = plain(f"{shown}\n\n{asides}") if page.get("type") in ("text/html", "text/markdown") else " ".join(shown.split())
        title, line, described = (unicodedata.normalize("NFC", text) for text in (page["title"], line, page.get("description", "")))
        named, held = ([form for text in texts for *_, form in forms(text)] for texts in ((title,), (line, described)))
        return {
            "written": written, "shown": shown, "line": line, "counts": Counter(named * 3 + held), "length": 3 * len(words(title)) + len(words(line)) + len(words(described)),
            "words": {"title": joined(words(title)), "body": joined([*words(line), "|", *words(described)])}, "forms": {"title": set(named), "body": set(held)},
        }

    # ------------------------------------------------------------------------------------------------
    # Reading a page.

    def fetch(self, url: str, max_length: int, start_index: int, raw: bool, timeout_ms: int) -> str:
        failed = "Error executing tool fetch: "
        try:
            written, key = address(url)
        except ValueError as error:
            raise ToolError(f"{failed}Input should be a valid URL, such as https://example.com/page") from error
        page = self.pages.get(key)
        if page is None:
            raise ToolError(f"{failed}Failed to fetch {written}: ConnectError('All connection attempts failed'). This page cannot be reached: try another one, or search for it")
        if "status" in page:
            raise ToolError(f"{failed}Failed to fetch {written} - status code {page['status']}")
        prefix, content = "", page["content"] if raw else page["shown"]
        if page["type"] != "text/markdown" and (raw or page["type"] != "text/html"):
            prefix = f"Content type {page['type']} cannot be simplified to markdown, but here is the raw content:\n"
        end = start_index + max_length
        part = content[start_index:end] or "<error>No more content available.</error>"
        if end < len(content):
            part += f"\n\n<error>Content truncated. Call the fetch tool with a start_index of {end} to get more content.</error>"
        return f"{prefix}Contents of {written}:\n{part}"

    # ------------------------------------------------------------------------------------------------
    # Searching.

    def brave_web_search(self, query: str, count: int, offset: int, text_decorations: bool, result_filter: list[str], freshness: str = "", goggles: str | list[str] = "", summary: bool = False, **_) -> str:
        if not query.strip():
            raise ToolError("Query cannot be empty")
        if len(re.split(r"\s+", query)) > 50:
            raise ToolError("Query cannot exceed 50 words")
        if goggles:
            raise ToolError("goggles is not supported here: leave it out, and use site: or - in the query")
        if summary:
            raise ToolError("summary is not supported here: leave it out, and read the results with fetch")
        if result_filter and "web" not in result_filter:
            raise ToolError("No web results found: result_filter leaves them out, and there are no others here. Leave it out, or add web to it")
        needed, sought = self.asked(unicodedata.normalize("NFC", re.sub("[“”„]", '"', query)))
        since, until = self.window(freshness)
        found = [page for page in self.pages.values() if (not freshness or since <= page.get("date", "") <= until) and all(any(holds(page) for holds in sides) for sides, _ in needed)]
        scores = [self.score(page, sought) for page in found]
        # With something that must be there, the other words only rank.
        if not any(positive for _, positive in needed):
            found, scores = [page for page, score in zip(found, scores, strict=True) if score], [score for score in scores if score]
        ranked = [found[index] for index in sorted(range(len(found)), key=lambda index: (-round(scores[index], 9), index))]
        shown = ranked[offset * count : (offset + 1) * count]
        if not shown:
            raise ToolError("No web results found. " + ("There are no more pages of them" if ranked else "Try other words, or fewer operators" + (", or no freshness" if freshness else "")))
        # Brave's server gives each result as a text of its own; here each is a line of one text.
        return "\n".join(json.dumps({"url": page["url"], "title": page["title"], "description": self.snippet(page, sought, text_decorations)}, ensure_ascii=False, separators=(",", ":")) for page in shown)

    def window(self, freshness: str) -> tuple[str, str]:
        """The first and last date ``freshness`` takes."""
        if freshness in DAYS:
            return (self.today - timedelta(DAYS[freshness])).isoformat(), self.today.isoformat()
        since, _, until = freshness.partition("to")
        try:
            if freshness and date.fromisoformat(since) > date.fromisoformat(until):
                raise ValueError("it ends before it starts")
        except ValueError as error:
            raise ToolError(f"freshness {freshness} is not a range of dates: {error}. Use YYYY-MM-DDtoYYYY-MM-DD, or pd, pw, pm or py") from error
        return since, until

    def asked(self, query: str) -> tuple[list[tuple[list, bool]], set[str]]:
        """What a page must satisfy, each a list of tests of which one must hold and whether one of them is not an
        exclusion, and the words that rank it."""
        if re.search(r"(^|[\s(])(-|NOT\s+)\(", query):
            raise ToolError("Brackets after - or NOT are not supported here. Exclude each word by itself: -one -two")
        terms: list[dict] = []
        sought: set[str] = set()
        word, minus = "", False
        for sign, operator, value in TERM.findall(query):
            if not sign and not operator and value in ("AND", "OR", "NOT"):
                word, minus = (word, True) if value == "NOT" else (value, minus)
                continue
            operator, phrase = operator.lower(), words(value)
            if operator and operator != "site" and operator not in FIELDS:
                raise ToolError(f"The operator {operator}: is not supported here. Use words, \"a phrase\", +, -, site:, intitle:, inbody:, AND, OR or NOT")
            if not phrase:
                continue
            minus = minus or sign == "-"
            if not minus and operator != "site":
                # A character is looked for by itself only when it has no neighbour.
                found = forms(value)
                sought |= {form for start, end, form in found if not re.match(f"[{UNSPACED}]", value[start]) or not any(first <= start and end <= last and (first, last) != (start, end) for first, last, _ in found)}
            term = {"tests": [self.test(operator, value, phrase, minus)], "positive": not minus, "must": bool(sign or operator or minus or word or value[0] == '"')}
            if terms and word == "OR":
                terms[-1] = {"tests": terms[-1]["tests"] + term["tests"], "positive": terms[-1]["positive"] or term["positive"], "must": True}
            else:
                if terms and word == "AND":
                    terms[-1]["must"] = True
                terms.append(term)
            word, minus = "", False
        return [(term["tests"], term["positive"]) for term in terms if term["must"]], sought - COMMON or sought

    @staticmethod
    def test(operator: str, value: str, phrase: list[str], minus: bool):
        """Whether a page has what one term names, or with ``minus`` has not."""
        if operator == "site":
            host, _, path = re.sub(r"^(https?://)?(\*?\.)?(www\.)?", "", value.strip('"').lower()).partition("/")

            def holds(page: dict) -> bool:
                parts = urlsplit(page["written"])
                return f".{parts.hostname}".endswith(f".{host}") and parts.path.lower().startswith(f"/{path}")
        else:
            # wifi, or one word with a hyphen, is also Wi-Fi.
            whole = folded(re.sub(r"[-\u2010\u2011]", "", value)) if len(phrase) == 1 or HYPHENED.fullmatch(value) else None

            def holds(page: dict) -> bool:
                return any(joined(phrase) in page["words"][field] or whole in page["forms"][field] for field in FIELDS[operator])
        return lambda page: holds(page) != minus

    def score(self, page: dict, sought: set[str]) -> float:
        """BM25 of ``page`` for the words ``sought``, among all the pages."""
        total, average = 0.0, sum(other["length"] for other in self.pages.values()) / len(self.pages)
        for word in sorted(sought):
            if times := page["counts"][word]:
                having = sum(word in other["counts"] for other in self.pages.values())
                total += math.log(1 + (len(self.pages) - having + 0.5) / (having + 0.5)) * times * 2.2 / (times + 1.2 * (0.25 + 0.75 * page["length"] / average))
        return total

    @staticmethod
    def snippet(page: dict, sought: set[str], decorated: bool) -> str:
        text = unicodedata.normalize("NFC", page.get("description", ""))
        if not text:
            line = page["line"]
            found = [(start, form) for start, _, form in forms(line) if form in sought]
            # The first place from which SNIPPET characters hold the most different words.
            best, start, last, held = 0, 0, 0, Counter()
            for first, (place, word) in enumerate(found):
                while last < len(found) and found[last][0] < place + SNIPPET - 40:
                    held[found[last][1]] += 1
                    last += 1
                if len(+held) > best:
                    best, start = len(+held), place
                held[found[first][1]] -= 1
            # A few words before it, and whole words at both ends.
            start = line.find(" ", start - 30) + 1 if start > 30 else 0
            end = start + SNIPPET
            if end < len(line) and (space := line.rfind(" ", start, end)) > start + SNIPPET // 2:
                end = space
            text = ("... " if start else "") + line[start:end] + (" ..." if end < len(line) else "")
        if decorated:
            kept, at = [], 0
            for start, end, form in forms(text):
                if form in sought and end > at:
                    kept += [text[at : max(start, at)], "<strong>", text[max(start, at) : end], "</strong>"]
                    at = end
            text = re.sub(r"</strong>(\s*)<strong>", r"\1", "".join([*kept, text[at:]]))
        return text
