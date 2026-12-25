"""A web browser, through Microsoft's Playwright MCP server, over the pages a case stores.

The tools, their schemas (connector.json), answers and errors are those of https://github.com/microsoft/playwright-mcp at 0.0.88 (commit 5c51bcf7), whose code
is packages/playwright-core/src/tools/backend of https://github.com/microsoft/playwright at 1.67.0-alpha-2026-12-21 (commit ba4fc360); Apache-2.0, see
LICENSE. The snapshot rewrites its ariaSnapshot.ts, ariaSnapshotDistiller.ts, roleUtils.ts, ariaSnapshotRenderer.ts and yaml.ts. ``browser_bookmarks`` and
``browser_history`` are ours, not Playwright's.

Left out is what needs a real browser: scripts, screenshots, coordinates, dragging, hovering, uploads, dialogs, and waiting, since nothing loads late. Refused
by name: a target that is not a ref, a regex, a file to save to, boxes, isolated contexts, other mouse buttons, keys but Enter, and what a page's script does.

What a form sends, and when, follows https://html.spec.whatwg.org/multipage/form-control-infrastructure.html. Checked before are required, min, max,
minlength, maxlength, step and the form of a number, a date, a time or an email; not pattern or the form of a url: a ``when`` can lead to an error page.

Where the real one would differ, or nothing is documented, the choice made here is this:
* no style sheet is read: hidden is what has ``hidden``, an inline display:none or visibility:hidden, or is in a closed <details> or <dialog>. An element has
  a ref when it holds a text or a thing such as a field or a picture. Refs are fPeE, element E of the case's page P, and stay the same, where
  the real ones count anew at each load;
* a snapshot comes in the answer. The real server writes the one after a click to a file, which the agent could not read;
* a call that fails changes nothing: the page stays, and of a form filled in part, no field. A form that is not valid is an error with the words Chrome shows
  beside the field, and a text longer than a field takes is refused, not cut;
* an address the case does not have fails with net::ERR_CONNECTION_TIMED_OUT, from a link or a form too. An address is the same with http or https, with or
  without www. or a last /, whatever the order of its parameters, and without what only tracks a visitor (utm_, fbclid, gclid);
* a new tab has no page before its first. An image that sends a form sends no coordinates. A text that is not HTML is shown as it is.

The data: ``pages``, as in apps/web-pages: each {url, title, type, content}, maybe with ``date`` and ``description``, not shown here. A page of an error has
its HTTP ``status``, 400 or more, and type and content only when the site sends a page with it. ``forms`` says what a POST does: {url, opens, maybe when}. The
first whose ``url`` is the form's action, and whose ``when``, {field: value}, is all in what was sent, leads to the page at ``opens``; the last of an address
has no ``when``. With the ``method`` get, it names the page that answers to any query at ``url`` that has no page of its own, as a search without results;
there the first page whose query differs only in case or spaces is the one meant. ``sent`` then has each POST, {url, page, fields, opens}, ``page`` the one
the form is on; a field sent more than once has a list. ``bookmarks``, each {url, title}, and ``visited``, each {url, title, date}, the oldest first, may be
there from the start. ``tabs``, each {history, at}, are the open ones, ``current`` the one in front; a page in a history is {url, maybe fields and focus}:
each field used, by its ref, with its text, whether it is checked (or a <details> open), or the places of its chosen options.

To store a real page, see apps/web-pages. Before saving it, mark what its style sheets hide, in the browser's console:
document.querySelectorAll("body *").forEach(e => { if (getComputedStyle(e).display == "none") e.hidden = true })
"""

import html
import json
import re
from contextlib import suppress
from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache, partial
from html.parser import HTMLParser
from http import HTTPStatus
from string import punctuation
from urllib.parse import parse_qsl, quote, unquote, urlencode, urljoin, urlsplit

from apps import App, ToolError, hits, problem


def record(needed: dict, more: dict | None = None) -> dict:
    return {"type": "object", "properties": needed | (more or {}), "required": list(needed), "additionalProperties": False}


TEXT, PLACE = {"type": "string"}, {"type": "integer", "minimum": 0}
SENT = {"type": "object", "additionalProperties": {"anyOf": [TEXT, {"type": "array", "items": TEXT}]}}
USED = {"type": "object", "additionalProperties": {"anyOf": [TEXT, {"type": "boolean"}, {"type": "array", "items": PLACE}]}}
TYPES = ["text/html", "text/markdown", "text/plain", "text/csv", "application/json", "application/xml"]
ERRORS = [int(status) for status in HTTPStatus if status >= 400]
PAGE = {"date": TEXT, "description": TEXT, "type": {"enum": TYPES}, "content": TEXT, "status": {"enum": ERRORS}}
ENTRY, URL, LINK = record({"url": TEXT}, {"fields": USED, "focus": TEXT}), {"url": TEXT, "opens": TEXT}, {"url": TEXT, "title": TEXT}
LISTS = {
    "pages": record(LINK, PAGE), "forms": record(URL, {"when": SENT, "method": {"enum": ["get", "post"]}}),
    "sent": record(URL | {"page": TEXT, "fields": SENT}), "bookmarks": record(LINK), "visited": record(LINK | {"date": TEXT}),
    "tabs": record({"history": {"type": "array", "items": ENTRY}, "at": PLACE}),
}
DATA = record({"pages": {}}, {name: {"type": "array", "items": item} for name, item in LISTS.items()} | {"current": PLACE})
BLANK = "about:blank"
EMAIL = re.compile(r"[\w.!#$%&'*+/=?^`{|}~-]+@[a-z\d]([a-z\d-]*[a-z\d])?(\.[a-z\d]([a-z\d-]*[a-z\d])?)*", re.IGNORECASE | re.ASCII)
# The most levels a page's elements may nest: more than a real page has, and few enough for Python's recursion.
DEEPEST = 120
TRACKING = re.compile(r"(utm_\w*|fbclid|gclid)$")
VOID = set("area base br col embed hr img input link meta param source track wbr".split())
# What is never shown; what is laid out inline, where any other element breaks the text around it; and what takes room though empty.
NEVER = set("head title script style noscript template meta link base datalist param source track area col colgroup".split())
INLINE = set(
    "a abbr acronym b bdi bdo big cite code data del dfn em font i img ins kbd label mark map nobr output picture q s samp small span strike strong "
    "sub sup svg time u var".split())
SIZED = set("img svg input button select textarea iframe video audio canvas meter progress hr object embed".split())
FIELDS = {"input", "select", "textarea", "button"}
# The open elements a start tag closes, up to the element that holds them.
CELLS, PARTS = {"td", "th"}, {"thead", "tbody", "tfoot"}
BLOCKS = "address article aside blockquote details div dl fieldset figure footer form h1 h2 h3 h4 h5 h6 header hr main nav ol p pre section table ul".split()
CLOSES = {
    "li": ({"li"}, {"ul", "ol", "menu"}), "dt": ({"dt", "dd"}, {"dl"}), "dd": ({"dt", "dd"}, {"dl"}), "tr": ({"tr"}, {"table"}), "a": ({"a"}, CELLS),
    **dict.fromkeys(CELLS, (CELLS, {"tr", "table"})), **dict.fromkeys(PARTS, (PARTS, {"table"})), "option": ({"option"}, {"select", "datalist"}),
    "optgroup": ({"optgroup", "option"}, {"select"}), **dict.fromkeys(BLOCKS, ({"p"}, CELLS | {"button", "caption"})),
}
# Roles: those of tags and of inputs; those that take no name, take it from what they hold, or do so within another's name; and those that
# a click does something to.
ROLES = dict(pair.split(":") for pair in (
    "article:article aside:complementary blockquote:blockquote button:button caption:caption code:code dd:definition del:deletion details:group dfn:term "
    "dialog:dialog dt:term em:emphasis fieldset:group figure:figure hr:separator ins:insertion li:listitem main:main mark:mark math:math menu:list meter:meter "
    "nav:navigation ol:list optgroup:group option:option output:status p:paragraph progress:progressbar search:search strong:strong sub:subscript "
    "sup:superscript svg:img table:table tbody:rowgroup textarea:textbox tfoot:rowgroup thead:rowgroup time:time tr:row ul:list").split()) | dict.fromkeys(
    ("h1", "h2", "h3", "h4", "h5", "h6"), "heading")
INPUTS = dict.fromkeys(("button", "image", "reset", "submit", "file"), "button") | {"checkbox": "checkbox", "radio": "radio"}
TYPED = dict.fromkeys(("text", "email", "password", "tel", "url"), "textbox") | {"search": "searchbox", "number": "spinbutton", "range": "slider"}
# The inputs whose value has a form of its own, as strftime writes it.
FORMS = {"date": "%Y-%m-%d", "time": "%H:%M", "month": "%Y-%m", "datetime-local": "%Y-%m-%dT%H:%M"}
SENDS, HERE = ("submit", "image"), ("", "_self", "_parent", "_top")
NAMELESS = set("caption code definition deletion emphasis generic insertion mark paragraph presentation strong subscript superscript term time".split())
PRESSED = set("button checkbox link menuitem menuitemcheckbox menuitemradio option radio switch tab treeitem".split())
FROM_CONTENT = PRESSED | set("cell columnheader gridcell heading row rowheader tooltip".split())
WITHIN = NAMELESS - {"generic"} | {"", "contentinfo", "list", "listitem", "none", "region", "row", "rowgroup", "table"}
CAPTIONS = {"fieldset": "legend", "figure": "figcaption", "table": "caption", "svg": "title"}
VALID = NAMELESS | FROM_CONTENT | WITHIN - {""} | {*ROLES.values(), *TYPED.values()} | set(
    "alert alertdialog application banner combobox contentinfo document feed form grid listbox log menu menubar note radiogroup tablist tabpanel toolbar "
    "tree treegrid".split())
shown = partial(json.dumps, ensure_ascii=False)


def flat(text: str) -> str:
    return " ".join(re.sub("[\u200b\u00ad]", "", text).split())


def refused(what: str, waited: str = "") -> ToolError:
    """``waited`` is what Playwright waited for in vain."""
    return ToolError(f"### Error\n{'Timeout' * bool(waited)}Error: {what}" + (f": Timeout 5000ms exceeded.\nCall log:\n  - {waited}" if waited else ""))


def unsupported(what: str) -> ToolError:
    return refused(f"{what} is not supported by this connector.")


class Element:
    """An element of a page, equal only to itself. ``ref`` is empty for one that is never shown. ``type`` is an input's or a button's,
    one that HTML does not know a text's or a submit button's, and the tag of any other."""

    def __init__(self, tag: str, given: dict[str, str], parent: "Element | None") -> None:
        self.tag, self.given, self.parent, self.ref, self.type = tag, given, parent, "", tag
        self.children: list[Element | str] = []
        self.style = re.sub(r"\s", "", given.get("style", "").lower())
        asked = given.get("type", "").strip().lower()
        if tag == "button":
            self.type = asked if asked in ("button", "reset") else "submit"
        elif tag == "input":
            self.type = asked if asked in {*INPUTS, *TYPED, *FORMS, "hidden", "color"} else "text"

    def elements(self) -> "list[Element]":
        return [child for child in self.children if isinstance(child, Element)]

    def all(self) -> "list[Element]":
        """The elements in it, in order."""
        return [one for child in self.elements() for one in (child, *child.all())]

    def up(self) -> "list[Element]":
        """It and the elements that hold it, itself first."""
        return [self, *(self.parent.up() if self.parent else [])]

    def listbox(self) -> bool:
        """Whether a <select> shows its options."""
        return "multiple" in self.given or (number(self.given.get("size")) or 0) > 1

    def nearest(self, *tags: str) -> "Element | None":
        return next((one for one in self.up() if one.tag in tags), None)

    def text(self) -> str:
        return "".join(child if isinstance(child, str) else child.text() for child in self.children if isinstance(child, str) or child.tag not in NEVER)


class Document(HTMLParser):
    """The HTML page at ``address``: its elements, ``all`` in order, by their ``refs`` and by their ``ids``, and the ``labels`` of each field."""

    def __init__(self, content: str, address: str, prefix: str) -> None:
        super().__init__()
        self.body = self.last = Element("body", {}, None)
        self.base = address
        self.feed(content)
        self.close()
        self.all = [self.body, *self.body.all()]
        self.ids = {one.given.get("id", ""): one for one in reversed(self.all)}
        self.refs = {f"{prefix}e{at}": one for at, one in enumerate((one for one in self.all if one.tag not in NEVER), 1)}
        for ref, one in self.refs.items():
            one.ref = ref
        # Of radio buttons of one name in one form, the last that is checked is.
        last = {(self.owner(one), one.given.get("name") or one): one for one in self.all if one.type == "radio" and "checked" in one.given}
        lasts = set(last.values())
        for one in self.all:
            if one.type == "radio" and "checked" in one.given and one not in lasts:
                del one.given["checked"]
        self.labels = [(one, self.labelled(one)) for one in self.all if one.tag == "label"]

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        given = {name: value or "" for name, value in reversed(attrs)}
        if tag == "base" and given.get("href"):
            self.base = joined(self.base, given["href"])
        if tag in ("html", "body"):
            self.body.given.update(given if tag == "body" else {})
            return
        closed, holders = CLOSES.get(tag, (set(), set()))
        nearest = next((one for one in self.last.up() if one.tag in closed | holders), None)
        if nearest and nearest.tag in closed:
            self.last = nearest.parent
        if tag == "tr" and self.last.tag == "table":
            self.handle_starttag("tbody", [])
        one = Element(tag, given, self.last)
        self.last.children.append(one)
        if tag not in VOID:
            self.last = one
            if len(one.up()) > DEEPEST:
                raise ValueError(f"{self.base}: its elements nest more than {DEEPEST} levels deep")

    def handle_endtag(self, tag: str) -> None:
        # A stray end tag in a cell does not close what the table is in.
        nearest = next((one for one in self.last.up() if one.tag in (tag, "table")), None)
        if nearest and nearest.tag == tag and nearest.parent:
            self.last = nearest.parent

    def handle_data(self, data: str) -> None:
        self.last.children.append(data)

    def labelled(self, label: Element) -> Element | None:
        """The control ``label`` is for."""
        inside = [self.ids.get(label.given["for"])] if "for" in label.given else label.all()
        return next((one for one in inside if one and one.tag in FIELDS | {"meter", "output", "progress"} and one.type != "hidden"), None)

    def fields(self, form: Element) -> list[Element]:
        return [one for one in self.all if one.tag in FIELDS and self.owner(one) is form]

    def owner(self, control: Element) -> Element | None:
        """The form ``control`` is part of."""
        form = self.ids.get(control.given["form"]) if "form" in control.given else control.nearest("form")
        return form if form and form.tag == "form" else None


document = lru_cache(256)(Document)


class Node:
    """A part of the snapshot: a role with its name and its states, and what is in it. ``derived``: its name is made from that."""

    def __init__(self, role: str, name: str = "") -> None:
        self.role, self.name, self.ref, self.pointer, self.active, self.derived = role, name, "", False, False, False
        self.marks, self.props, self.children = [], {}, []


class View:
    """A page as a tab shows it: ``entry`` is its place in the tab's history, with the state of its fields. ``derived`` are named by what they hold."""

    def __init__(self, page: Document, entry: dict) -> None:
        self.page, self.entry, self.used = page, entry, entry.get("fields", {})
        self.gone, self.sizes, self.derived = {}, {}, set()

    def value(self, one: Element) -> str:
        """The text of a field, as a browser cleans it, or the value of an option or a button."""
        text = one.text().replace("\r\n", "\n").removeprefix("\n") if one.tag == "textarea" else flat(one.text()) if one.tag == "option" else ""
        text = self.used.get(one.ref, text if one.tag == "textarea" else one.given.get("value", text))
        if one.type == "color":
            return text.lower() if re.fullmatch("#[0-9a-f]{6}", text, re.IGNORECASE) else "#000000"
        if one.type != "range":
            return text
        low, high, step = (number(one.given.get(key)) for key in ("min", "max", "step"))
        low, step = low or Decimal(0), Decimal(1) if step is None or step <= 0 else step
        high = max(low, Decimal(100) if high is None else high)
        at = min(max(low + (high - low) / 2 if (at := number(text)) is None else at, low), high)
        if one.given.get("step") != "any":
            steps = ((at - low) / step).to_integral_value(ROUND_HALF_UP)
            at = low + step * (steps if low + step * steps <= high else steps - 1)
        return format(at.normalize(), "f")

    @staticmethod
    def options(select: Element) -> list[Element]:
        return [one for one in select.all() if one.tag == "option"]

    def chosen(self, select: Element) -> list[int]:
        """The places of the chosen options of ``select``."""
        options = list(enumerate(self.options(select)))
        marked = [at for at, option in options if "selected" in option.given]
        first = [] if select.listbox() else [at for at, option in options if not self.disabled(option)][:1]
        return self.used.get(select.ref, marked if "multiple" in select.given else marked[-1:] or first)

    def disabled(self, one: Element) -> bool:
        chain = one.up()
        held = any(holder.tag == "fieldset" and "disabled" in holder.given and inner.tag != "legend" for inner, holder in zip(chain, chain[1:]))
        held = held or "disabled" in one.given or one.parent is not None and one.parent.tag == "optgroup" and "disabled" in one.parent.given
        return held and one.tag in FIELDS | {"option", "optgroup"}

    def on(self, one: Element) -> bool:
        """Whether a checkbox or radio button is checked, or a <details> open."""
        return self.used.get(one.ref, ("open" if one.tag == "details" else "checked") in one.given)

    def hidden(self, one: Element) -> bool:
        """Whether ``one`` is not on the page as it is shown."""
        if one not in self.gone:
            holder = one.parent
            folded = holder and holder.tag == "details" and one.tag != "summary" and not self.on(holder) or one.tag == "dialog" and "open" not in one.given
            unseen = "hidden" in one.given or one.type == "hidden" or re.search(r"(^|;)(display:none|visibility:hidden)", one.style)
            self.gone[one] = bool(one.tag in NEVER or folded or unseen or holder and self.hidden(holder))
        return self.gone[one]

    def sized(self, one: Element) -> bool:
        """Whether ``one`` takes room on the page."""
        if one not in self.sizes:
            select = one.nearest("select") if one.tag in ("option", "optgroup") else None
            self.sizes[one] = not self.hidden(one) and (select.listbox() if select else one.tag in SIZED or self.pressed(one) or any(
                not child.isspace() if isinstance(child, str) else self.sized(child) for child in one.children))
        return self.sizes[one]

    def pressed(self, one: Element) -> bool:
        """Whether a click does something to ``one``, by its role or its script."""
        return one.tag == "summary" or "onclick" in one.given or self.role(one) in PRESSED

    def role(self, one: Element) -> str:
        asked = next((role for role in one.given.get("role", "").lower().split() if role in VALID), "")
        kept = one.tag in FIELDS or one.tag == "a" and "href" in one.given or "tabindex" in one.given
        return self.native(one) if not asked or asked in ("none", "presentation") and kept else asked

    def native(self, one: Element) -> str:
        """The role of ``one`` by its tag; none is empty."""
        tag, given = one.tag, one.given
        if tag in ("li", "tr", *CELLS, *PARTS):
            holder = one.nearest("table") if tag != "li" else one.parent
            role = holder.given.get("role", "").lower() if holder else ""
            if role in ("none", "presentation"):
                return role
            if tag in CELLS:
                scope = given.get("scope") or "row" * any(cell.tag == "td" and cell.text().strip() for cell in one.parent.elements())
                return ("rowheader" if scope.startswith("row") else "columnheader") if tag == "th" else "gridcell" if role in ("grid", "treegrid") else "cell"
        if tag == "input":
            return {**INPUTS, **TYPED, "hidden": ""}.get(one.type, "textbox")
        if tag == "img":
            return "presentation" if given.get("alt") == "" and not {"title", "tabindex", "aria-label", "aria-labelledby"} & set(given) else "img"
        if tag in ("a", "select"):
            return ("link" if "href" in given else "") if tag == "a" else "listbox" if one.listbox() else "combobox"
        if tag in ("header", "footer"):
            return "" if one.nearest("article", "aside", "main", "nav", "section") else "banner" if tag == "header" else "contentinfo"
        if tag in ("form", "section"):
            return ("form" if tag == "form" else "region") if {"aria-label", "aria-labelledby"} & set(given) else ""
        return ROLES.get(tag, "")

    def name(self, one: Element) -> str:
        return "" if self.role(one) in NAMELESS else flat(self.reads(one, "self", False, set()))

    def reads(self, one: Element, how: str, unseen: bool, seen: set[Element]) -> str:
        """What ``one`` reads as in a name (roleUtils.ts, getTextAlternativeInternal). ``how`` it is reached: the ``self`` that is
        named, ``within`` it, or as a ``label``, which is all read, and heard also when it is itself ``unseen``."""
        given, tag, role, title = one.given, one.tag, self.role(one), one.given.get("title", "")
        mute = self.hidden(one) or any(holder.given.get("aria-hidden", "").lower() == "true" for holder in one.up())
        if one in seen or tag != "title" and (tag in NEVER or mute and not unseen) or tag == "img" and role in ("none", "presentation"):
            return ""
        by = [found for name in given.get("aria-labelledby", "").split() if (found := self.page.ids.get(name))] if how != "label" else []
        if by and (said := " ".join(self.reads(label, "label", True, seen) for label in by)).strip():
            return said
        seen.add(one)
        labels = [label for label, control in self.page.labels if control is one] if how != "label" else []
        caption = next((child for child in one.elements() if child.tag == CAPTIONS.get(tag)), None)
        if how != "self" and role in ("textbox", "searchbox", "combobox", "listbox", *TYPED.values()):
            return " ".join(flat(self.options(one)[at].text()) for at in self.chosen(one)) if tag == "select" else self.value(one)
        if given.get("aria-label", "").strip():
            return given["aria-label"]
        if labels or caption:
            return " ".join(self.reads(label, "label", True, seen) for label in labels or [caption])
        if tag in ("input", "img", "textarea", "select"):
            usual = {"submit": "Submit", "reset": "Reset", "image": "Submit", "file": "Choose File"}.get(one.type, given.get("placeholder", ""))
            return given.get("alt", "").strip() or one.type in ("button", "submit", "reset") and given.get("value", "").strip() or title or usual
        said, named = given.get("label", "") if tag in ("option", "optgroup") else "", False
        if not said and (role in FROM_CONTENT or how == "within" and role in WITHIN or how == "label" or tag == "summary"):
            for child in one.children if tag != "details" or self.on(one) else one.elements():
                part = child if isinstance(child, str) else self.reads(child, "label" if how == "label" else "within", unseen, seen)
                said += part if isinstance(child, str) or child.tag in INLINE else f" {part} "
                named = named or not isinstance(child, str) and bool(part.strip()) and not self.unmarked(child)
            if how == "self" and named:
                self.derived.add(one)
        return said if said.strip() or how != "self" and said else title

    def lines(self, root: Element | None = None, depth: int = 0) -> list[str]:
        """The snapshot's lines, of ``root`` or the whole page, to ``depth`` levels when it is not 0."""
        top = Node("fragment")
        self.visit(top, root or self.page.body, False)
        self.distill(top, [])
        return [line for child in top.children for line in write(child, 0, depth, True)]

    def visit(self, into: Node, one: Element, pointer: bool) -> None:
        """Adds ``one``, and all in it, to ``into`` (ariaSnapshot.ts, generateAriaTree)."""
        if self.hidden(one):
            return
        pointer = "cursor:pointer" in one.style or pointer and "cursor:" not in one.style or one.tag == "a" and "href" in one.given
        node = self.node(one, pointer)
        at = node or into
        into.children += [node] if node else []
        around = "" if one.tag in INLINE or "-" in one.tag else " "
        at.children.append(around)
        for child in one.children if one.tag not in ("svg", "iframe", "textarea") else ():
            if isinstance(child, Element):
                self.visit(at, child, pointer)
            elif (one.tag != "details" or self.on(one)) and not (one.tag == "option" and one.given.get("label")):
                at.children.append(child)
        at.children.append(around)

    def unmarked(self, one: Element) -> bool:
        """Whether ``one`` is only a text in the line."""
        return self.role(one) in ("", "generic") and one.tag in INLINE and [type(child) for child in one.children] == [str]

    def node(self, one: Element, pointer: bool) -> Node | None:
        role, given = "iframe" if one.tag == "iframe" else self.role(one) or "generic", one.given
        if role in ("presentation", "none") or self.unmarked(one):
            return None
        node = Node(role, self.name(one))
        node.active, node.derived = one.ref == self.entry.get("focus", self.page.body.ref), one in self.derived and role not in ("columnheader", "rowheader")
        if self.sized(one):
            # A <summary> of an icon alone is kept, as what a click acts on.
            node.ref, node.pointer = one.ref, pointer or one.tag == "summary" and not (one.text().strip() or any(map(self.sized, one.elements())))
        states = ("checked", "expanded", "invalid", "pressed", "required", "selected", "hidden", "level")
        aria = {key: given.get(f"aria-{key}", "").strip().lower() for key in states}
        if one.type in ("checkbox", "radio"):
            aria["checked"] = str(self.on(one)).lower()
        if one.tag == "option" and (select := one.nearest("select")):
            aria["selected"] = str(self.options(select).index(one) in self.chosen(select)).lower()
        aria["required"] = "true" if one.tag in FIELDS and "required" in given else aria["required"]
        level = one.tag[1] if re.fullmatch("h[1-6]", one.tag) else aria["level"]
        off = self.disabled(one) or given.get("aria-disabled", "").lower() == "true"
        states = {key: {"mixed": f"{key}=mixed", "true": key}.get(value) for key, value in aria.items()}
        node.marks = [mark for mark in (
            states["checked"], off and "disabled", states["expanded"], node.active and "active", states["invalid"],
            re.fullmatch("[1-9]", level) and f"level={level}", states["pressed"], states["required"], states["selected"],
            aria["hidden"] == "true" and "aria-hidden") if mark]
        if one.tag == "textarea" or one.tag == "input" and one.type not in ("checkbox", "radio", "file"):
            node.children = [self.value(one)]
        if role == "link" and "href" in given:
            base, whole = self.page.base, joined(self.page.base, given["href"])
            shorter = (whole.removeprefix(base), re.sub(r"^\w+://[^/]*", "", whole))
            node.props["url"] = next((short for short in shorter if short != whole and joined(base, short) == whole), whole)
        if role == "textbox" and given.get("placeholder", node.name) != node.name:
            node.props["placeholder"] = given["placeholder"]
        return node

    def distill(self, node: Node, above: list[Node]) -> tuple[str, bool]:
        """Takes out of ``node`` what says nothing new (ariaSnapshotDistiller.ts). What becomes of it: "remove", "unwrap" or nothing;
        and whether it holds a bare text, which the name of what holds it repeats, but which alone would not say what is named."""
        children, bare, text = [], False, ""
        for child in node.children:
            fate, more = ("", False) if isinstance(child, str) else self.distill(child, [*above, node])
            children += child.children if fate == "unwrap" else [child] if not fate else []
            bare = bare or more
        node.children = []
        for child in [*children, None]:
            text += child if isinstance(child, str) else ""
            if not isinstance(child, str):
                node.children += [part for part in (flat(text), child) if part]
                text = ""
        if node.children == [node.name]:
            node.children = []
        clicked = node.ref and node.pointer and not any(holder.ref and holder.pointer for holder in above)
        if node.role != "generic":
            if node.derived and node.children and not bare and any(isinstance(child, Node) for child in node.children):
                node.name = ""
            return "remove" if node.role == "img" and not node.name and not node.children and not clicked else "", bare and not node.name
        only = node.children[0] if len(node.children) == 1 else None
        if isinstance(only, Node) and only.role == "generic" and not (only.name or only.active) and [type(child) for child in only.children] == [str]:
            node.children, only = only.children, only.children[0]
        if above[-1].name and not node.active and above[-1].name == (only if not node.name else node.name if not node.children else None):
            return "remove", True
        if node.name or len(node.children) > 1 or any(isinstance(child, str) or not child.ref for child in node.children) or not node.children and clicked:
            return "", bare or bool(node.ref) and isinstance(only, str)
        return "unwrap", bare


def write(node: Node | str, depth: int, most: int, pointers: bool) -> list[str]:
    """``node`` as lines of YAML (ariaSnapshotRenderer.ts), with a pointer only on the outermost that has one."""
    indent = "  " * depth + "- "
    if isinstance(node, str):
        return [f"{indent}text: {yaml(node)}"]
    pointed = bool(node.ref and pointers and node.pointer)
    marks = node.marks + [f"ref={node.ref}"] * bool(node.ref) + ["cursor=pointer"] * pointed
    key = node.role + (f" {shown(node.name)}" if 0 < len(node.name) <= 900 else "") + "".join(f" [{mark}]" for mark in marks)
    key = indent + ("'" + key.replace("'", "''") + "'" if quoted(key) else key)
    only = [type(child) for child in node.children] == [str]
    if only and not node.props:
        return [f"{key}: {yaml(node.children[0])}"]
    below = [line for child in node.children if only or not most or depth != most for line in write(child, depth + 1, most, pointers and not pointed)]
    props = [f"  {indent}/{name}: " + (shown(value) if len(value) > 1 and value[0] == value[-1] == "/" else yaml(value)) for name, value in node.props.items()]
    return [key + ":" * bool(below or props), *props, *below]


def quoted(text: str) -> bool:
    """Whether YAML needs quotes around ``text`` (yaml.ts)."""
    numbers = r"[-+]?(\d+\.?\d*|\.\d+)(e[-+]?\d+)?|0x[\da-f]+|0o[0-7]+|0b[01]+|[-+]?infinity|[-+]?\.(inf|nan)"
    return bool(
        not text or text != text.strip() or re.search(r"[\x00-\x1f\x7f-\x9f{}`]|^[-&*\],?!>|@\"'#%\[]|:(\s|$)|\s#", text)
        or re.fullmatch(f"y|n|yes|no|true|false|on|off|null|~|{numbers}", text, re.IGNORECASE | re.ASCII))


def yaml(text: str) -> str:
    known = {"\\": "\\\\", '"': '\\"', "\b": "\\b", "\f": "\\f", "\n": "\\n", "\r": "\\r", "\t": "\\t"}
    return '"' + re.sub(r'[\\"\x00-\x1f\x7f-\x9f]', lambda found: known.get(found[0], f"\\x{ord(found[0]):02x}"), text) + '"' if quoted(text) else text


def number(text: str | None) -> Decimal | None:
    """``text`` as a number, when it is one as HTML writes them."""
    return Decimal(text) if text and re.fullmatch(r"-?(\d+(\.\d+)?|\.\d+)(e[-+]?\d{1,3})?", text, re.IGNORECASE | re.ASCII) else None


def unfit(one: Element, text: str) -> str:
    """Why the input or textarea ``one`` cannot hold ``text``; empty when it can."""
    if one.type in FORMS and text:
        for form in (FORMS[one.type], FORMS[one.type] + ":%S" * ("%M" in FORMS[one.type])):
            with suppress(ValueError):
                if datetime.strptime(text, form).strftime(form) == text:
                    return ""
        return f"Malformed value: a {one.type} is written {datetime(2026, 1, 31, 9, 30).strftime(FORMS[one.type])}"
    if one.type in ("number", "range"):
        return f"Cannot type text into input[type={one.type}]" if text and number(text) is None else ""
    if one.type == "color":
        return "" if re.fullmatch("#[0-9a-f]{6}", text, re.IGNORECASE) else "Malformed value: a color is written #1a2b3c"
    if one.type not in {*TYPED, *FORMS, "textarea"}:
        return f'Input of type "{one.type}" cannot be filled'
    most = number(one.given.get("maxlength"))
    return f"it holds {most} characters at most, not {len(text)}" if most is not None and len(text) > most >= 0 else ""


def flaw(view: View, one: Element, fields: list[Element]) -> str:
    """Why ``one`` keeps its form, of ``fields``, from being sent, in Chrome's words; empty when it does not."""
    given, value = one.given, view.value(one)
    group = [other for other in fields if other.type == "radio" and other.given.get("name") == given.get("name")] if one.type == "radio" else [one]
    missing = not any(map(view.on, group)) if one.type in ("checkbox", "radio") else not value
    if one.tag == "select":
        missing = not any(view.value(view.options(one)[at]) for at in view.chosen(one))
    if missing and any("required" in other.given for other in group):
        usual = {"radio": "select one of these options", "checkbox": "check this box if you want to proceed", "select": "select an item in the list"}
        return f"Please {usual.get(one.type, 'fill out this field')}."
    if value and one.type == "email" and not all(EMAIL.fullmatch(part.strip()) for part in (value.split(",") if "multiple" in given else [value])):
        return "Please enter an email address."
    least = number(given.get("minlength")) if one.type in {*TYPED, "textarea"} - {"number", "range"} and one.ref in view.used and value else None
    if least is not None and len(value) < least:
        return f"Please lengthen this text to {least} characters or more (you are currently using {len(value)} characters)."
    if one.type in FORMS or one.type == "number":
        at, low, high = (number(text) if one.type not in FORMS else text or None for text in (value, given.get("min"), given.get("max")))
        if at is not None and (low is not None and at < low or high is not None and at > high):
            return f"Value must be from {low if low is not None else 'any'} to {high if high is not None else 'any'}."
        step = number(given.get("step")) or 1
        if one.type == "number" and at is not None and given.get("step") != "any":
            between = (at - (low if low is not None else number(given.get("value")) or 0)) / (step if step > 0 else 1)
            return "" if between == between.to_integral_value() else "Please enter a valid value: it is not a whole number of steps."
        if len(value.partition(":")[2]) > 2 and "step" not in given:
            return "Please enter a valid value: it has no seconds."
    return ""


def joined(base: str, link: str) -> str:
    """The whole address of ``link`` on the page at ``base``, as a browser writes it."""
    link = re.sub(r"[\t\r\n]", "", link.strip())
    try:
        return address(urljoin(base, link) + "#" * link.endswith("#"))[0]
    except ValueError:
        return link


def address(url: str) -> tuple[str, tuple]:
    """``url`` as a browser writes it, and as pages are told apart. A ValueError when it is not one of a web page."""
    parts = urlsplit(url.strip())
    host = (parts.hostname or "").rstrip(".").encode("idna").decode()
    if parts.scheme not in ("http", "https") or not host or re.search(r"[\s<>\"\\^`{|}%:]", host):
        raise ValueError(f"{url!r} is not the address of a web page")
    host += f":{parts.port}" if parts.port not in (None, 80 if parts.scheme == "http" else 443) else ""
    coded = ((parts.path or "/", '"#<>?`{}^'), (parts.query, "\"#<>'"), (parts.fragment, '"<>`'))
    path, query, fragment = (quote(part, "".join(set(punctuation) - set(those))) for part, those in coded)
    asked = sorted(pair for pair in parse_qsl(parts.query, keep_blank_values=True, max_num_fields=1000) if not TRACKING.match(pair[0]))
    written = parts._replace(netloc=host, path=path, query=query, fragment=fragment).geturl() + "#" * (url.strip().endswith("#") and not fragment)
    return written, (host.removeprefix("www.") + unquote(path).rstrip("/"), *asked)


def js(*texts: str) -> str:
    """``texts`` as JavaScript, a list when there is not one."""
    said = ["'" + shown(text)[1:-1].replace('\\"', '"').replace("'", "\\'") + "'" for text in texts]
    return said[0] if len(said) == 1 else f"[{', '.join(said)}]"


class Playwright(App):
    def check_state(self) -> None:
        if wrong := problem(DATA, self.state, "the data", {}):
            raise ValueError(wrong)
        for name in (*LISTS, "current"):
            self.state.setdefault(name, [] if name in LISTS else 0)
        tabs, self.pages, self.rules, self.others = self.state["tabs"], {}, {}, {}
        for page in self.state["pages"]:
            url, key, content = page["url"], address(page["url"])[1], page.get("content")
            if key in self.pages or urlsplit(url).fragment or not flat(page["title"]):
                raise ValueError(f"{url} is there twice, or has a # in it, or an empty title")
            if ("type" in page) != (content is not None) or content is None and "status" not in page or content is not None and not content.strip():
                raise ValueError(f"{url} must have a type and content, or else a status")
            self.pages[key] = page
            if content:
                self.view({"url": url})
        for rule in self.state["forms"]:
            page, key = self.stored(rule["opens"]), address(rule["url"])[1]
            if rule.get("method") != "get":
                self.rules.setdefault(key, []).append(rule)
            elif len(key) > 1 or key[0] in self.others or "when" in rule:
                raise ValueError(f"the get form {rule['url']} is there twice, or has a query or a when")
            else:
                self.others[key[0]] = page
        for rules in self.rules.values():
            if [rule for rule in rules if not rule.get("when")] != rules[-1:]:
                raise ValueError(f"the forms sent to {rules[0]['url']}: the last, and only the last, has no when")
        for sent in self.state["sent"]:
            if self.stored(sent["page"]) and self.rule(address(sent["url"])[1], sent["fields"]) != sent["opens"]:
                raise ValueError(f"what was sent to {sent['url']} does not lead to {sent['opens']}")
        if len({address(page["url"])[1] for page in self.state["bookmarks"]}) < len(self.state["bookmarks"]) or self.state["current"] >= max(len(tabs), 1):
            raise ValueError("a page is bookmarked twice, or current is no tab")
        days = [visit["date"] for visit in self.state["visited"] if address(visit["url"])]
        if days != sorted(days) or any(date.fromisoformat(day).isoformat() != day or day > self.today.isoformat() for day in days):
            raise ValueError("the dates of the visits are not YYYY-MM-DD, the oldest first, up to the run's")
        for tab in tabs:
            if tab["at"] >= len(tab["history"]):
                raise ValueError(f"a tab's history has no place {tab['at']}")
            for entry in tab["history"]:
                self.check_fields(self.view(entry))

    @staticmethod
    def check_fields(view: View) -> None:
        for ref in [*view.used, *([view.entry["focus"]] if "focus" in view.entry else [])]:
            one, used = view.page.refs.get(ref, view.page.body), view.used.get(ref)
            if one.tag == "select" and isinstance(used, list):
                right = used == sorted(set(used)) and used[-1:] < [len(view.options(one))] and ("multiple" in one.given or len(used) < 2)
            elif one.type in ("checkbox", "radio", "details") or not isinstance(used, str):
                right = isinstance(used, bool) and one.type in ("checkbox", "radio", "details") or used is None and ref in view.page.refs
            else:
                right = one.tag in ("input", "textarea") and not unfit(one, used)
            if not right:
                raise ValueError(f"{view.entry['url']}: {ref} is no element, or no field that can hold {used!r}")

    def found(self, key: tuple) -> dict:
        """The page at the address ``key``; empty when there is none. A get form's rule answers to what no page matches, and there, as in a
        search, case and spaces around the words do not matter."""
        def loose(pairs: tuple) -> list[tuple[str, str]]:
            return sorted((name, " ".join(value.split()).casefold()) for name, value in pairs)

        if key in self.pages or len(key) == 1 or key[0] not in self.others:
            return self.pages.get(key, {})
        return next((page for other, page in self.pages.items() if other[0] == key[0] and loose(other[1:]) == loose(key[1:])), self.others[key[0]])

    def stored(self, url: str) -> dict:
        """The page at ``url``, which a browser can show."""
        page = self.found(address(url)[1])
        if "content" not in page:
            raise ValueError(f"no page is stored for {url}")
        return page

    def view(self, entry: dict) -> View:
        page = {"type": "text/html", "content": ""} if entry["url"] == BLANK else self.stored(entry["url"])
        content = page["content"] if page["type"] == "text/html" else f"<pre>{html.escape(page['content'])}</pre>"
        # As in a real browser, where each page loaded has refs of its own, one of another page is not found here.
        prefix = f"f{list(self.pages).index(address(page['url'])[1]) + 1}" if entry["url"] != BLANK else ""
        return View(document(content, entry["url"].partition("#")[0], prefix), entry)

    def rule(self, key: tuple, fields: dict) -> str | None:
        """Where a POST of ``fields`` to the address ``key`` leads; None when the case does not say."""
        return next((rule["opens"] for rule in self.rules.get(key, []) if rule.get("when", {}).items() <= fields.items()), None)

    def tab(self) -> dict:
        """The tab in front, a new one when none is open."""
        if not self.state["tabs"]:
            self.state["tabs"].append({"history": [{"url": BLANK}], "at": 0})
        return self.state["tabs"][self.state["current"]]

    def entry(self) -> dict:
        return self.tab()["history"][self.tab()["at"]]

    @staticmethod
    def reach(url: str, call: str) -> tuple[str, tuple]:
        """The ``address`` of a page the agent asks for."""
        try:
            return address(url)
        except ValueError as error:
            raise refused(f"{call}: Protocol error (Page.navigate): Cannot navigate to invalid URL {shown(url)}") from error

    def open(self, url: str, call: str, aside: bool = False) -> None:
        """Opens ``url`` in the tab in front, or ``aside`` in a new one behind it; ``call`` is Playwright's name of what does."""
        tab, entry = self.tab(), {"url": BLANK}
        if aside:
            self.state["tabs"].append(tab := {"history": [dict(entry)], "at": 0})
        now = tab["history"][tab["at"]]
        if url != BLANK:
            written, key = self.reach(url, call)
            if "content" not in (page := self.found(key)):
                why = f"ERR_HTTP_RESPONSE_CODE_FAILURE at {written} (HTTP status {page['status']})" if page else f"ERR_CONNECTION_TIMED_OUT at {written}"
                raise refused(f"{call}: net::{why}\nCall log:\n  - navigating to {shown(url)}, waiting until \"domcontentloaded\"")
            _, mark, place = written.partition("#")
            # A place on the page that is open already: nothing is loaded.
            stays = mark and now["url"] != BLANK and address(now["url"])[1] == key and "fields" in now
            whole = address(page["url"])[0] if key in self.pages else written.partition("#")[0]
            entry = {"url": whole + mark + place} | ({"fields": dict(now["fields"])} if stays else {})
            self.state["visited"].append({"url": entry["url"], "title": flat(page["title"]), "date": self.today.isoformat()})
        tab["history"] = [*(tab["history"][: tab["at"] + 1] if now["url"] != BLANK else []), entry]
        tab["at"] = len(tab["history"]) - 1

    @staticmethod
    def whole(url: str) -> str:
        """The address the agent gave, with its scheme (tab.ts, checkUrlAndNavigate)."""
        url = url.strip()
        if not re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*://|(about|data|blob|javascript):", url, re.IGNORECASE):
            return ("http://" if url.startswith(("localhost", "127.0.0.1", "0.0.0.0", "[::1]")) else "https://") + url
        if not re.match("https?:|about:blank$", url):
            raise unsupported(f"An address that begins with {url.partition(':')[0]}:")
        return url

    def answer(self, result: str = "", code: list[str] | None = None, snapshot: bool = True, lines: list[str] | None = None) -> str:
        """What a tool answers (response.ts)."""
        parts = [f"### Result\n{result}"] * bool(result) + ["### Ran Playwright code\n```js\n" + "\n".join(code or []) + "\n```"] * bool(code)
        if snapshot:
            entry = self.entry()
            page = {} if entry["url"] == BLANK else self.stored(entry["url"])
            status = f"\n- HTTP status: {page['status']} {HTTPStatus(page['status']).phrase}" if "status" in page else ""
            parts += [f"### Open tabs\n{self.listed()}"] * (len(self.state["tabs"]) != 1)
            parts.append(f"### Page\n- Page URL: {entry['url']}" + (f"\n- Page Title: {flat(page['title'])}{status}" if page else ""))
            parts.append("### Snapshot\n```yaml\n" + "\n".join(self.view(entry).lines() if lines is None else lines) + "\n```")
        return "\n".join(parts)

    def listed(self) -> str:
        """The open tabs (response.ts, renderTabsMarkdown)."""
        lines = []
        for at, url in enumerate(tab["history"][tab["at"]]["url"] for tab in self.state["tabs"]):
            title = flat(self.stored(url)["title"]) if url != BLANK else ""
            lines.append(f"- {at}:{' (current)' if at == self.state['current'] else ''} [{title}]({url})")
        return "\n".join(lines) or "No open tabs. Navigate to a URL to create one."

    def browser_navigate(self, url: str) -> str:
        url = self.whole(url)
        self.open(url, "page.goto")
        return self.answer(code=[f"await page.goto({js(url)});"])

    def browser_navigate_back(self) -> str:
        tab = self.tab()
        tab["at"] = max(tab["at"] - 1, 0)
        return self.answer(code=["await page.goBack();"])

    def browser_close(self) -> str:
        self.state["tabs"], self.state["current"] = [], 0
        return self.answer(self.listed(), ["await browser.close();"], snapshot=False)

    def browser_tabs(self, action: str, index: float | None = None, url: str = "", isolatedContext: str = "") -> str:
        tabs, front, code = self.state["tabs"], self.state["current"], []
        at = front if index is None and action == "close" else index
        if isolatedContext not in ("", "default"):
            raise unsupported("isolatedContext")
        if action in ("select", "close") and at not in range(len(tabs)):
            raise refused(f"Tab {at} not found" if at is not None else "Tab index is required")
        if action == "list":
            self.tab()
        elif action == "select":
            self.state["current"] = int(at)
        elif action == "close":
            del tabs[int(at)]
            # The one after it comes to the front, or the last.
            self.state["current"] = max(min(front - (at < front), len(tabs) - 1), 0)
        else:
            tabs.append({"history": [{"url": BLANK}], "at": 0})
            self.state["current"] = len(tabs) - 1
            if url.strip():
                self.open(self.whole(url), "page.goto")
                code = [f"await page.goto({js(self.whole(url))});"]
        return self.answer(self.listed(), code, snapshot=bool(code))

    def browser_snapshot(self, target: str = "", filename: str = "", depth: float = 0, boxes: bool = False) -> str:
        if filename or boxes:
            raise unsupported("filename" if filename else "boxes")
        if not depth >= 0 or depth % 1 != 0:
            raise refused("depth must be a whole number of levels")
        view = self.view(self.entry())
        return self.answer(lines=view.lines(self.find(view, target) if target else None, int(depth)))

    def browser_find(self, text: str = "", regex: str = "", maxResults: float | None = None, filename: str = "") -> str:
        if regex or filename:
            raise unsupported("regex" if regex else "filename")
        if not text or maxResults is not None and (not maxResults > 0 or maxResults % 1 != 0):
            raise ToolError(f"### Error\n{'"maxResults" must be a positive integer.' if text else 'Provide "text" to search for.'}")
        lines, windows, snippets = self.view(self.entry()).lines(), [], []
        found = [at for at, line in enumerate(lines) if text.lower() in line.lower()]
        if not found:
            return self.answer(f'No matches found for "{text}".', snapshot=False)
        kept = found[: int(maxResults or len(found))]
        for at in kept:
            start = windows.pop().start if windows and at - 3 <= windows[-1].stop else max(at - 3, 0)
            windows.append(range(start, min(at + 4, len(lines))))
        for window in windows:
            # The lines that hold it, down to it.
            above, indent = [], len(lines[window.start]) - len(lines[window.start].lstrip())
            for line in lines[: window.start][::-1]:
                if (outer := len(line) - len(line.lstrip())) < indent:
                    above, indent = [line, *above], outer
            snippets.append("\n".join(above + lines[window.start : window.stop]))
        head = f'Found {len(found)} match{"es" * (len(found) > 1)} for "{text}"' + f" (showing first {len(kept)})" * (len(kept) < len(found))
        return self.answer(f"{head}:\n\n" + "\n\n----\n\n".join(snippets), snapshot=False)

    @staticmethod
    def find(view: View, target: str) -> Element:
        """The element whose ref is ``target``."""
        if not re.fullmatch(r"(f\d+)?e\d+", target, re.ASCII):
            raise refused(f'"{target}" is not a valid target. A selector is not supported by this connector: use a ref from the page snapshot (e.g. "f1e5").')
        one = view.page.refs.get(target)
        if one is None or not view.sized(one):
            raise refused(f"Ref {target} not found in the current page snapshot. Try capturing new snapshot.")
        return one

    def browser_click(self, target: str, element: str = "", doubleClick: bool = False, button: str = "left", modifiers: list[str] | None = None) -> str:
        if button != "left" or modifiers:
            raise unsupported("A click with another button or with a key held")
        view = self.view(self.entry())
        self.press(view, self.find(view, target), "locator.click", doubleClick)
        return self.answer(code=[f"await page.getByRef('{target}').{'dblclick' if doubleClick else 'click'}();"])

    def press(self, view: View, one: Element, call: str, twice: bool = False) -> None:
        """A click on ``one``: what the nearest element around it that does something does."""
        for at in one.up():
            if at.tag == "label" and (control := view.page.labelled(at)) and control is not one:
                return None if view.disabled(control) else self.press(view, control, call, twice)
            if view.disabled(at) or at.tag == "option" and view.disabled(at.nearest("select") or at):
                raise refused(call, "element is not enabled")
            if at.tag == "a" and "href" in at.given:
                url = joined(view.page.base, at.given["href"])
                if not re.match("https?:", url, re.IGNORECASE):
                    raise unsupported(f"A link that begins with {url.partition(':')[0]}:")
                return self.open(url, call, at.given.get("target", "").lower() not in HERE)
            if at.tag == "option" and (select := at.nearest("select")):
                return self.use(view, select, [view.options(select).index(at)])
            if at.type in SENDS and (form := view.page.owner(at)):
                return self.submit(view, form, at, call)
            if at.tag == "summary" and at.parent.tag == "details" or at.type in ("checkbox", "radio"):
                state = at.parent if at.tag == "summary" else at
                self.use(view, state, at.type == "radio" or view.on(state) == twice)
            elif at.tag in ("button", "a") or at.type in INPUTS or at.tag not in FIELDS and view.pressed(at):
                raise unsupported("Uploading a file" if at.type == "file" else f"Pressing {shown(view.name(at))}, which is not a link and sends no form,")
            elif at.tag not in FIELDS:
                continue
            self.entry()["focus"] = at.ref
            return None
        self.entry().pop("focus", None)

    def use(self, view: View, one: Element, state: str | bool | list[int]) -> None:
        """Puts the field ``one`` in ``state``, which leaves no other radio button of its name checked."""
        view.used = self.entry().setdefault("fields", {})
        if one.type == "radio" and one.given.get("name"):
            for other in view.page.all:
                if other.type == "radio" and other.given.get("name") == one.given["name"] and view.page.owner(other) is view.page.owner(one) and view.on(other):
                    view.used[other.ref] = False
        view.used[one.ref], self.entry()["focus"] = state, one.ref

    def field(self, view: View, target: str, call: str) -> Element:
        """The field at ``target``, or the one its label is for, ready to be changed."""
        one = self.find(view, target)
        if one.tag not in FIELDS and (label := one.nearest("label")):
            one = view.page.labelled(label) or one
        if view.disabled(one) or "readonly" in one.given and call in ("locator.fill", "locator.pressSequentially"):
            raise refused(call, f"element is not {'enabled' if view.disabled(one) else 'editable'}")
        return one

    def fill(self, view: View, target: str, text: str, call: str = "locator.fill") -> None:
        one = self.field(view, target, call)
        if one.tag not in ("input", "textarea"):
            raise refused(f"{call}: Error: Element is not an <input>, <textarea> or [contenteditable] element")
        text = text.replace("\r\n", "\n") if one.tag == "textarea" else re.sub(r"\r\n|\r|\n", " ", text)
        text = text.strip() if one.type in ("email", "url", "number", *FORMS) else text
        if call != "locator.fill" and one.type in {*TYPED, "textarea"}:
            # The caret is before what the page came with, and after what was typed.
            text = view.value(one) + text if one.ref in view.used else text + view.value(one)
        if wrong := unfit(one, text):
            raise refused(f"{call}: Error: {wrong}")
        self.use(view, one, text)

    def browser_type(self, target: str, text: str, element: str = "", submit: bool = False, slowly: bool = False) -> str:
        view, call = self.view(self.entry()), "pressSequentially" if slowly else "fill"
        self.fill(view, target, text, f"locator.{call}")
        if submit:
            self.enter(view, "locator.press")
        code = [f"await page.getByRef('{target}').{call}({js(text)});"] + [f"await page.getByRef('{target}').press('Enter');"] * submit
        return self.answer(code=code, snapshot=submit or slowly)

    def browser_press_key(self, key: str) -> str:
        if key != "Enter":
            raise unsupported(f"The key {shown(key)}")
        self.enter(self.view(self.entry()), "keyboard.press")
        return self.answer(code=["// Press Enter", "await page.keyboard.press('Enter');"])

    def enter(self, view: View, call: str) -> None:
        """Enter in what has the focus."""
        one = view.page.refs.get(self.entry().get("focus", ""), view.page.body)
        form = view.page.owner(one)
        if one.tag == "textarea" and "readonly" not in one.given and not unfit(one, text := view.value(one) + "\n"):
            self.use(view, one, text)
        elif one.tag in ("button", "summary") or one.type in ("button", "reset", *SENDS):
            self.press(view, one, call)
        elif one.tag == "input" and not form:
            raise unsupported("Enter in a field outside a form, which takes the page's script,")
        elif one.tag == "input":
            button = next((field for field in view.page.fields(form) if field.type in SENDS), None)
            # Without a button, only a form of one text field is sent.
            if not view.disabled(button) if button else sum(field.type in {*TYPED, *FORMS} for field in view.page.fields(form)) < 2:
                self.submit(view, form, button, call)

    def browser_select_option(self, target: str, values: list[str], element: str = "") -> str:
        self.select(self.view(self.entry()), target, values, True)
        return self.answer(code=[f"await page.getByRef('{target}').selectOption({js(*values)});"])

    def select(self, view: View, target: str, values: list[str], by_value: bool) -> None:
        call, one, left, found = "locator.selectOption", self.field(view, target, "locator.selectOption"), list(values), []
        if one.tag != "select":
            raise refused(f"{call}: Error: Element is not a <select> element")
        for at, option in enumerate(view.options(one)):
            label = flat(option.given.get("label", "") or option.text())
            matched = [value for value in left if by_value and value == view.value(option) or flat(value) == label]
            if matched and ("multiple" in one.given or not found):
                if view.disabled(option):
                    raise refused(call, "option being selected is not enabled")
                found.append(at)
                left = [value for value in left if value not in matched]
        if left or not found and "multiple" not in one.given:
            only = "" if "multiple" in one.given else " (this list takes one option)"
            raise refused(call, f"did not find some options: {', '.join(map(shown, left))}{only}")
        self.use(view, one, found)

    def browser_fill_form(self, fields: list[dict]) -> str:
        view, code = self.view(self.entry()), []
        for field in fields:
            target, value, kind = field["target"], field["value"], field["type"]
            if kind in ("textbox", "slider"):
                self.fill(view, target, value)
            elif kind == "combobox":
                self.select(view, target, [value], False)
            else:
                one = self.field(view, target, "locator.setChecked")
                if value not in {"checkbox": ("true", "false"), "radio": ("true",)}.get(one.type, ()):
                    raise refused(f"locator.setChecked: Error: {target} is no checkbox to set to `true` or `false`, and no radio button to set to `true`")
                self.use(view, one, value == "true")
            did = "fill" if kind in ("textbox", "slider") else "selectOption" if kind == "combobox" else "check" if value == "true" else "uncheck"
            code.append(f"await page.getByRef('{target}').{did}({js(value) if kind in ('textbox', 'slider', 'combobox') else ''});")
        return self.answer(code=code, snapshot=not code)

    def submit(self, view: View, form: Element, button: Element | None, call: str) -> None:
        """Sends ``form``, by ``button`` when one was pressed."""
        by = button.given if button else {}
        action, method, target = (by.get(f"form{key}", form.given.get(key, "")).strip() for key in ("action", "method", "target"))
        fields = [one for one in view.page.fields(form) if not view.disabled(one) and (one is button or one.type not in ("button", "reset", *SENDS))]
        for one in fields if "novalidate" not in form.given and "formnovalidate" not in by else []:
            if one is not button and one.type != "hidden" and "readonly" not in one.given and (wrong := flaw(view, one, fields)):
                raise refused(f"{call}: the form was not sent. {view.name(one) or one.given.get('name') or 'A field'} [ref={one.ref}]: {wrong}")
        sent: list[tuple[str, str]] = []
        for one in fields:
            values = [one.given.get("value", "on")] * view.on(one) if one.type in ("checkbox", "radio") else [view.value(one)] * (one.type != "image")
            if one.tag == "select":
                values = [view.value(option) for at, option in enumerate(view.options(one)) if at in view.chosen(one) and not view.disabled(option)]
            sent += [(one.given["name"], value) for value in values if one.given.get("name")]
        here = self.entry()["url"]
        url, aside = joined(view.page.base, action) if action else here.partition("#")[0], target.lower() not in HERE
        written, key = self.reach(url, call)
        if method.lower() != "post":
            query = urlencode([(name, value.replace("\n", "\r\n")) for name, value in sent])
            return self.open(urlsplit(url)._replace(query=query).geturl(), call, aside)
        given = {name: values if len(values := [value for other, value in sent if other == name]) > 1 else values[0] for name, _ in sent}
        if not (opens := self.rule(key, given)):
            raise refused(f"{call}: net::ERR_CONNECTION_TIMED_OUT at {written}\nCall log:\n  - the form was not sent")
        self.state["sent"].append({"url": written, "page": here, "fields": given, "opens": opens})
        self.open(opens, call, aside)

    def browser_bookmarks(self, action: str, url: str = "", title: str = "") -> str:
        saved = self.state["bookmarks"]
        if action != "list":
            written, key = self.reach(self.whole(url) if url.strip() else self.entry()["url"], action)
            found = [page for page in saved if address(page["url"])[1] == key]
            if bool(found) == (action == "add"):
                raise refused(f"{written} is {'already' if found else 'not'} bookmarked")
            saved.remove(found[0]) if found else saved.append({"url": written, "title": flat(title) or flat(self.found(key).get("title", written))})
        return self.answer("\n".join(f"- [{page['title']}]({page['url']})" for page in saved) or "No bookmarks.", snapshot=False)

    def browser_history(self, query: str = "") -> str:
        visits = self.state["visited"][::-1]
        scores = [hits(query, visit["title"], visit["url"]) if query.strip() else 1 for visit in visits]
        found = [f"- {visit['date']} [{visit['title']}]({visit['url']})" for visit, score in zip(visits, scores, strict=True) if score and score == max(scores)]
        return self.answer("\n".join(found) or "No visits found.", snapshot=False)
