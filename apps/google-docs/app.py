"""Google Docs, through Google's own MCP server.

The tools, their schemas and descriptions (connector.json, its tools/list, as anyone may read it) are those of
https://docsmcp.googleapis.com/mcp/v1 on 24 December 2026; Google publishes no source and no licence for them. What they do
follows Google's documentation, under https://developers.google.com/workspace/docs/api/:

  * reference/rest/v1: the requests, the replies and the Document (TYPES holds their fields); requests run in order, and one
    that is not valid undoes them all;
  * concepts/structure: indexes in UTF-16 units, each header, footer and footnote from its own 0; how/tables; how/tabs;
  * how/suggestions: comments, and suggestions that writeMode SUGGEST makes and the three kinds of request that settle them;
  * developers.google.com/workspace/guides/mcp-elicitation: a change to a file others can open needs the person's approval,
    which no agent can ask for here, so it is refused unless the data's ``approved`` names the tool.

It has no dropdowns, no named ranges, and no images, which it would have to fetch, and leaves the look of named styles,
sections, columns and rows as it is: REFUSED. A rich link can only be to a file of Drive, a date only in English, and
SUGGEST takes no kind in NOT_HERE. replaceAllText takes no regular expression.

Undocumented, so no answer should depend on them: read_doc answers the API's Document in its form with tabs, with the
styles set in the document and none of the default ones; how two paragraphs made one look; that a match of
replaceAllText is in one paragraph; the indent deleteParagraphBullets leaves; that merged cells stay in their row,
empty; that a new heading has no headingId; what a commenter may do (comment and suggest); that a targetRevisionId must
be the latest; the plain text Drive exports; that read_doc gives a reader the text of a file whose
copyRequiresWriterPermission is set, which Drive refuses to download; that each request in SUGGEST makes a suggestion of
its own, and that one on a text the person has only suggested applies at once; that a link to a heading or a tab stays
when that goes; that a style is given to a merged cell partly in the range; the ids; the words of the errors.

The data is Drive's, which this app must share: a document is a file there, and its ``content`` a text, one paragraph a
line, or the object {tabs, maybe comments, suggestions, and gone: the tabs {tabId} and headings {id, tabId} links lead
to that are no more}. A tab has its ``id``, ``title`` and ``body``, and maybe headers, footers and footnotes {id: the
same as a body}, lists {id: a bulletPreset}, childTabs, and documentStyle and section in the API's own form. A body is a
list of:

  * a paragraph: its text, or {text, or runs, and maybe style "HEADING_1", bullet 0 to 8 (its level), list (of the tab's
    lists; without it, a list of discs), format, a ParagraphStyle}. A run is a text, or {text, and any of a TextStyle's
    fields, link as its address}, or one of {pageBreak: true}, {footnote: id}, {person}, {richLink}, {date}. A run's
    ``comments`` are the ids of those it is in; ``inserted``, ``deleted`` and ``changes`` {id: {style, fields}} are what
    suggestions do to it. ``end`` says the same of the newline;
  * a table: {table: rows of cells, maybe rowStyles {"0": {...}}}, a cell being a text, a list like a body, or
    {content: either, style, rowSpan, columnSpan};
  * a section break: {section: a SectionStyle}.

A comment is {id, posts [{id, author, text, time, maybe action and assignee}], maybe quote and resolved}, and a suggestion {id,
posts, maybe status}, their authors among the data's people.
"""

import copy
import hashlib
import json
import re
import unicodedata
from collections.abc import Callable, Iterable, Iterator
from datetime import datetime
from typing import NamedTuple
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from apps import THREADS, App, Requests, ToolError, assign, bad, check_threads, difference, field_paths, problem, same, schemas, shown_post, shown_thread

DOC = "application/vnd.google-apps.document"

# The types of the API that the requests and the answers have, then those of the data.
TYPES = """
AcceptSuggestionRequest: suggestionId string
AddCommentReplyRequest: post Post, commentId string, suggestionId string
AddDocumentTabRequest: tabProperties TabProperties
CreateFooterRequest: sectionBreakLocation Location, type HEADER_FOOTER_TYPE_UNSPECIFIED|DEFAULT
CreateFootnoteRequest: location Location, endOfSegmentLocation EndOfSegmentLocation
CreateHeaderRequest: sectionBreakLocation Location, type HEADER_FOOTER_TYPE_UNSPECIFIED|DEFAULT
CreateParagraphBulletsRequest: bulletPreset BULLET_GLYPH_PRESET_UNSPECIFIED|BULLET_DISC_CIRCLE_SQUARE|BULLET_DIAMONDX_ARROW3D_SQUARE|BULLET_CHECKBOX|BULLET_ARROW_DIAMOND_DISC|BULLET_STAR_CIRCLE_SQUARE|BULLET_ARROW3D_CIRCLE_SQUARE|BULLET_LEFTTRIANGLE_DIAMOND_DISC|BULLET_DIAMONDX_HOLLOWDIAMOND_SQUARE|BULLET_DIAMOND_CIRCLE_SQUARE|NUMBERED_DECIMAL_ALPHA_ROMAN|NUMBERED_DECIMAL_ALPHA_ROMAN_PARENS|NUMBERED_DECIMAL_NESTED|NUMBERED_UPPERALPHA_ALPHA_ROMAN|NUMBERED_UPPERROMAN_UPPERALPHA_DECIMAL|NUMBERED_ZERODECIMAL_ALPHA_ROMAN, range Range
DeleteCommentRequest: commentId string
DeleteCommentReplyRequest: postId string, suggestionId string, commentId string
DeleteContentRangeRequest: range Range
DeleteFooterRequest: footerId string, tabId string
DeleteHeaderRequest: headerId string, tabId string
DeleteParagraphBulletsRequest: range Range
DeleteSuggestionRequest: suggestionId string
DeleteTabRequest: tabId string
DeleteTableColumnRequest: tableCellLocation TableCellLocation
DeleteTableRowRequest: tableCellLocation TableCellLocation
InsertCommentRequest: content string, assigneeEmailAddress string, range Range
InsertDateRequest: dateElementProperties DateElementProperties, location Location, endOfSegmentLocation EndOfSegmentLocation
InsertPageBreakRequest: location Location, endOfSegmentLocation EndOfSegmentLocation
InsertPersonRequest: location Location, personProperties PersonProperties, endOfSegmentLocation EndOfSegmentLocation
InsertRichLinkRequest: location Location, endOfSegmentLocation EndOfSegmentLocation, richLinkProperties RichLinkProperties
InsertSectionBreakRequest: location Location, sectionType SECTION_TYPE_UNSPECIFIED|CONTINUOUS|NEXT_PAGE, endOfSegmentLocation EndOfSegmentLocation
InsertTableRequest: rows int32, columns int32, location Location, endOfSegmentLocation EndOfSegmentLocation
InsertTableColumnRequest: tableCellLocation TableCellLocation, insertRight boolean
InsertTableRowRequest: tableCellLocation TableCellLocation, insertBelow boolean
InsertTextRequest: location Location, endOfSegmentLocation EndOfSegmentLocation, text string
MergeTableCellsRequest: tableRange TableRange
PinTableHeaderRowsRequest: pinnedHeaderRowsCount int32, tableStartLocation Location
RejectSuggestionRequest: suggestionId string
ReplaceAllTextRequest: tabsCriteria TabsCriteria, replaceText string, containsText SubstringMatchCriteria
UnmergeTableCellsRequest: tableRange TableRange
UpdateCommentPostRequest: suggestionId string, commentId string, content string, postId string
UpdateDocumentStyleRequest: tabId string, documentStyle DocumentStyle, fields string
UpdateDocumentTabPropertiesRequest: fields string, tabProperties TabProperties
UpdateParagraphStyleRequest: range Range, paragraphStyle ParagraphStyle, fields string
UpdateTableCellStyleRequest: tableStartLocation Location, tableRange TableRange, tableCellStyle TableCellStyle, fields string
UpdateTextStyleRequest: fields string, range Range, textStyle TextStyle
DocumentStyle: evenPageHeaderId string, evenPageFooterId string, pageNumberStart int32, firstPageHeaderId string, marginFooter Dimension, flipPageOrientation boolean, firstPageFooterId string, pageSize Size, marginHeader Dimension, defaultFooterId string, useFirstPageHeaderFooter boolean, useCustomHeaderFooterMargins boolean, background Background, defaultHeaderId string, marginTop Dimension, marginBottom Dimension, useEvenPageHeaderFooter boolean, marginLeft Dimension, documentFormat DocumentFormat, marginRight Dimension
SectionStyle: firstPageHeaderId string, columnProperties [SectionColumnProperties], firstPageFooterId string, pageNumberStart int32, evenPageHeaderId string, evenPageFooterId string, flipPageOrientation boolean, useFirstPageHeaderFooter boolean, marginBottom Dimension, defaultFooterId string, columnSeparatorStyle COLUMN_SEPARATOR_STYLE_UNSPECIFIED|NONE|BETWEEN_EACH_COLUMN, marginLeft Dimension, marginHeader Dimension, marginRight Dimension, marginTop Dimension, contentDirection CONTENT_DIRECTION_UNSPECIFIED|LEFT_TO_RIGHT|RIGHT_TO_LEFT, defaultHeaderId string, marginFooter Dimension, sectionType SECTION_TYPE_UNSPECIFIED|CONTINUOUS|NEXT_PAGE
Post: deleted boolean, contentHtml string, createTime string, postId string, fromDocumentComparison boolean, content string, fromCopiedDocument boolean, fromImportedDocument boolean, assigneeEmail string, commentAction COMMENT_ACTION_TYPE_UNSPECIFIED|NO_COMMENT_ACTION_CHANGE|RESOLVE|REOPEN, updateTime string, author PostAuthor, suggestionAction SUGGESTION_ACTION_TYPE_UNSPECIFIED|NO_SUGGESTION_ACTION_CHANGE|ACCEPT|REJECT
TabProperties: index int32, tabId string, iconEmoji string, parentTabId string, title string, nestingLevel int32
Location: index int32, segmentId string, tabId string
EndOfSegmentLocation: tabId string, segmentId string
Range: tabId string, segmentId string, endIndex int32, startIndex int32
TabsCriteria: tabIds [string]
TableCellLocation: columnIndex int32, tableStartLocation Location, rowIndex int32
DateElementProperties: displayText string, timeZoneId string, timestamp string, locale string, timeFormat TIME_FORMAT_UNSPECIFIED|TIME_FORMAT_DISABLED|TIME_FORMAT_HOUR_MINUTE|TIME_FORMAT_HOUR_MINUTE_TIMEZONE, dateFormat DATE_FORMAT_UNSPECIFIED|DATE_FORMAT_CUSTOM|DATE_FORMAT_MONTH_DAY_ABBREVIATED|DATE_FORMAT_MONTH_DAY_FULL|DATE_FORMAT_MONTH_DAY_YEAR_ABBREVIATED|DATE_FORMAT_ISO8601
PersonProperties: email string, name string
RichLinkProperties: uri string, mimeType string, title string
TableRange: columnSpan int32, tableCellLocation TableCellLocation, rowSpan int32
SubstringMatchCriteria: text string, matchCase boolean, searchByRegex boolean
ParagraphStyle: borderRight ParagraphBorder, pageBreakBefore boolean, indentStart Dimension, tabStops [TabStop], spaceBelow Dimension, avoidWidowAndOrphan boolean, direction CONTENT_DIRECTION_UNSPECIFIED|LEFT_TO_RIGHT|RIGHT_TO_LEFT, keepLinesTogether boolean, borderLeft ParagraphBorder, lineSpacing number, borderTop ParagraphBorder, spaceAbove Dimension, indentEnd Dimension, indentFirstLine Dimension, borderBetween ParagraphBorder, keepWithNext boolean, namedStyleType NAMED_STYLE_TYPE_UNSPECIFIED|NORMAL_TEXT|TITLE|SUBTITLE|HEADING_1|HEADING_2|HEADING_3|HEADING_4|HEADING_5|HEADING_6, shading Shading, alignment ALIGNMENT_UNSPECIFIED|START|CENTER|END|JUSTIFIED, borderBottom ParagraphBorder, headingId string, spacingMode SPACING_MODE_UNSPECIFIED|NEVER_COLLAPSE|COLLAPSE_LISTS
TableCellStyle: borderBottom TableCellBorder, paddingTop Dimension, backgroundColor OptionalColor, paddingBottom Dimension, paddingRight Dimension, borderTop TableCellBorder, contentAlignment CONTENT_ALIGNMENT_UNSPECIFIED|CONTENT_ALIGNMENT_UNSUPPORTED|TOP|MIDDLE|BOTTOM, borderLeft TableCellBorder, borderRight TableCellBorder, paddingLeft Dimension, rowSpan int32, columnSpan int32
TableRowStyle: tableHeader boolean, preventOverflow boolean, minRowHeight Dimension
TextStyle: baselineOffset BASELINE_OFFSET_UNSPECIFIED|NONE|SUPERSCRIPT|SUBSCRIPT, backgroundColor OptionalColor, strikethrough boolean, bold boolean, italic boolean, underline boolean, smallCaps boolean, link Link, weightedFontFamily WeightedFontFamily, fontSize Dimension, foregroundColor OptionalColor
Dimension: unit UNIT_UNSPECIFIED|PT, magnitude number
Size: width Dimension, height Dimension
Background: color OptionalColor
DocumentFormat: documentMode DOCUMENT_MODE_UNSPECIFIED|PAGES|PAGELESS
SectionColumnProperties: paddingEnd Dimension, width Dimension
PostAuthor: displayName string, user string, anonymous boolean, me boolean
ParagraphBorder: dashStyle DASH_STYLE_UNSPECIFIED|SOLID|DOT|DASH, width Dimension, color OptionalColor, padding Dimension
TabStop: alignment TAB_STOP_ALIGNMENT_UNSPECIFIED|START|CENTER|END, offset Dimension
Shading: backgroundColor OptionalColor
TableCellBorder: width Dimension, dashStyle DASH_STYLE_UNSPECIFIED|SOLID|DOT|DASH, color OptionalColor
OptionalColor: color Color
Link: heading HeadingLink, bookmarkId string, bookmark BookmarkLink, url string, headingId string, tabId string
WeightedFontFamily: fontFamily string, weight int32
Color: rgbColor RgbColor
HeadingLink: id string, tabId string
BookmarkLink: id string, tabId string
RgbColor: green number, blue number, red number
Content: tabs [any], comments [Thread], suggestions [Thread], gone [HeadingLink]
Thread: id string, quote string, resolved boolean, status OPEN|ACCEPTED|REJECTED, posts [ThreadPost]
ThreadPost: id string, author string, text string, time string, action RESOLVE|REOPEN|ACCEPT|REJECT, assignee string
TabData: id string, title string, icon string, body [any], section SectionStyle, headers {[any]}, footers {[any]}, footnotes {[any]}, lists {string}, documentStyle DocumentStyle, childTabs [any]
Paragraph: style NORMAL_TEXT|TITLE|SUBTITLE|HEADING_1|HEADING_2|HEADING_3|HEADING_4|HEADING_5|HEADING_6, bullet int32, list string, format ParagraphStyle, text string, runs [any], end Run, changes {ParagraphChange}
ParagraphChange: style ParagraphStyle, fields [string], bullet any, list string
Run: text string, pageBreak boolean, footnote string, person PersonProperties, richLink RichLinkProperties, date DateElementProperties, comments [string], inserted [string], deleted [string], changes {TextChange}, baselineOffset string, backgroundColor OptionalColor, strikethrough boolean, bold boolean, italic boolean, underline boolean, smallCaps boolean, link any, weightedFontFamily WeightedFontFamily, fontSize Dimension, foregroundColor OptionalColor
TextChange: style TextStyle, fields [string]
Part: table [[any]], rowStyles {TableRowStyle}, section SectionStyle, inserted [string], deleted [string]
Cell: content any, style TableCellStyle, rowSpan int32, columnSpan int32, inserted [string], deleted [string]
"""
DEFS = schemas(TYPES)
# What of a cell, a row and a table of the API is not theirs to set.
SPANS = {"rowSpan", "columnSpan"}
HEADERS = {"defaultHeaderId", "defaultFooterId", "firstPageHeaderId", "firstPageFooterId", "evenPageHeaderId", "evenPageFooterId"}
NORMAL = {"bold": False, "italic": False, "underline": False, "strikethrough": False, "smallCaps": False, "baselineOffset": "NONE", "fontSize": {"magnitude": 11, "unit": "PT"}, "weightedFontFamily": {"fontFamily": "Arial", "weight": 400}}
# The text of the other named styles, where it is not the normal text's.
NAMED = {name: {"fontSize": {"magnitude": size, "unit": "PT"}} for name, size in (("TITLE", 26), ("SUBTITLE", 15), ("HEADING_1", 20), ("HEADING_2", 16), ("HEADING_3", 14), ("HEADING_4", 12))} | {"HEADING_6": {"italic": True}}
LINKED = {"underline": True, "foregroundColor": {"color": {"rgbColor": {"red": 0.06666667, "green": 0.33333334, "blue": 0.8}}}}
# The glyphs of the first three levels of a list, which the deeper ones repeat.
GLYPHS = {
    "DISC": "●", "CIRCLE": "○", "SQUARE": "■", "DIAMONDX": "❖", "ARROW3D": "➢", "CHECKBOX": "❏", "ARROW": "➔", "DIAMOND": "◆", "STAR": "★", "LEFTTRIANGLE": "◄", "HOLLOWDIAMOND": "◇",
    "DECIMAL": "DECIMAL", "ALPHA": "ALPHA", "ROMAN": "ROMAN", "UPPERALPHA": "UPPER_ALPHA", "UPPERROMAN": "UPPER_ROMAN", "ZERODECIMAL": "ZERO_DECIMAL",
}
PRESETS = {
    preset: [GLYPHS[name] for name in (words[1:] if words[-1] not in ("PARENS", "NESTED") else words[1:-1])]
    for preset in (
        "BULLET_DISC_CIRCLE_SQUARE", "BULLET_DIAMONDX_ARROW3D_SQUARE", "BULLET_CHECKBOX", "BULLET_ARROW_DIAMOND_DISC", "BULLET_STAR_CIRCLE_SQUARE", "BULLET_ARROW3D_CIRCLE_SQUARE",
        "BULLET_LEFTTRIANGLE_DIAMOND_DISC", "BULLET_DIAMONDX_HOLLOWDIAMOND_SQUARE", "BULLET_DIAMOND_CIRCLE_SQUARE", "NUMBERED_DECIMAL_ALPHA_ROMAN", "NUMBERED_DECIMAL_ALPHA_ROMAN_PARENS",
        "NUMBERED_DECIMAL_NESTED", "NUMBERED_UPPERALPHA_ALPHA_ROMAN", "NUMBERED_UPPERROMAN_UPPERALPHA_DECIMAL", "NUMBERED_ZERODECIMAL_ALPHA_ROMAN",
    )
    for words in [preset.split("_")]
}
# The list of a bulleted paragraph that names none.
BULLETS = "bullets"
# What stands in a paragraph beside text, by its name in the data, and in the API.
OBJECTS = {"pageBreak": "pageBreak", "footnote": "footnoteReference", "person": "person", "richLink": "richLink", "date": "dateElement"}
INLINE = {"text", "line", *OBJECTS}
MOST = 1_020_000
DEEPEST = 20


class Unit(NamedTuple):
    """One place of a segment, so that its index in the segment's list is the API's index: a UTF-16 unit of text (the
    second of a pair is an empty text), a paragraph's end ("line"), an object in a paragraph, a section break, or the start
    of a table, a row or a cell, or the end of a table. ``value``: the character; a line's paragraph, {style, bullet, list,
    changes}; a cell's {style, column, rowSpan, columnSpan}; a row's style; a section's; an object's properties."""

    kind: str
    value: object
    style: dict = {}
    # The ids of the comments it is in.
    marks: frozenset = frozenset()
    # The suggestions that put it in, that take it out, and {id: {style, fields}} that restyle it.
    added: tuple = ()
    cut: tuple = ()
    changes: dict = {}


class Block(NamedTuple):
    """A paragraph, a section break or a table, from ``start`` to ``end`` of its segment. ``rows`` are a table's, each
    (start, end, its cells), a cell (start, end, its blocks)."""

    kind: str
    start: int
    end: int
    rows: tuple = ()


def valid(name: str, value, where: str) -> None:
    if found := problem({"$ref": f"#/$defs/{name}"}, value, where, DEFS):
        raise bad(found)
    sound({"$ref": f"#/$defs/{name}"}, value, where)


def sound(schema: dict, value, where: str) -> None:
    """What the types do not say of a style's values, but the reference does."""
    name = schema.get("$ref", "").removeprefix("#/$defs/")
    schema = DEFS.get(name, schema)
    if isinstance(value, str) and value.endswith(("_UNSPECIFIED", "_UNSUPPORTED")) and value in schema.get("enum", []):
        raise bad(f"{where}: {value} is not a value to set")
    if name == "Dimension" and (value.get("unit") != "PT" or value.get("magnitude", 0) < 0):
        raise bad(f"{where}: a dimension must have the unit PT and a magnitude that is not negative")
    if name == "RgbColor" and not all(0 <= part <= 1 for part in value.values()):
        raise bad(f"{where}: a color's parts must be from 0 to 1")
    if name == "WeightedFontFamily" and (not value.get("fontFamily") or value.get("weight", 400) not in range(100, 901, 100)):
        raise bad(f"{where}: it must have a fontFamily, and a weight that is a multiple of 100 from 100 to 900")
    if name in ("ParagraphBorder", "TableCellBorder") and set(value) != set(schema["properties"]):
        raise bad(f"{where}: a border must be given whole: {', '.join(schema['properties'])}")
    if name == "Link" and (len(value) != 1 or not all(value.values())):
        raise bad(f"{where}: a link must have exactly one destination")
    if isinstance(value, dict):
        for key, item in value.items():
            sound(schema.get("properties", {}).get(key) or schema.get("additionalProperties") or {}, item, key)
    if isinstance(value, list):
        for item in value:
            sound(schema.get("items", {}), item, where)


def plain(text: str) -> str:
    """A text without what insertText strips from it."""
    return re.sub(r"[\x00-\x08\x0c-\x1f\ue000-\uf8ff]", "", text.replace("\r\n", "\n").replace("\r", "\n"))


def letters(text: str, style: dict, line: dict | None = None, **more) -> list[Unit]:
    """The units of a text; each newline ends a paragraph like ``line``."""
    units = []
    for letter in text:
        units.append(Unit("line", line, style, **more) if letter == "\n" else Unit("text", letter, style, **more))
        if letter > "\uffff":
            units.append(Unit("text", "", style, **more))
    return units


def line(units: list[Unit], at: int) -> int:
    """The end of the paragraph that ``at`` is in: where its newline is."""
    return next(place for place in range(at, len(units)) if units[place].kind == "line")


def blocks(units: list[Unit], at: int = 0, depth: int = 0) -> list[Block]:
    """The blocks from ``at`` to the end of the segment, or of the cell. A ToolError when they are not whole."""
    if depth > DEEPEST:
        raise bad(f"tables nested more than {DEEPEST} deep are not supported by this connector")
    found = []
    while at < len(units) and units[at].kind not in ("row", "cell", "end"):
        start, kind = at, units[at].kind
        if kind == "section":
            at += 1
            found.append(Block("section", start, at))
        elif kind == "table":
            rows, at = [], at + 1
            while units[at].kind == "row":
                row, cells, at = at, [], at + 1
                while units[at].kind == "cell":
                    inside = blocks(units, at + 1, depth + 1)
                    cells.append((at, inside[-1].end, inside))
                    at = inside[-1].end
                rows.append((row, at, cells))
            if units[at].kind != "end" or not rows or not rows[0][2] or len({len(row[2]) for row in rows}) != 1:
                raise bad("it would leave a table that is not whole")
            at += 1
            found.append(Block("table", start, at, tuple(rows)))
        else:
            while at < len(units) and units[at].kind in INLINE - {"line"}:
                at += 1
            if at == len(units) or units[at].kind != "line":
                raise bad("it would leave a text without the newline that ends its paragraph")
            at += 1
            found.append(Block("paragraph", start, at))
    if not found or found[-1].kind != "paragraph":
        raise bad("it would leave a segment or a cell without a paragraph at its end")
    return found


def every(found: list[Block]) -> Iterator[Block]:
    """The blocks, and those in their cells."""
    for block in found:
        yield block
        for _, _, cells in block.rows:
            for _, _, inside in cells:
                yield from every(inside)


def without(units: list[Unit], gone: Callable[[int, Unit], bool]) -> list[Unit]:
    """The units but those ``gone``. Undocumented: two paragraphs made one are like the first, unless nothing is left of it,
    or a suggestion put in the newline that goes: then the paragraph is what it was before."""
    kept, first, some = [], None, False
    for at, unit in enumerate(units):
        if gone(at, unit):
            if unit.kind == "line" and some and first is None and not unit.added:
                first = unit.value
        elif unit.kind == "line":
            kept.append(unit if first is None else unit._replace(value=first))
            first, some = None, False
        else:
            kept.append(unit)
            some = unit.kind in INLINE
            first = first if some else None
    return kept


def settled(units: list[Unit], accept: bool, ids: set[str] | None = None) -> list[Unit]:
    """The units once these suggestions, or all, are accepted or rejected. A style they give that a text has from its
    paragraph's named style is not its own."""

    def named(held: Iterable[str]) -> bool:
        return any(ids is None or id in ids for id in held)

    out, restyled_at = [], set()
    for unit in without(units, lambda _, unit: named(unit.cut if accept else unit.added)):
        changes = unit.value.get("changes", {}) if unit.kind == "line" else {}
        if unit.added or unit.cut or unit.changes or changes:
            style = unit.style
            value = {key: item for key, item in unit.value.items() if key != "changes"} if changes else unit.value
            for id in filter(lambda id: accept and named([id]), changes):
                value = paragraph_changed(value, changes[id])
            for id in filter(lambda id: accept and named([id]), unit.changes):
                restyled_at.add(len(out))
                style = restyled(style, unit.changes[id]["style"], [(field,) for field in unit.changes[id]["fields"]])
            left = {id: change for id, change in changes.items() if not named([id])}
            unit = unit._replace(
                value=value | ({"changes": left} if left else {}) if changes else value, style=style, added=tuple(id for id in unit.added if not named([id])),
                cut=tuple(id for id in unit.cut if not named([id])), changes={id: change for id, change in unit.changes.items() if not named([id])},
            )
        out.append(unit)
    parent = {}
    for at in range(len(out) - 1, -1, -1):
        if out[at].kind == "line":
            parent = parent_style(out[at].value)
        if at in restyled_at:
            out[at] = out[at]._replace(style=own_style(out[at].style, parent))
    return out


def parent_style(paragraph: dict) -> dict:
    """What a text without a style of its own is like in a paragraph."""
    return NORMAL | NAMED.get(paragraph["style"].get("namedStyleType"), {})


def own_style(style: dict, parent: dict) -> dict:
    return {key: value for key, value in style.items() if parent.get(key) != value}


def restyled(style: dict, given: dict, paths: list[tuple[str, ...]]) -> dict:
    out = copy.deepcopy(style)
    try:
        assign(out, given, paths)
    except ValueError as error:
        raise bad(str(error)) from None
    return out


def paragraph_changed(value: dict, change: dict) -> dict:
    """A paragraph once a ``change`` is made: of its style, or of its bullet, which null takes away, or of both."""
    if "bullet" in change:
        value = {key: item for key, item in value.items() if key not in ("bullet", "list")} | ({"bullet": change["bullet"], "list": change["list"]} if change["bullet"] is not None else {})
    return value | {"style": restyled(value["style"], change["style"], [(field,) for field in change["fields"]])} if "fields" in change else value


# The data's form of a document, and back.


def paragraph_units(item) -> list[Unit]:
    if isinstance(item, str):
        item = {"text": item}
    valid("Paragraph", item, "a paragraph")
    if ("text" in item) == ("runs" in item) or "list" in item and "bullet" not in item or item.get("bullet", 0) not in range(9) or "namedStyleType" in item.get("format", {}):
        raise bad(f"{json.dumps(item)[:200]}: a paragraph must have a text or runs, a list only with a bullet, a bullet from 0 to 8, and its named style in style")
    units = []
    for run in item["runs"] if "runs" in item else [item["text"]]:
        run = {"text": run} if isinstance(run, str) else run
        valid("Run", run, "a run")
        if len(kinds := [key for key in ("text", *OBJECTS) if key in run]) != 1:
            raise bad(f"{json.dumps(run)[:200]}: a run must have exactly one of text, {', '.join(OBJECTS)}")
        more = run_marks(run)
        text = run.get("text", "")
        if "\n" in text or plain(text) != text:
            raise bad(f"{json.dumps(text)[:200]}: a paragraph's text can hold no newline and no control character")
        units += letters(text, **more) if kinds == ["text"] else [Unit(kinds[0], run[kinds[0]], **more)]
    value = {"style": item.get("format", {}) | ({"namedStyleType": item["style"]} if "style" in item else {})}
    value |= {"bullet": item["bullet"], "list": item.get("list", BULLETS)} if "bullet" in item else {}
    return [*units, Unit("line", value | ({"changes": item["changes"]} if "changes" in item else {}), **run_marks(item.get("end", {})))]


def run_marks(run: dict) -> dict:
    """What a run, or a paragraph's ``end``, says of its units beside what they are."""
    style = {key: item for key, item in run.items() if key in DEFS["TextStyle"]["properties"]}
    if isinstance(style.get("link"), str):
        style["link"] = {"url": style["link"]}
    valid("TextStyle", style, "a run")
    return {"style": style, "marks": frozenset(run.get("comments", [])), "added": tuple(run.get("inserted", [])), "cut": tuple(run.get("deleted", [])), "changes": run.get("changes", {})}


def run_item(unit: Unit) -> dict:
    link = unit.style.get("link", {})
    out = unit.style | ({"link": link["url"]} if "url" in link else {})
    out |= {"comments": sorted(unit.marks)} if unit.marks else {}
    return out | {key: value for key, value in (("inserted", list(unit.added)), ("deleted", list(unit.cut)), ("changes", unit.changes)) if value}


def runs(units: list[Unit], marks: bool = True) -> Iterator[list[Unit]]:
    """The units of a paragraph in groups that are all text with one style, and each object alone."""
    group: list[Unit] = []
    for unit in units:
        if group and (unit.kind in OBJECTS or group[0].kind in OBJECTS or unit[2 if marks else 4:] != group[0][2 if marks else 4:] or unit.style != group[0].style):
            yield group
            group = []
        group.append(unit)
    if group:
        yield group


def paragraph_item(units: list[Unit]):
    *held, end = units
    value, style = end.value, {key: item for key, item in end.value["style"].items() if key != "namedStyleType"}
    named = value["style"].get("namedStyleType", "NORMAL_TEXT")
    out = {"style": named} if named != "NORMAL_TEXT" else {}
    out |= {"bullet": value["bullet"]} | ({"list": value["list"]} if value["list"] != BULLETS else {}) if "bullet" in value else {}
    out |= {"format": style} if style else {}
    made = [({"text": "".join(unit.value for unit in group)} if group[0].kind == "text" else {group[0].kind: group[0].value}) | run_item(group[0]) for group in runs(held)]
    if all(set(run) == {"text"} for run in made):
        out["text"] = "".join(run["text"] for run in made)
    else:
        out["runs"] = [run["text"] if set(run) == {"text"} else run for run in made]
    out |= {"end": last} if (last := run_item(end)) else {}
    out |= {"changes": value["changes"]} if value.get("changes") else {}
    return out["text"] if set(out) == {"text"} else out


def body_units(items: list, depth: int = 0) -> list[Unit]:
    units = []
    if depth > DEEPEST:
        raise bad(f"tables nested more than {DEEPEST} deep are not supported by this connector")
    for item in items:
        if not isinstance(item, dict) or not item.keys() & {"table", "section"}:
            units += paragraph_units(item)
            continue
        valid("Part", item, "a table or a section")
        if "section" in item:
            units.append(Unit("section", item["section"], added=tuple(item.get("inserted", [])), cut=tuple(item.get("deleted", []))))
            continue
        width = {len(row) for row in item["table"]}
        if len(width) != 1 or width == {0} or set(item) - {"table", "rowStyles"} or not set(item.get("rowStyles", {})) <= {str(at) for at in range(len(item["table"]))}:
            raise bad("a table must have rows of one length, and the rowStyles only of its rows")
        units.append(Unit("table", None))
        for at, row in enumerate(item["table"]):
            cells = []
            for cell in row:
                whole = cell if isinstance(cell, dict) and "content" in cell else {"content": cell}
                valid("Cell", whole, "a cell")
                inside = whole["content"] if isinstance(whole["content"], list) else [whole["content"]]
                value = {key: whole[key] for key in ("style", "rowSpan", "columnSpan") if key in whole}
                cells += [Unit("cell", value, added=tuple(whole.get("inserted", [])), cut=tuple(whole.get("deleted", []))), *body_units(inside, depth + 1)]
            units += [Unit("row", item.get("rowStyles", {}).get(str(at), {})), *cells]
        units.append(Unit("end", None))
    return units


def body_items(units: list[Unit], found: list[Block]) -> list:
    items = []
    for block in found:
        first = units[block.start]
        if block.kind == "paragraph":
            items.append(paragraph_item(units[block.start:block.end]))
        elif block.kind == "section":
            items.append({"section": first.value} | ({"inserted": list(first.added)} if first.added else {}) | ({"deleted": list(first.cut)} if first.cut else {}))
        else:
            table, styles = [], {}
            for at, (row, _, cells) in enumerate(block.rows):
                table.append([cell_item(units[cell], body_items(units, inside)) for cell, _, inside in cells])
                if units[row].value:
                    styles[str(at)] = units[row].value
            items.append({"table": table} | ({"rowStyles": styles} if styles else {}))
    return items


def cell_item(unit: Unit, content: list):
    held = content[0] if len(content) == 1 and isinstance(content[0], str) else content
    more = {key: value for key, value in unit.value.items() if value} | ({"inserted": list(unit.added)} if unit.added else {}) | ({"deleted": list(unit.cut)} if unit.cut else {})
    return {"content": held} | more if more else held


def common(units: list[Unit]) -> dict[str, tuple]:
    """The suggestions that put in, and that take out, every one of the units."""
    return {key: tuple(id for id in getattr(units[0], key) if all(id in getattr(unit, key) for unit in units)) for key in ("added", "cut")}


def marked(units: list[Unit], found: list[Block]) -> list[Unit]:
    """The units, each table and row put in, or taken out, by the suggestions that every cell of it is."""
    units = list(units)

    def mark(place: int, held: list[Unit]) -> Unit:
        units[place] = units[place]._replace(**common(held))
        return units[place]

    for block in every(found):
        if block.kind == "table":
            rows = [mark(row, [units[cell] for cell, _, _ in cells]) for row, _, cells in block.rows]
            mark(block.start, rows)
            mark(block.end - 1, rows)
    return units


class Tab:
    """A tab. ``segments`` {id: units}: "" the body, and its headers, footers and footnotes, whose kinds are in ``kinds``."""

    def __init__(self, data: dict, parent: "Tab | None" = None) -> None:
        self.id, self.title, self.icon, self.parent = data["id"], data["title"], data.get("icon"), parent
        self.segments, self.kinds = {"": [Unit("section", data.get("section", {})), *body_units(data["body"])]}, {}
        for kind in PARTS:
            for id, items in data.get(kind, {}).items():
                if id in self.segments or not id:
                    raise bad(f"two parts of the tab {self.id} have the id {id!r}, or none")
                self.segments[id], self.kinds[id] = body_units(items), kind
        self.lists, self.style = dict(data.get("lists", {})), data.get("documentStyle", {})

    def settle(self) -> None:
        """After a change: what no unit has any more goes, and every segment is whole, with its suggestions and with all
        of them accepted or rejected."""
        self.blocks = {}
        for id, units in self.segments.items():
            found = blocks(units)
            if id and any(block.kind == "section" for block in found) or any(block.kind == "section" for table in found for _, _, cells in table.rows for _, _, inside in cells for block in inside):
                raise bad("a section break can only be in the body, and not in a table")
            if not id and (units[0].kind != "section" or units[0].added or units[0].cut):
                raise bad("the body must start with its section break")
            self.segments[id], self.blocks[id] = marked(units, found), found
            views = [settled(self.segments[id], accept) for accept in (True, False)] if any(unit.added or unit.cut for unit in units) else []
            for view in (units, *views):
                for block in every(blocks(view)):
                    if block.kind == "table":
                        merged_cells(view, block)
        notes = self.notes()
        self.segments = {id: units for id, units in self.segments.items() if self.kinds.get(id) != "footnotes" or id in notes}
        self.kinds = {id: kind for id, kind in self.kinds.items() if id in self.segments}
        lists = self.used("list")
        self.lists = {id: preset for id, preset in self.lists.items() if id in lists}

    def notes(self) -> list[str]:
        """The footnotes, in the order the body has them."""
        return [unit.value for unit in self.segments[""] if unit.kind == "footnote"]

    def used(self, what: str) -> set[str]:
        """The lists, comments or suggestions its units name."""
        found = set()
        for units in self.segments.values():
            for unit in units:
                changes = unit.value.get("changes", {}) if unit.kind == "line" else {}
                if what == "list":
                    found |= {held["list"] for held in (unit.value, *changes.values()) if "list" in held} if unit.kind == "line" else set()
                elif what == "suggestions":
                    found |= {*unit.added, *unit.cut, *unit.changes, *changes}
                else:
                    found |= unit.marks
        return found

    def ranges(self, comment: str) -> list[dict]:
        """Where the units a comment is on are, together where only the starts and ends of cells are between them."""
        found = []
        for id, units in self.segments.items():
            start = end = None
            for at, unit in enumerate(units):
                if comment in unit.marks:
                    start, end = at if start is None else start, at + 1
                elif start is not None and unit.kind in INLINE:
                    found.append((id, start, end))
                    start = None
            if start is not None:
                found.append((id, start, end))
        return [{"tabId": self.id} | ({"segmentId": id} if id else {}) | ({"startIndex": start} if start else {}) | {"endIndex": end} for id, start, end in found]

    def written(self, tabs: list["Tab"]) -> dict:
        out = {"id": self.id, "title": self.title} | ({"icon": self.icon} if self.icon else {})
        out |= {"section": first} if (first := self.segments[""][0].value) else {}
        out["body"] = body_items(self.segments[""], self.blocks[""][1:])
        for kind in PARTS:
            out |= {kind: held} if (held := {id: body_items(self.segments[id], self.blocks[id]) for id in self.segments if self.kinds.get(id) == kind}) else {}
        out |= {key: value for key, value in (("lists", {id: preset for id, preset in self.lists.items() if (id, preset) != (BULLETS, "BULLET_DISC_CIRCLE_SQUARE")}), ("documentStyle", self.style)) if value}
        return out | ({"childTabs": held} if (held := [tab.written(tabs) for tab in tabs if tab.parent is self]) else {})


PARTS = ("headers", "footers", "footnotes")


class Doc:
    """A document: its tabs, a child after its parent, its comments and its suggestions."""

    def __init__(self, content: str | dict) -> None:
        if isinstance(content, str):
            content = {"tabs": [{"id": "t.0", "title": "Tab 1", "body": plain(content).split("\n")}]}
        valid("Content", content, "content")
        self.comments, self.suggestions, self.gone, self.tabs = content.get("comments", []), content.get("suggestions", []), content.get("gone", []), []

        def read(held: list[dict], parent: Tab | None, depth: int) -> None:
            for data in held:
                if depth > 2:
                    raise bad("tabs are nested at most 3 deep")
                valid("TabData", data, "a tab")
                self.tabs.append(tab := Tab(data, parent))
                read(data.get("childTabs", []), tab, depth + 1)

        read(content["tabs"], None, 0)

    def settle(self) -> None:
        if not self.tabs:
            raise bad("a document must have a tab")
        for tab in self.tabs:
            tab.settle()
        if sum(len(units) for tab in self.tabs for units in tab.segments.values()) > MOST:
            raise bad(f"a document can have at most {MOST:,} characters")

    def check(self, people: dict[str, str]) -> None:
        """A ToolError when the document names what it does not have."""
        for kind, threads in (("comments", self.comments), ("suggestions", self.suggestions)):
            check_threads(threads, people)
            known, used = {thread["id"] for thread in threads if thread.get("status", "OPEN") == "OPEN"}, set().union(*(tab.used(kind) for tab in self.tabs))
            if used - known or kind == "suggestions" and known - used:
                raise bad(f"the {kind} {sorted(used ^ known)} are not both in the text and in the list of {kind}")
        if len({tab.id for tab in self.tabs}) < len(self.tabs) or not all(tab.id for tab in self.tabs):
            raise bad("two tabs have the same id, or one has none")
        for tab in self.tabs:
            for what, used, known in (
                ("lists", tab.used("list"), {*tab.lists, BULLETS}), ("footnotes", set(tab.notes()), {id for id, kind in tab.kinds.items() if kind == "footnotes"}),
            ):
                if used - known:
                    raise bad(f"the tab {tab.id} has no {sorted(used - known)} in its {what}")
            if len(tab.notes()) > len(set(tab.notes())):
                raise bad(f"two places of the tab {tab.id} have the same footnote")
            for preset in tab.lists.values():
                if preset not in PRESETS:
                    raise bad(f"there is no bulletPreset {preset}")
            for held in (tab.style, *(unit.value for unit in tab.segments[""] if unit.kind == "section")):
                for key in held.keys() & HEADERS:
                    if tab.kinds.get(held[key]) != ("headers" if "Header" in key else "footers"):
                        raise bad(f"the tab {tab.id} has no {key} {held[key]}")
            for id, units in tab.segments.items():
                for unit in units:
                    self.check_unit(tab, id, unit)

    def check_unit(self, tab: Tab, segment: str, unit: Unit) -> None:
        if segment and unit.kind in ("footnote", "pageBreak"):
            raise bad(f"a {unit.kind} can only be in the body")
        if unit.kind == "date":
            shown_date(unit.value)
        if unit.kind == "person" and "@" not in unit.value.get("email", "") or unit.kind == "richLink" and not {"uri", "title"} <= set(unit.value):
            raise bad(f"{json.dumps(unit.value)}: a person must have an email, and a richLink a uri and a title")
        for link in links(unit):
            if "bookmark" in link or "bookmarkId" in link:
                raise bad("a link to a bookmark is not supported by this connector: link to a tab, or to a heading that has a headingId")

    def nowhere(self) -> list[dict]:
        """The tabs, {tabId}, and the headings, {id, tabId}, that links lead to and the document no longer has."""
        found = []
        for tab in self.tabs:
            for unit in (unit for units in tab.segments.values() for unit in units):
                found += [place for link in links(unit) if (place := self.missing(tab, link)) and place not in found]
        return sorted(found, key=lambda place: (place["tabId"], place.get("id", "")))

    def missing(self, tab: Tab, link: dict) -> dict | None:
        """The place in the document a link of a tab leads to, when it has none such."""
        place = {"id": link["headingId"]} if "headingId" in link else link.get("heading", {key: link[key] for key in ("tabId",) if key in link})
        if not place:
            return None
        place = {"tabId": tab.id} | place
        found = next((other for other in self.tabs if other.id == place["tabId"]), None)
        return place if found is None or "id" in place and not any(unit.kind == "line" and unit.value["style"].get("headingId") == place["id"] for unit in found.segments[""]) else None

    def written(self) -> dict:
        out = {"tabs": [tab.written(self.tabs) for tab in self.tabs if tab.parent is None]}
        out |= {"gone": gone} if (gone := self.nowhere()) else {}
        return out | ({"comments": self.comments} if self.comments else {}) | ({"suggestions": self.suggestions} if self.suggestions else {})


def links(unit: Unit) -> list[dict]:
    return [style["link"] for style in (unit.style, *(change["style"] for change in unit.changes.values())) if "link" in style]


def merged_cells(units: list[Unit], table: Block) -> list[tuple[int, int, int, int]]:
    """The merged cells of a table: (top, left, bottom, right). A ToolError when they are not in it, or on one another."""
    found, taken = [], set()
    for row, (_, _, cells) in enumerate(table.rows):
        for column, (cell, _, _) in enumerate(cells):
            down, right = units[cell].value.get("rowSpan", 1), units[cell].value.get("columnSpan", 1)
            if (down, right) == (1, 1):
                continue
            box = {(row + one, column + other) for one in range(down) for other in range(right)}
            if min(down, right) < 1 or row + down > len(table.rows) or column + right > len(cells) or box & taken:
                raise bad("the merged cells of a table must be in it, and not on one another")
            taken |= box
            found.append((row, column, row + down, column + right))
    return found


def shown_date(given: dict) -> str:
    """What a date shows."""
    if given.get("locale", "en") != "en":
        raise bad("a date in another locale than en is not supported by this connector")
    try:
        at = datetime.fromisoformat(given["timestamp"])
        if at.tzinfo is None:
            raise ValueError
        at = at.astimezone(ZoneInfo("Etc/UTC" if given.get("timeZoneId", "").lower() in ("", "etc/utc") else given["timeZoneId"]))
    except (KeyError, ValueError, OverflowError, ZoneInfoNotFoundError, OSError):
        raise bad("a date must have a timestamp, such as 2026-10-05T00:00:00Z, and a timeZoneId, if any, of the CLDR") from None
    shown = {
        "DATE_FORMAT_MONTH_DAY_ABBREVIATED": f"{at:%b} {at.day}", "DATE_FORMAT_MONTH_DAY_FULL": f"{at:%B %d}", "DATE_FORMAT_ISO8601": f"{at.date()}",
        "DATE_FORMAT_MONTH_DAY_YEAR_ABBREVIATED": f"{at:%b} {at.day}, {at.year}",
    }
    form = given.get("dateFormat", "DATE_FORMAT_MONTH_DAY_YEAR_ABBREVIATED")
    if form not in shown:
        raise bad(f"dateFormat cannot be set to {form}")
    clock = f" {at.hour % 12 or 12}:{at:%M %p}" if given.get("timeFormat", "TIME_FORMAT_DISABLED") != "TIME_FORMAT_DISABLED" else ""
    return shown[form] + clock + (f" {at.tzname()}" if given.get("timeFormat", "").endswith("TIMEZONE") else "")


REFUSED = {
    **dict.fromkeys(("createDropdownDefinition", "deleteDropdownDefinition", "insertDropdown", "updateDropdownDefinitionProperties", "updateDropdownProperties"), "write the choice as text"),
    **dict.fromkeys(("createNamedRange", "deleteNamedRange", "replaceNamedRangeContent"), "name a place by its index, or find it by its text with replaceAllText"),
    "updateNamedStyle": "use updateParagraphStyle and updateTextStyle on the text itself", "updateSectionStyle": "use updateDocumentStyle for the whole document",
    **dict.fromkeys(("updateTableColumnProperties", "updateTableRowStyle"), "use updateTableCellStyle"),
    "deletePositionedObject": "drawings and images stay as they are",
    **dict.fromkeys(("insertInlineImage", "replaceImage"), "insert a text with a link to the image"),
}
# What cannot be suggested, as the guide on suggestions says, and what the simulation does not suggest.
NEVER = {"addDocumentTab", "deleteFooter", "deleteHeader", "deleteTab", "updateDocumentTabProperties"}
NOT_HERE = {"createFooter", "createHeader", "mergeTableCells", "pinTableHeaderRows", "unmergeTableCells", "updateDocumentStyle", "updateTableCellStyle"}
# What someone who may only comment can do.
COMMENTING = THREADS | {"deleteSuggestion", "rejectSuggestion"}
SIDES = (("borderRight", "borderLeft", 0, 1), ("borderLeft", "borderRight", 0, -1), ("borderBottom", "borderTop", 1, 0), ("borderTop", "borderBottom", -1, 0))


class Edits(Requests):
    """Makes the requests on a document. ``suggesting``: the writeMode is SUGGEST."""

    def __init__(self, app: "GoogleDocs", doc: Doc, editor: bool, suggesting: bool) -> None:
        super().__init__(app, DEFS, REFUSED, doc.comments, doc.suggestions)
        self.doc, self.editor, self.suggesting = doc, editor, suggesting
        # The suggestion the request at hand makes, and those of the person's that are open.
        self.id: str | None = None
        self.mine: set[str] = set()

    def act(self, kind: str, given: dict) -> dict | None:
        sound({"$ref": f"#/$defs/{kind[0].upper()}{kind[1:]}Request"}, given, kind)
        self.id = None
        if self.suggesting and kind in NEVER | NOT_HERE:
            raise bad("it is not supported in the write mode SUGGEST" if kind in NEVER else "suggesting it is not supported by this connector: describe the change with insertComment")
        if self.suggesting and kind not in COMMENTING | {"acceptSuggestion"}:
            self.id = f"suggest.{self.thread_id()}"
            self.mine = {thread["id"] for thread in self.doc.suggestions if thread["posts"][0]["author"] == self.me and thread.get("status", "OPEN") == "OPEN"}
        reply = super().act(kind, given)
        self.doc.settle()
        used = set().union(*(tab.used("suggestions") for tab in self.doc.tabs))
        if self.id in used:
            self.doc.suggestions.append({"id": self.id, "posts": [self.post("")]})
        # A suggestion that nothing in the text is any more is gone.
        self.doc.suggestions[:] = [thread for thread in self.doc.suggestions if thread["id"] in used or thread.get("status", "OPEN") != "OPEN"]
        return reply

    # What requests share.

    def tab(self, id: str | None) -> Tab:
        if id in (None, ""):
            return self.doc.tabs[0]
        found = next((tab for tab in self.doc.tabs if tab.id == id), None)
        if found is None:
            raise bad(f"No tab with id: {id}")
        return found

    def tabs(self, given: dict) -> list[Tab]:
        """Those of a request's tabsCriteria, or all."""
        return [self.tab(id) for id in given["tabsCriteria"].get("tabIds", [])] if "tabsCriteria" in given else self.doc.tabs

    def segment(self, given: dict) -> tuple[Tab, str]:
        tab, id = self.tab(given.get("tabId")), given.get("segmentId", "")
        if id not in tab.segments:
            raise bad(f"Segment with ID {id} was not found.")
        return tab, id

    def range(self, given: dict) -> tuple[Tab, str, int, int]:
        self.need(given, "range")
        tab, id = self.segment(given["range"])
        self.need(given["range"], "startIndex", "endIndex")
        start, end, units = given["range"]["startIndex"], given["range"]["endIndex"], tab.segments[id]
        if start < (0 if id else 1):
            raise bad(f"Index {start} is not valid: the first index is {0 if id else 1}.")
        if start >= end:
            raise bad("The range should not be empty.")
        if end > len(units):
            raise bad(f"Index {end - 1} must be less than the end index of the referenced segment, {len(units)}.")
        for at in (start, end):
            self.whole(units, at)
        return tab, id, start, end

    def whole(self, units: list[Unit], at: int) -> None:
        if at < len(units) and units[at][:2] == ("text", ""):
            raise bad(f"Index {at} is inside a surrogate pair.")

    def place(self, given: dict, body: str = "") -> tuple[Tab, str, int]:
        """Where a request inserts. ``body`` names what can only be in the body, and not in a table."""
        if ("location" in given) == ("endOfSegmentLocation" in given):
            raise bad("it must have exactly one of location and endOfSegmentLocation")
        place = given.get("location", given.get("endOfSegmentLocation"))
        tab, id = self.segment(place)
        units = tab.segments[id]
        at = place.get("index", 0) if "location" in given else len(units) - 1
        if at >= len(units) or at < 0:
            raise bad(f"Index {at} must be less than the end index of the referenced segment, {len(units)}.")
        if units[at].kind not in INLINE:
            raise bad("The insertion index must be inside the bounds of an existing paragraph. You can still create new paragraphs by inserting newlines.")
        self.whole(units, at)
        if body and (id or sum((unit.kind == "table") - (unit.kind == "end") for unit in units[:at])):
            raise bad(f"{body} can only be inserted in the body, and not in a table")
        return tab, id, at

    def insert(self, tab: Tab, id: str, at: int, make: Callable[[dict, dict], list[Unit]]) -> None:
        """Puts in the units that ``make`` gives for the style and the paragraph of the place."""
        units = tab.segments[id]
        after, before = units[at], units[at - 1] if at and units[at - 1].kind in INLINE - {"line"} else None
        style = (before or after).style
        if "link" in style and (before is None or after.style.get("link") != style["link"]):
            style = {key: value for key, value in style.items() if key != "link" and (key not in LINKED or value != LINKED[key])}
        paragraph = {key: value for key, value in units[line(units, at)].value.items() if key != "changes"}
        paragraph["style"] = {key: value for key, value in paragraph["style"].items() if key != "headingId"}
        marks = units[at - 1].marks & after.marks if at else frozenset()
        added = (self.id,) if self.id else ()
        units[at:at] = [unit._replace(added=added, marks=marks if unit.kind in INLINE else unit.marks) for unit in make(style, paragraph)]

    def remove(self, tab: Tab, id: str, start: int, end: int) -> None:
        """Takes out what is there, or suggests to."""
        units = tab.segments[id]
        at = start
        while at < end:
            kind = units[at].kind
            if kind == "table":
                at = next(block.end for block in every(blocks(units)) if block.start == at)
                if at > end:
                    raise bad("Invalid deletion range. Cannot delete the requested range: a table must be deleted whole")
                continue
            if kind in ("row", "cell", "end"):
                raise bad("Invalid deletion range. Cannot delete the requested range: a table must be deleted whole")
            if kind == "line" and at + 1 == len(units) or kind == "line" and units[at + 1].kind in ("row", "cell", "end"):
                raise bad("Invalid deletion range. Cannot delete the requested range: The range cannot include the newline character at the end of the segment.")
            if kind == "line" and at + 1 == end and units[end].kind in ("table", "section"):
                raise bad("Invalid deletion range. Cannot delete the requested range: a newline cannot be deleted without the table or section break after it")
            at += 1
        self.take(tab, id, {*range(start, end)})

    def take(self, tab: Tab, id: str, places: set[int], together: bool = False) -> None:
        """Takes out the units at ``places``, or suggests to, except that what the person has only suggested goes at once:
        ``together``, only when all of them are."""
        units = tab.segments[id]
        mine = {at for at in places if self.mine & {*units[at].added}}
        mine = mine if not together or mine == places else set()
        if self.id:
            cut, places = places - mine, mine
            units = [unit._replace(cut=(*unit.cut, self.id)) if at in cut else unit for at, unit in enumerate(units)]
        tab.segments[id] = without(units, lambda at, _: at in places)

    def paths(self, given: dict, name: str, fixed: set[str] = frozenset(), whole: str = "") -> list[tuple[str, ...]]:
        """The fields a request names of the type ``name``: every one but those ``fixed`` for ``*``. ``whole``: how those start that change only whole."""
        try:
            paths = field_paths(given.get("fields", ""), name, DEFS)
        except ValueError as error:
            raise bad(str(error)) from None
        if ("*",) in paths:
            return [(field,) for field in DEFS[name]["properties"] if field not in fixed]
        for path in paths:
            if path[0] in fixed:
                raise bad(f"{path[0]} is read-only")
            if whole and path[0].startswith(whole) and len(path) > 1:
                raise bad(f"{path[0]} must be changed whole")
        return paths

    # Text and its style.

    def insertText(self, given: dict) -> None:
        if not (text := plain(given.get("text", ""))):
            raise bad("Insert text requests must specify text to insert.")
        self.insert(*self.place(given), lambda style, paragraph: letters(text, style, paragraph))

    def deleteContentRange(self, given: dict) -> None:
        self.remove(*self.range(given))

    def replaceAllText(self, given: dict) -> dict:
        self.need(given, "containsText")
        sought = given["containsText"]
        if not sought.get("text"):
            raise bad("containsText.text must not be empty")
        pattern, text, count = self.finder(sought["text"], sought), plain(given.get("replaceText", "")), 0
        for tab in self.tabs(given):
            for id, units in list(tab.segments.items()):
                made, gone, done = [], set(), 0
                # Undocumented: a match is inside one paragraph.
                for block in every(blocks(units)):
                    if block.kind != "paragraph":
                        continue
                    places = [at for at in range(block.start, block.end) if units[at][:2] != ("text", "")]
                    words = "".join(units[at].value if units[at].kind == "text" else "\ufffc" for at in places[:-1])
                    paragraph = {key: value for key, value in units[block.end - 1].value.items() if key != "changes"}
                    for match in pattern.finditer(words):
                        start, end = places[match.start()], places[match.end()]
                        if start == end:
                            continue
                        made += units[done:end]
                        gone |= {*range(len(made) - end + start, len(made))}
                        made += letters(text, units[start].style, paragraph, marks=units[start].marks, added=(self.id,) if self.id else ())
                        done, count = end, count + 1
                tab.segments[id] = made + units[done:]
                self.take(tab, id, gone)
        return {"occurrencesChanged": count}

    def restyle(self, given: dict, style: dict, paths: list[tuple[str, ...]]) -> None:
        tab, id, start, end = self.range(given)
        units = tab.segments[id]
        # The newline after a whole paragraph, whose style its bullet has, goes along.
        if units[end - 1].kind in INLINE - {"line"} and units[end].kind == "line" and units[start - 1 if start else 0].kind not in INLINE - {"line"}:
            end += 1
        linked = ("link",) in paths or any(path[0] == "link" for path in paths)
        named = {path[0] for path in paths}
        if linked and self.doc.missing(tab, style.get("link", {})):
            raise bad(f"the link {json.dumps(style['link'])} leads nowhere in the document")
        if linked and "link" in style:
            style, paths = LINKED | style, paths + [(field,) for field in LINKED if field not in named]
            style |= {key: LINKED[key] for key in LINKED if key not in named}
            # A link that goes on past the range is one link.
            while start and units[start - 1].kind in INLINE - {"line"} and units[start].style.get("link") and units[start - 1].style.get("link") == units[start].style["link"]:
                start -= 1
            while units[end - 1].style.get("link") and units[end].kind in INLINE - {"line"} and units[end].style.get("link") == units[end - 1].style["link"]:
                end += 1
        elif linked and any("link" in unit.style for unit in units[start:end]):
            before = units[start - 1].style if start and units[start - 1].kind in INLINE - {"line"} and "link" not in units[start - 1].style else {}
            style = {key: value for key, value in before.items() if key not in named} | style
            paths = paths + [(field,) for field in DEFS["TextStyle"]["properties"] if field not in named]
        parent, at = {}, start
        while at < end:
            unit = units[at]
            if unit.kind in INLINE:
                if at == start or units[at - 1].kind not in INLINE - {"line"}:
                    parent = parent_style(units[line(units, at)].value)
                mine = [path for path in paths if path[0] in named - {"link"}] if unit.kind == "line" and "link" in style else paths
                made, fields = restyled(unit.style, style, mine), sorted({path[0] for path in mine})
                sound({"$ref": "#/$defs/TextStyle"}, made, "textStyle")
                if "weightedFontFamily" in made:
                    made["weightedFontFamily"] = {"weight": 400} | made["weightedFontFamily"]
                if self.id and not self.mine & {*unit.added}:
                    units[at] = unit._replace(changes=unit.changes | {self.id: {"style": {field: made[field] for field in fields if field in made}, "fields": fields}})
                else:
                    units[at] = unit._replace(style=own_style(made, parent))
            at += 1

    def updateTextStyle(self, given: dict) -> None:
        self.need(given, "textStyle")
        self.restyle(given, given["textStyle"], self.paths(given, "TextStyle"))

    def paragraphs(self, given: dict) -> tuple[Tab, str, list[Block]]:
        tab, id, start, end = self.range(given)
        return tab, id, [block for block in every(blocks(tab.segments[id])) if block.kind == "paragraph" and block.start < end and block.end > start]

    def change_paragraph(self, tab: Tab, id: str, at: int, change: dict) -> None:
        unit = tab.segments[id][at]
        if self.id and not self.mine & {*unit.added}:
            value = unit.value | {"changes": unit.value.get("changes", {}) | {self.id: change}}
        else:
            value = paragraph_changed(unit.value, change)
        tab.segments[id][at] = unit._replace(value=value)

    def updateParagraphStyle(self, given: dict) -> None:
        self.need(given, "paragraphStyle")
        paths, style = self.paths(given, "ParagraphStyle", {"headingId", "tabStops"}, "border"), given["paragraphStyle"]
        tab, id, found = self.paragraphs(given)
        for block in found:
            own = tab.segments[id][block.end - 1].value["style"]
            made = restyled(own, style, paths)
            if made.get("namedStyleType") == "NORMAL_TEXT":
                del made["namedStyleType"]
            if not made.get("namedStyleType", "").startswith("HEADING"):
                made.pop("headingId", None)
            fields = sorted({path[0] for path in paths} | ({"headingId"} if "headingId" in own and "headingId" not in made else set()))
            self.change_paragraph(tab, id, block.end - 1, {"style": {key: made[key] for key in fields if key in made}, "fields": fields})

    def createParagraphBullets(self, given: dict) -> None:
        if (preset := given.get("bulletPreset")) not in PRESETS:
            raise bad(f"bulletPreset must be one of {', '.join(PRESETS)}")
        tab, id, found = self.paragraphs(given)
        units, everything = tab.segments[id], [block for block in every(blocks(tab.segments[id])) if block.kind == "paragraph"]
        # The list of the paragraph right before, when it is one of the same glyphs.
        before = next((units[block.end - 1].value.get("list") for block in everything if block.end == found[0].start), None) if found else None
        name = before if before and {BULLETS: "BULLET_DISC_CIRCLE_SQUARE", **tab.lists}.get(before) == preset else self.fresh({*tab.lists, BULLETS}, "kix.{}".format)
        tab.lists.setdefault(name, preset) if name != BULLETS else None
        indents = set()
        for block in found:
            tabs = 0
            while units[block.start + tabs][:2] == ("text", "\t"):
                tabs += 1
            # Undocumented: a paragraph that has a bullet keeps its level.
            self.change_paragraph(tab, id, block.end - 1, {"bullet": min(units[block.end - 1].value.get("bullet", 0) + tabs, 8), "list": name})
            indents |= {*range(block.start, block.start + tabs)}
        self.take(tab, id, indents)

    def deleteParagraphBullets(self, given: dict) -> None:
        tab, id, found = self.paragraphs(given)
        for block in found:
            value = tab.segments[id][block.end - 1].value
            if "bullet" in value:
                # The indent that keeps the text where the bullet's level had it. Undocumented: how much.
                indent = {"magnitude": 36 * (value["bullet"] + 1), "unit": "PT"}
                style = {"style": {"indentStart": indent, "indentFirstLine": indent}, "fields": ["indentFirstLine", "indentStart"]}
                self.change_paragraph(tab, id, block.end - 1, {"bullet": None} | style)

    # What stands in a paragraph.

    def put(self, given: dict, kind: str, value) -> None:
        self.insert(*self.place(given), lambda style, paragraph: [Unit(kind, value, style)])

    def insertPageBreak(self, given: dict) -> None:
        self.insert(*self.place(given, "a page break"), lambda style, paragraph: [Unit("pageBreak", True, style), Unit("line", paragraph, style)])

    def insertSectionBreak(self, given: dict) -> None:
        self.need(given, "sectionType")
        self.insert(*self.place(given, "a section break"), lambda style, paragraph: [Unit("line", paragraph, style), Unit("section", {"sectionType": given["sectionType"]})])

    def insertPerson(self, given: dict) -> None:
        self.need(given, "personProperties")
        self.put(given, "person", given["personProperties"])

    def insertDate(self, given: dict) -> None:
        self.need(given, "dateElementProperties")
        if "displayText" in given["dateElementProperties"]:
            raise bad("displayText is output only")
        shown_date(given["dateElementProperties"])
        self.put(given, "date", given["dateElementProperties"])

    def insertRichLink(self, given: dict) -> None:
        self.need(given, "richLinkProperties")
        uri = given["richLinkProperties"].get("uri", "")
        found = re.search(r"^https://(?:docs|drive)\.google\.com/.*(?:/d/|/folders/|[?&]id=)([\w-]+)", uri)
        file = self.app.drive.items.get(found.group(1)) if found else None
        if file is None or not self.app.drive.may(file, "reader"):
            raise bad(f"a rich link to {uri!r} is not supported by this connector, only one to a file of Drive you can open: for another address, link a text with updateTextStyle")
        self.put(given, "richLink", {"uri": uri, "title": file["name"], "mimeType": file["mimeType"]})

    def createFootnote(self, given: dict) -> dict:
        tab, _, _ = self.place(given)
        if given.get("location", given.get("endOfSegmentLocation")).get("segmentId"):
            raise bad("Footnotes can only be inserted in the body")
        name = self.new_part(tab, "footnotes", " ")
        self.put(given, "footnote", name)
        return {"footnoteId": name}

    def new_part(self, tab: Tab, kind: str, text: str = "") -> str:
        name = self.fresh(set().union(*(tab.segments for tab in self.doc.tabs)), "kix.{}".format)
        tab.segments[name], tab.kinds[name] = letters(f"{text}\n", {}, {"style": {}}), kind
        return name

    # Tables.

    def table(self, tab: Tab, id: str, at: int) -> Block:
        found = next((block for block in every(blocks(tab.segments[id])) if block.start == at and block.kind == "table"), None)
        if found is None:
            raise bad("Invalid table start location. Must specify the start index of the table.")
        return found

    def cell(self, given: dict) -> tuple[Tab, str, Block, tuple[int, int, int, int]]:
        """A tableCellLocation's table, and its cell, with those merged in it: (top, left, bottom, right)."""
        self.need(given, "tableCellLocation")
        place = given["tableCellLocation"]
        self.need(place, "tableStartLocation")
        tab, id = self.segment(place["tableStartLocation"])
        table = self.table(tab, id, place["tableStartLocation"].get("index", 0))
        row, column = place.get("rowIndex", 0), place.get("columnIndex", 0)
        if not (0 <= row < len(table.rows) and 0 <= column < len(table.rows[0][2])):
            raise bad(f"The table has no cell at row {row}, column {column}")
        return tab, id, table, next((box for box in merged_cells(tab.segments[id], table) if box[0] <= row < box[2] and box[1] <= column < box[3]), (row, column, row + 1, column + 1))

    def area(self, given: dict) -> tuple[Tab, str, Block, tuple[int, int, int, int], list[tuple[int, int, int, int]]]:
        """A tableRange's table and cells, and the merged cells that are in it, whole or partly."""
        self.need(given, "tableRange")
        tab, id, table, _ = self.cell(given["tableRange"])
        place = given["tableRange"]["tableCellLocation"]
        top, left = place.get("rowIndex", 0), place.get("columnIndex", 0)
        bottom, right = top + given["tableRange"].get("rowSpan", 0), left + given["tableRange"].get("columnSpan", 0)
        if not (top < bottom <= len(table.rows) and left < right <= len(table.rows[0][2])):
            raise bad("The table range must have a rowSpan and a columnSpan of at least 1, and be in the table")
        inside = [box for box in merged_cells(tab.segments[id], table) if box[0] < bottom and top < box[2] and box[1] < right and left < box[3]]
        return tab, id, table, (top, left, bottom, right), inside

    def insertTable(self, given: dict) -> None:
        rows, columns = given.get("rows", 0), given.get("columns", 0)
        if min(rows, columns) < 1 or rows * (1 + 2 * columns) > MOST:
            raise bad("a table must have at least one row and one column, and fit in a document")
        tab, id, at = self.place(given)
        if tab.kinds.get(id) == "footnotes":
            raise bad("Tables cannot be inserted inside a footnote")
        cells = [Unit("cell", {}), Unit("line", {"style": {}})] * columns
        self.insert(tab, id, at, lambda style, paragraph: [Unit("line", paragraph, style), Unit("table", None), *[Unit("row", {}), *cells] * rows, Unit("end", None)])

    def relay(self, tab: Tab, id: str, table: Block, rows: list[tuple[Unit, list[list[Unit]]]], merged: list[tuple[int, int, int, int]]) -> None:
        """Puts these rows, each its unit and its cells' units, and these merged cells in the table's place."""
        units = tab.segments[id]
        heads = {box[:2]: {"rowSpan": box[2] - box[0], "columnSpan": box[3] - box[1]} for box in merged if (box[2] - box[0]) * (box[3] - box[1]) > 1}
        made = []
        for row, (unit, cells) in enumerate(rows):
            made.append(unit)
            for column, cell in enumerate(cells):
                own = {key: value for key, value in cell[0].value.items() if key not in SPANS}
                made += [cell[0]._replace(value=own | heads.get((row, column), {})), *cell[1:]]
        units[table.start:table.end] = [units[table.start], *made, units[table.end - 1]] if rows and rows[0][1] else []

    def grid(self, tab: Tab, id: str, table: Block) -> list[tuple[Unit, list[list[Unit]]]]:
        units = tab.segments[id]
        return [(units[row], [units[start:end] for start, end, _ in cells]) for row, _, cells in table.rows]

    def empty(self, like: Unit, across: list[Unit]) -> list[Unit]:
        """A new cell, which looks like another, and which the suggestions on the whole row or column ``across`` are on too."""
        held = common(across)
        held["added"] += (self.id,) if self.id else ()
        return [Unit("cell", {key: value for key, value in like.value.items() if key not in SPANS}, **held), Unit("line", {"style": {}}, **held)]

    def add_line(self, given: dict, side: int, after: bool) -> None:
        """A row (``side`` 0) or a column (1) beside a cell's; merged cells it goes through grow."""
        tab, id, table, box = self.cell(given)
        at, rows = box[side + 2] if after else box[side], self.grid(tab, id, table)
        like = at - 1 if after else at
        merged = merged_cells(tab.segments[id], table)
        if self.id and any(one[side] < at < one[side + 2] for one in merged):
            raise bad("suggesting a change of merged cells is not supported by this connector: describe it with insertComment")
        if side:
            for _, cells in rows:
                cells.insert(at, self.empty(cells[like][0], [cell[0] for cell in cells]))
        else:
            rows.insert(at, (Unit("row", {key: value for key, value in rows[like][0].value.items() if key != "tableHeader"}), [self.empty(cell[0], [cells[column][0] for _, cells in rows]) for column, cell in enumerate(rows[like][1])]))
        moved = []
        for one in merged:
            one = list(one)
            one[side] += one[side] >= at
            one[side + 2] += one[side + 2] > at
            moved.append(tuple(one))
        self.relay(tab, id, table, rows, moved)

    def drop_lines(self, given: dict, side: int) -> None:
        """Deletes the rows or columns a cell spans."""
        tab, id, table, box = self.cell(given)
        start, end, merged = box[side], box[side + 2], merged_cells(tab.segments[id], table)
        if self.id:
            if any(one[side] < end and start < one[side + 2] for one in merged):
                raise bad("suggesting a change of merged cells is not supported by this connector: describe it with insertComment")
            cells = [cell for row, (_, _, held) in enumerate(table.rows) for column, cell in enumerate(held) if start <= (row, column)[side] < end]
            return self.take(tab, id, {at for cell in cells for at in range(cell[0], cell[1])}, True)
        rows, moved = self.grid(tab, id, table), []
        for one in merged:
            one = [place - max(0, min(place, end) - start) if at % 2 == side else place for at, place in enumerate(one)]
            if one[side] < one[side + 2]:
                moved.append(tuple(one))
        rows = [(unit, [cell for column, cell in enumerate(cells) if not side or not start <= column < end]) for row, (unit, cells) in enumerate(rows) if side or not start <= row < end]
        return self.relay(tab, id, table, rows, moved)

    def insertTableRow(self, given: dict) -> None:
        self.add_line(given, 0, given.get("insertBelow", False))

    def insertTableColumn(self, given: dict) -> None:
        self.add_line(given, 1, given.get("insertRight", False))

    def deleteTableRow(self, given: dict) -> None:
        self.drop_lines(given, 0)

    def deleteTableColumn(self, given: dict) -> None:
        self.drop_lines(given, 1)

    def mergeTableCells(self, given: dict) -> None:
        tab, id, table, box, merged = self.area(given)
        if any(one[0] < box[0] or one[1] < box[1] or one[2] > box[2] or one[3] > box[3] for one in merged):
            raise bad("The table range is not rectangular: a merged cell is partly in it")
        rows = self.grid(tab, id, table)
        text, places = [], [(row, column) for row in range(box[0], box[2]) for column in range(box[1], box[3])]
        for row, column in places:
            cell = rows[row][1][column]
            text += cell[1:] if len(cell) > 2 else []
            rows[row][1][column] = [cell[0], Unit("line", {"style": {}})]
        head = rows[box[0]][1][box[1]]
        head[1:] = text or head[1:]
        self.relay(tab, id, table, rows, [one for one in merged_cells(tab.segments[id], table) if one not in merged] + [box])

    def unmergeTableCells(self, given: dict) -> None:
        tab, id, table, _, merged = self.area(given)
        kept = [one for one in merged_cells(tab.segments[id], table) if one not in merged]
        self.relay(tab, id, table, self.grid(tab, id, table), kept)

    def set_value(self, tab: Tab, id: str, at: int, **more) -> None:
        unit = tab.segments[id][at]
        tab.segments[id][at] = unit._replace(value={key: value for key, value in (unit.value | more).items() if value != {}})

    def updateTableCellStyle(self, given: dict) -> None:
        self.need(given, "tableCellStyle")
        if ("tableRange" in given) == ("tableStartLocation" in given):
            raise bad("it must have exactly one of tableRange and tableStartLocation")
        paths = self.paths(given, "TableCellStyle", SPANS, "border")
        if "tableRange" in given:
            tab, id, table, box, merged = self.area(given)
        else:
            tab, id, table = self.started(given)
            box, merged = (0, 0, len(table.rows), len(table.rows[0][2])), []
        inside = sorted({*((row, column) for row in range(box[0], box[2]) for column in range(box[1], box[3])), *(one[:2] for one in merged)})

        def style(row: int, column: int, given: dict, fields: list[tuple[str, ...]]) -> None:
            at = table.rows[row][2][column][0]
            self.set_value(tab, id, at, style=restyled(tab.segments[id][at].value.get("style", {}), given, fields))

        for row, column in inside:
            style(row, column, given["tableCellStyle"], [path for path in paths if not path[0].startswith("border")])
        for side, other, down, right in SIDES:
            if (side,) in paths:
                for row, column in inside:
                    style(row, column, given["tableCellStyle"], [(side,)])
                    if 0 <= row + down < len(table.rows) and 0 <= column + right < len(table.rows[0][2]):
                        style(row + down, column + right, {other: given["tableCellStyle"][side]} if side in given["tableCellStyle"] else {}, [(other,)])

    def started(self, given: dict) -> tuple[Tab, str, Block]:
        self.need(given, "tableStartLocation")
        tab, id = self.segment(given["tableStartLocation"])
        return tab, id, self.table(tab, id, given["tableStartLocation"].get("index", 0))

    def pinTableHeaderRows(self, given: dict) -> None:
        tab, id, table = self.started(given)
        if not 0 <= (count := given.get("pinnedHeaderRowsCount", 0)) <= len(table.rows):
            raise bad(f"The table does not have {count} rows to pin")
        for row, (at, _, _) in enumerate(table.rows):
            style = {key: value for key, value in tab.segments[id][at].value.items() if key != "tableHeader"}
            tab.segments[id][at] = tab.segments[id][at]._replace(value=style | ({"tableHeader": True} if row < count else {}))

    # Tabs, headers and the style of the document.

    def shown_tab(self, tab: Tab) -> dict:
        depth, parent = 0, tab.parent
        while parent:
            depth, parent = depth + 1, parent.parent
        among = [other for other in self.doc.tabs if other.parent is tab.parent]
        out = {"tabId": tab.id, "title": tab.title, "index": among.index(tab)} | ({"iconEmoji": tab.icon} if tab.icon else {})
        return out | ({"parentTabId": tab.parent.id, "nestingLevel": depth} if tab.parent else {})

    def arrange(self, tab: Tab, given: dict) -> None:
        """Gives a tab, already the last of all, the properties of ``given``, and puts it and its children in their place."""
        if "title" in given:
            if not given["title"]:
                raise bad("a tab must have a title")
            tab.title = given["title"]
        if "iconEmoji" in given:
            if given["iconEmoji"] and not emoji(given["iconEmoji"]):
                raise bad(f"{given['iconEmoji']!r} is not a single emoji")
            tab.icon = given["iconEmoji"]
        if "parentTabId" in given:
            tab.parent = self.tab(given["parentTabId"]) if given["parentTabId"] else None
        above, parent = 1, tab.parent
        while parent:
            if parent is tab:
                raise bad("a tab cannot be inside itself")
            above, parent = above + 1, parent.parent
        among = [other for other in self.doc.tabs if other.parent is tab.parent and other is not tab]
        if not 0 <= (index := given.get("index", len(among))) <= len(among):
            raise bad(f"index {index} is not a place among the {len(among)} other tabs there")
        among.insert(index, tab)
        ordered = []

        def walk(held: list[Tab], depth: int) -> None:
            if held and depth > 3:
                raise bad("tabs are nested at most 3 deep")
            for one in held:
                ordered.append(one)
                walk(among if one is tab.parent else [other for other in self.doc.tabs if other.parent is one], depth + 1)

        walk(among if tab.parent is None else [other for other in self.doc.tabs if other.parent is None], 1)
        self.doc.tabs[:] = ordered

    def addDocumentTab(self, given: dict) -> dict:
        wanted = given.get("tabProperties", {})
        if odd := wanted.keys() & {"tabId", "nestingLevel"}:
            raise bad(f"{sorted(odd)[0]} cannot be set")
        tab = Tab({"id": self.fresh({tab.id for tab in self.doc.tabs}, "t.{}".format), "title": f"Tab {len(self.doc.tabs) + 1}", "body": [""]})
        self.doc.tabs.append(tab)
        self.arrange(tab, wanted)
        return {"tabProperties": self.shown_tab(tab)}

    def updateDocumentTabProperties(self, given: dict) -> None:
        wanted = given.get("tabProperties", {})
        self.need(wanted, "tabId")
        tab, fields = self.tab(wanted["tabId"]), {path[0] for path in self.paths(given, "TabProperties", {"tabId", "nestingLevel"})}
        if given["fields"].strip() == "*":
            fields &= wanted.keys()
        now = self.shown_tab(tab)
        blank = {"title": "", "iconEmoji": "", "parentTabId": "", "index": 0}
        chosen = {field: wanted.get(field, blank[field]) for field in fields}
        self.arrange(tab, ({"index": now["index"]} if chosen.get("parentTabId", now.get("parentTabId", "")) == now.get("parentTabId", "") else {}) | chosen)

    def deleteTab(self, given: dict) -> None:
        self.need(given, "tabId")
        gone = [self.tab(given["tabId"] or "?")]
        for tab in self.doc.tabs:
            if tab.parent in gone:
                gone.append(tab)
        if len(gone) == len(self.doc.tabs):
            raise bad("the last tab of a document cannot be deleted")
        self.doc.tabs[:] = [tab for tab in self.doc.tabs if tab not in gone]

    def mark(self, given: dict, comment: str) -> str:
        """Puts a comment on the range of a request; its text."""
        tab, id, start, end = self.range(given)
        units = tab.segments[id]
        if not any(unit.kind in INLINE for unit in units[start:end]):
            raise bad("the range has no text")
        units[start:end] = [unit._replace(marks=unit.marks | {comment}) if unit.kind in INLINE else unit for unit in units[start:end]]
        return "".join(shown(unit) for unit in units[start:end]).strip("\n")

    def add_part(self, given: dict, kind: str, field: str) -> str:
        self.need(given, "type")
        place = given.get("sectionBreakLocation", {})
        tab, id = self.segment(place)
        at = place.get("index", 0)
        if id or not 0 <= at < len(tab.segments[""]) or tab.segments[""][at].kind != "section":
            raise bad("sectionBreakLocation must be the index of a section break in the body")
        style = tab.segments[""][at].value if at else tab.style
        if field in style:
            raise bad(f"Default {kind[:-1]} already exists. ID: {style[field]}")
        name = self.new_part(tab, kind)
        if at:
            tab.segments[""][at] = tab.segments[""][at]._replace(value=style | {field: name})
        else:
            tab.style = style | {field: name}
        return name

    def drop_part(self, given: dict, kind: str) -> None:
        name = f"{kind[:-1]}Id"
        self.need(given, name)
        tab = self.tab(given.get("tabId"))
        if tab.kinds.get(given[name]) != kind:
            raise bad(f"No {kind[:-1]} with id: {given[name]}")
        del tab.segments[given[name]], tab.kinds[given[name]]
        tab.style = {key: value for key, value in tab.style.items() if key not in HEADERS or value != given[name]}
        tab.segments[""] = [unit._replace(value={key: value for key, value in unit.value.items() if key not in HEADERS or value != given[name]}) if unit.kind == "section" else unit for unit in tab.segments[""]]

    def createHeader(self, given: dict) -> dict:
        return {"headerId": self.add_part(given, "headers", "defaultHeaderId")}

    def createFooter(self, given: dict) -> dict:
        return {"footerId": self.add_part(given, "footers", "defaultFooterId")}

    def deleteHeader(self, given: dict) -> None:
        self.drop_part(given, "headers")

    def deleteFooter(self, given: dict) -> None:
        self.drop_part(given, "footers")

    def updateDocumentStyle(self, given: dict) -> None:
        self.need(given, "documentStyle")
        tab = self.tab(given.get("tabId"))
        tab.style = restyled(tab.style, given["documentStyle"], self.paths(given, "DocumentStyle", HEADERS))

    # Comments and suggestions.

    def insertComment(self, given: dict) -> dict:
        if not given.get("content"):
            raise bad("content is required")
        made = {"id": self.thread_id(), "posts": [self.post(given["content"], assignee=given.get("assigneeEmailAddress"))]}
        quote = self.mark(given, made["id"])
        self.doc.comments.append(made := made | ({"quote": quote} if quote else {}))
        return {"commentThread": shown_thread(made, self.app.state)}

    def deleteComment(self, given: dict) -> None:
        super().deleteComment(given)
        for tab in self.doc.tabs:
            for units in tab.segments.values():
                units[:] = [unit._replace(marks=unit.marks - {given["commentId"]}) for unit in units]

    def close(self, given: dict, accept: bool) -> dict:
        """Accepts or rejects a suggestion, which is open; its thread."""
        self.need(given, "suggestionId")
        thread = self.thread(given)
        if thread.get("status", "OPEN") != "OPEN":
            raise bad(f"The suggestion {thread['id']} is already {thread['status'].lower()}")
        for tab in self.doc.tabs:
            tab.segments = {id: settled(units, accept, {thread["id"]}) for id, units in tab.segments.items()}
        return thread

    def acceptSuggestion(self, given: dict) -> None:
        thread = self.close(given, True)
        thread["status"] = "ACCEPTED"
        thread["posts"].append(self.post("", action="ACCEPT"))

    def rejectSuggestion(self, given: dict) -> None:
        thread = self.close(given, False)
        if not self.editor and thread["posts"][0]["author"] != self.me:
            raise ToolError("PERMISSION_DENIED: The caller does not have permission")
        thread["status"] = "REJECTED"
        thread["posts"].append(self.post("", action="REJECT"))

    def deleteSuggestion(self, given: dict) -> None:
        self.need(given, "suggestionId")
        thread = self.thread(given)
        if thread["posts"][0]["author"] != self.me:
            raise ToolError("PERMISSION_DENIED: The caller does not have permission")
        if thread.get("status", "OPEN") == "OPEN":
            self.close(given, False)
        self.doc.suggestions.remove(thread)


def emoji(text: str) -> bool:
    """Whether it is one emoji: a symbol, with what joins and colors it, two letters of a flag, or a keycap."""
    if re.fullmatch("[\U0001f1e6-\U0001f1ff]{2}|[0-9#*]\ufe0f?\u20e3", text):
        return True
    parts = text.split("\u200d")
    return all(part and unicodedata.category(part[0]) == "So" and all(letter == "\ufe0f" or "\U0001f3fb" <= letter <= "\U0001f3ff" for letter in part[1:]) for part in parts)


def shown(unit: Unit) -> str:
    """A unit as plain text."""
    if unit.kind in ("text", "line"):
        return unit.value if unit.kind == "text" else "\n"
    return {"person": lambda held: held.get("name") or held["email"], "richLink": lambda held: held["title"], "date": shown_date}.get(unit.kind, lambda held: "")(unit.value)


def glyph(preset: str, level: int, counts: list[int]) -> str:
    """What a paragraph's bullet shows; ``counts`` are the numbers of its level and those above."""
    kind = PRESETS[preset][level % len(PRESETS[preset])] if not preset.endswith("NESTED") else "DECIMAL"

    def number(kind: str, count: int) -> str:
        if "ALPHA" in kind:
            text = chr(97 + (count - 1) % 26) * ((count - 1) // 26 + 1)
        elif "ROMAN" in kind:
            text = "".join(letters * (count % above // value) for above, value, letters in ROMAN)
        else:
            text = f"{count:02}" if kind == "ZERO_DECIMAL" else str(count)
        return text.upper() if kind.startswith("UPPER") else text

    if preset.startswith("BULLET"):
        return "*"
    if preset.endswith("NESTED"):
        return "".join(f"{count}." for count in counts)
    return number(kind, counts[-1]) + (")" if preset.endswith("PARENS") else ".")


ROMAN = [
    (10**9, 1000, "m"), (1000, 900, "cm"), (900, 500, "d"), (500, 400, "cd"), (400, 100, "c"), (100, 90, "xc"), (90, 50, "l"), (50, 40, "xl"), (40, 10, "x"), (10, 9, "ix"), (9, 5, "v"), (5, 4, "iv"), (4, 1, "i"),
]


class GoogleDocs(App):
    def check_state(self) -> None:
        if "google-drive" not in self.apps:
            raise ValueError("a document is a file of Drive: the case must give google-drive the same data file")
        self.drive = self.apps["google-drive"]
        for file in self.state["files"]:
            content = file.get("content", "")
            # A text is read when the document is opened: any text can be one.
            if file["mimeType"] != DOC or isinstance(content, str):
                continue
            try:
                doc = self.read(content)
                kept = doc.written()
            except ToolError as error:
                raise ValueError(f"the document {file['id']}: {str(error).removeprefix('INVALID_ARGUMENT: ')}") from None
            if not same(kept, content):
                raise ValueError(f"the document {file['id']}: {difference(content, kept, 'content')}")

    def read(self, content: str | dict) -> Doc:
        doc = Doc(copy.deepcopy(content))
        doc.settle()
        doc.check(self.state["people"])
        if lost := [place for place in doc.nowhere() if place not in doc.gone]:
            raise bad(f"a link leads to {json.dumps(lost[0])}, which the document does not have")
        return doc

    # What Drive asks of the app that edits its documents.

    def text(self, content: str | dict) -> str:
        """The plain text Drive exports: every tab without its suggestions, a line for each paragraph, then its footnotes."""
        if isinstance(content, str):
            return plain(content)
        out = []
        for tab in self.read(content).tabs:
            tab.segments = {id: settled(units, False) for id, units in tab.segments.items()}
            notes, counts = tab.notes(), {}
            for id in ("", *notes):
                units = tab.segments[id]
                for block in every(blocks(units)):
                    if block.kind != "paragraph":
                        continue
                    value = units[block.end - 1].value
                    text = "".join(f"[{notes.index(unit.value) + 1}]" if unit.kind == "footnote" else shown(unit) for unit in units[block.start:block.end - 1])
                    if "bullet" in value:
                        level, count = value["bullet"], counts.setdefault(value["list"], [0] * 9)
                        count[level:] = [count[level] + 1] + [0] * (8 - level)
                        text = f"{'   ' * level}{glyph(tab.lists.get(value['list'], 'BULLET_DISC_CIRCLE_SQUARE'), level, [held or 1 for held in count[:level + 1]])} {text}"
                    out.append(f"[{notes.index(id) + 1}] {text.strip()}" if id and block.start == 0 else text)
        return "\n".join(out)

    def replaced(self, content: dict, text: str) -> dict:
        """The content once Drive writes a text over it: one tab, and the comments, which are no longer at a place."""
        before, doc = Doc(copy.deepcopy(content)), Doc(text)
        doc.tabs[0].id, doc.tabs[0].title, doc.comments = before.tabs[0].id, before.tabs[0].title, before.comments
        doc.settle()
        return doc.written()

    def copied(self, content: dict, comments: bool) -> dict:
        """The content of a copy, with the comments and suggestions or without."""
        if comments:
            return content
        doc = Doc(copy.deepcopy(content))
        doc.comments, doc.suggestions = [], []
        for tab in doc.tabs:
            tab.segments = {id: [unit._replace(marks=frozenset()) for unit in settled(units, False)] for id, units in tab.segments.items()}
        doc.settle()
        return doc.written()

    # What the tools answer.

    def style_changes(self, what: str, name: str, changes: dict) -> dict:
        """Suggested changes of a style, as the API answers them."""
        held = {id: {name: change["style"], f"{name}SuggestionState": {f"{field}Suggested": True for field in change["fields"]}} for id, change in changes.items() if "fields" in change}
        return {what: held} if held else {}

    def suggested(self, unit: Unit) -> dict:
        return ({"suggestedInsertionIds": list(unit.added)} if unit.added else {}) | ({"suggestedDeletionIds": list(unit.cut)} if unit.cut else {})

    def element(self, tab: Tab, group: list[Unit]) -> dict:
        """A ParagraphElement."""
        unit = group[0]
        more = {"textStyle": unit.style} | self.suggested(unit) | self.style_changes("suggestedTextStyleChanges", "textStyle", unit.changes)
        if unit.kind in ("text", "line"):
            return {"textRun": {"content": "".join(shown(one) for one in group)} | more}
        value = {
            "footnote": lambda held: {"footnoteId": held, "footnoteNumber": str(tab.notes().index(held) + 1)}, "person": lambda held: {"personProperties": held},
            "richLink": lambda held: {"richLinkProperties": held}, "date": lambda held: {"dateElementProperties": held | {"displayText": shown_date(held)}},
        }.get(unit.kind, lambda held: {})(unit.value)
        return {OBJECTS[unit.kind]: value | more}

    def content(self, tab: Tab, units: list[Unit], found: list[Block]) -> list[dict]:
        """StructuralElements."""

        def span(start: int, end: int) -> dict:
            return ({"startIndex": start} if start else {}) | {"endIndex": end}

        out = []
        for block in found:
            first, last = units[block.start], units[block.end - 1]
            if block.kind == "section":
                style = {"columnSeparatorStyle": "NONE", "contentDirection": "LEFT_TO_RIGHT", "sectionType": "CONTINUOUS"} | first.value
                made = {"sectionBreak": {"sectionStyle": style} | self.suggested(first)}
            elif block.kind == "table":
                rows = []
                for row, end, cells in block.rows:
                    held = [
                        span(cell, stop) | {"content": self.content(tab, units, inside), "tableCellStyle": {"rowSpan": 1, "columnSpan": 1} | units[cell].value.get("style", {}) | {key: value for key, value in units[cell].value.items() if key in SPANS}} | self.suggested(units[cell])
                        for cell, stop, inside in cells
                    ]
                    rows.append(span(row, end) | {"tableCells": held, "tableRowStyle": units[row].value} | self.suggested(units[row]))
                columns = [{"widthType": "EVENLY_DISTRIBUTED"}] * len(block.rows[0][2])
                made = {"table": {"rows": len(rows), "columns": len(columns), "tableRows": rows, "tableStyle": {"tableColumnProperties": columns}} | self.suggested(first)}
            else:
                elements, at = [], block.start
                for group in runs(units[block.start:block.end], False):
                    elements.append(span(at, at + len(group)) | self.element(tab, group))
                    at += len(group)
                value, changes = last.value, last.value.get("changes", {})
                made = {"elements": elements, "paragraphStyle": {"namedStyleType": "NORMAL_TEXT", "direction": "LEFT_TO_RIGHT"} | value["style"]}
                if "bullet" in value:
                    made["bullet"] = {"listId": value["list"]} | ({"nestingLevel": value["bullet"]} if value["bullet"] else {}) | {"textStyle": last.style}
                made |= self.style_changes("suggestedParagraphStyleChanges", "paragraphStyle", changes)
                bullets = {
                    id: {"bullet": {"listId": change["list"], "nestingLevel": change["bullet"]} if change["bullet"] is not None else {}, "bulletSuggestionState": {"listIdSuggested": True, "nestingLevelSuggested": True}}
                    for id, change in changes.items() if "bullet" in change
                }
                made = {"paragraph": made | ({"suggestedBulletChanges": bullets} if bullets else {})}
            out.append(span(block.start, block.end) | made)
        return out

    def list(self, preset: str) -> dict:
        levels = []
        for level in range(9):
            kind = PRESETS[preset][level % len(PRESETS[preset])]
            form = "".join(f"%{at}." for at in range(level + 1)) if preset.endswith("NESTED") else f"%{level})" if preset.endswith("PARENS") else f"%{level}." if preset.startswith("NUMBERED") else f"%{level}"
            indent = {"indentFirstLine": {"magnitude": 36 * level + 18, "unit": "PT"}, "indentStart": {"magnitude": 36 * level + 36, "unit": "PT"}}
            levels.append({"bulletAlignment": "START", "glyphFormat": form, "startNumber": 1, "textStyle": {}} | ({"glyphType": kind} if preset.startswith("NUMBERED") else {"glyphSymbol": kind}) | indent)
        return {"listProperties": {"nestingLevels": levels}}

    def tab(self, edits: Edits, tab: Tab, comments: bool) -> dict:
        out = {"body": {"content": self.content(tab, tab.segments[""], tab.blocks[""])}}
        for kind in PARTS:
            if held := {id: {f"{kind[:-1]}Id": id, "content": self.content(tab, tab.segments[id], tab.blocks[id])} for id in tab.segments if tab.kinds.get(id) == kind}:
                out[kind] = held
        out |= {"documentStyle": tab.style}
        out |= {"lists": lists} if (lists := {id: self.list(preset) for id, preset in {BULLETS: "BULLET_DISC_CIRCLE_SQUARE", **tab.lists}.items() if id in tab.used("list")}) else {}
        if comments and (used := tab.used("comments")):
            out["commentAnchors"] = {comment["id"]: {"anchorId": comment["id"], "ranges": tab.ranges(comment["id"])} for comment in edits.doc.comments if comment["id"] in used}
        children = [self.tab(edits, other, comments) for other in edits.doc.tabs if other.parent is tab]
        return {"tabProperties": edits.shown_tab(tab), "documentTab": out} | ({"childTabs": children} if children else {})

    def revision(self, file: dict) -> str:
        return hashlib.sha256(json.dumps([file["name"], file.get("content", "")], sort_keys=True).encode()).hexdigest()[:40]

    # The tools.

    def read_doc(self, documentId, commentsIncluded=False, suggestionsViewMode="DEFAULT_FOR_CURRENT_ACCESS"):
        file = self.drive.opened(documentId, DOC, "reader")
        doc, sees = self.read(file.get("content", "")), self.drive.may(file, "commenter")
        mode = suggestionsViewMode if suggestionsViewMode != "DEFAULT_FOR_CURRENT_ACCESS" else "SUGGESTIONS_INLINE" if sees else "PREVIEW_WITHOUT_SUGGESTIONS"
        if commentsIncluded and suggestionsViewMode.startswith("PREVIEW"):
            raise bad(f"comments_included cannot be true with the suggestions_view_mode {suggestionsViewMode}")
        if not sees and (commentsIncluded or mode != "PREVIEW_WITHOUT_SUGGESTIONS"):
            raise ToolError("PERMISSION_DENIED: The caller does not have permission")
        if mode != "SUGGESTIONS_INLINE":
            for tab in doc.tabs:
                tab.segments = {id: settled(units, mode == "PREVIEW_SUGGESTIONS_ACCEPTED") for id, units in tab.segments.items()}
            doc.settle()
        edits = Edits(self, doc, False, False)
        out = {"documentId": documentId, "title": file["name"]} | ({"revisionId": self.revision(file)} if self.drive.may(file, "writer") else {}) | {"suggestionsViewMode": mode}
        out["tabs"] = [self.tab(edits, tab, commentsIncluded) for tab in doc.tabs if tab.parent is None]
        if commentsIncluded:
            out["commentsViewMode"] = "COMMENTS_VIEW_MODE_INCLUDED"
            out["comments"] = [shown_thread(comment, self.state) for comment in doc.comments]
            out["suggestions"] = [
                {"suggestionId": held["id"], "status": held.get("status", "OPEN"), "headPost": shown_post(held["posts"][0], self.state)} | ({"replies": [shown_post(post, self.state) for post in held["posts"][1:]]} if held["posts"][1:] else {})
                for held in doc.suggestions
            ]
        return {"content": out}

    def update_doc(self, documentId, requests=(), writeControl=None):
        control, kinds = writeControl or {}, {kind for request in requests for kind in request}
        suggesting = control.get("writeMode") == "SUGGEST"
        file = self.drive.opened(documentId, DOC, "commenter" if kinds <= COMMENTING or suggesting and "acceptSuggestion" not in kinds else "writer")
        if {"requiredRevisionId", "targetRevisionId"} <= set(control):
            raise bad("Only one of requiredRevisionId and targetRevisionId can be set")
        # The simulation keeps no earlier revision that a targetRevisionId could name.
        for field in ("requiredRevisionId", "targetRevisionId"):
            if control.get(field, self.revision(file)) != self.revision(file):
                raise bad(f"The {field} does not match the latest revision of the document")
        if not requests:
            raise bad("Must specify at least one request.")
        doc = self.read(file.get("content", ""))
        edits = Edits(self, doc, self.drive.may(file, "writer"), suggesting)
        replies = [edits.make(request, at) for at, request in enumerate(requests)]
        doc.check(self.state["people"])
        self.drive.edited(file, "update_doc")
        file["content"] = doc.written()
        file.pop("size", None)
        return {"replies": replies, "writeControl": {"requiredRevisionId": self.revision(file)}}
