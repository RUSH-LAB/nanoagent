"""Rebuild a quoted email chain as a conversation: every message once, oldest first, with its sender.

The newest email carries the earlier ones as quotes, so no storage is needed. Handles `>` quoting under an
"On ... wrote:" line (also wrapped over several lines), Outlook and forwarded header blocks, answers written
between quoted lines, and a mail client's export of a whole thread ("==== Message 2 of 3 ===="). Each message
keeps its date, which decides things like a refund window. Code only: no model call."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass, field

_QUOTE = re.compile(r"^\s*> ?")
_DIVIDER = re.compile(r"^\s*(?:-{2,}\s*(?:original\s+message|forwarded\s+message)\s*-{2,}|_{10,})\s*$", re.I)
_HEADER = re.compile(r"^\s*\*?(From|Sent|Date|To|Cc|Bcc|Subject)\s*:\*?\s*(.*)$", re.I)
_EXPORT = re.compile(r"^\s*={2,}\s*Message\s+\d+\s+of\s+\d+\s*={2,}\s*$", re.I)
_SIGNATURE = re.compile(r"^\s*--\s*$")
_DISCLAIMER = re.compile(r"^\s*this\s+(?:email|message)\s+and\s+any\s+attachments", re.I)
# a sentence or an amount of money: something the writer is saying, not a name, title or phone number
_CONTENT = re.compile(r"(?:\S+\s+){2,}\S*[.?!]\s*$|[$\u00a3\u20ac\u20b9]\s?\d")
_DATE_END = re.compile(r"^.*(?:\b\d{1,2}:\d\d(?:\s*[AP]\.?M\.?)?|\b\d{4}),?\s+", re.I)


@dataclass
class Message:
    sender: str  # "" when the email does not say, which is normal for the newest one
    lines: list[str] = field(default_factory=list)
    date: str = ""  # as the email writes it

    @property
    def text(self) -> str:
        return "\n".join(" ".join(ln.split()) for ln in self.lines if ln.strip())


def _attribution(lines: list[str], i: int) -> tuple[int, str, str] | None:
    """An "On <date>, <who> wrote:" line starting at i, possibly wrapped: (lines used, who, date)."""
    if lines[i].split()[:1] != ["On"]:
        return None
    joined = ""
    for n, line in enumerate(lines[i : i + 3], 1):
        joined = f"{joined} {line.strip()}".strip()
        if joined.endswith("wrote:"):
            if not any(c.isdigit() for c in joined):
                return None
            who = joined[3 : -len("wrote:")].strip()
            found = _DATE_END.match(who)
            end = found.end() if found else 0
            return n, who[end:].strip(), " ".join(who[:end].split()).rstrip(",")
    return None


def _headers(lines: list[str], i: int) -> tuple[int, str, str, str] | None:
    """An Outlook or forwarded header block starting at i: (lines used, sender, subject, date)."""
    j = i
    divided = bool(_DIVIDER.match(lines[j]))
    if divided:
        j += 1
        while j < len(lines) and not lines[j].strip():
            j += 1
    found: dict[str, str] = {}
    while j < len(lines) and (m := _HEADER.match(lines[j])):
        name = m.group(1).lower()
        found[name] = m.group(2).strip()
        j += 1
        # a long list of recipients runs on to the next lines
        while name in ("to", "cc", "bcc") and j < len(lines) and lines[j - 1].rstrip().endswith((";", ",")) and "@" in lines[j]:
            j += 1
    # "From:" and "Date:" alone also appear in ordinary writing, so ask for one more sign that this is a header
    sign = divided or "to" in found or "subject" in found or "@" in found.get("from", "")
    if "from" in found and ("sent" in found or (sign and re.search(r"\d", found.get("date", "")))):
        return j - i, found["from"], found.get("subject", ""), found.get("sent") or found.get("date", "")
    return (1, "", "", "") if divided else None


def _signature(lines: list[str], i: int) -> bool:
    """Is the "--" at line i the start of a signature? People also type it as a divider, so not if the text
    under it, up to the next quote or header, says something. Keeping a signature costs less than losing a request."""
    if not _SIGNATURE.match(lines[i]):
        return False
    for n in range(i + 1, len(lines)):
        if _QUOTE.match(lines[n]) or _attribution(lines, n) or _headers(lines, n):
            break
        if _DISCLAIMER.match(lines[n]):
            break
        if _CONTENT.search(lines[n]):
            return False
    return True


def parse(lines: list[str], sender: str, removed: list[tuple[str, str]], subjects: list[str], date: str = "") -> list[Message]:
    """Messages found in `lines`, oldest first. The last one is the message `lines` itself belongs to."""
    older: list[Message] = []
    runs: list[tuple[bool, list[str]]] = []  # (is quoted, lines) for this message and what it quotes
    quoted_sender = quoted_date = ""
    signed = False
    i = 0
    while i < len(lines):
        line = lines[i]
        if _QUOTE.match(line):
            if not runs or not runs[-1][0]:
                runs.append((True, []))
            runs[-1][1].append(_QUOTE.sub("", line, count=1))
            signed = False
            i += 1
            continue
        if att := _attribution(lines, i):
            used, quoted_sender, quoted_date = att
            removed += [("header", ln) for ln in lines[i : i + used]]
            i += used
            signed = False
            # some clients do not add ">" under the line: the rest of the email is then the older message
            rest = next((ln for ln in lines[i:] if ln.strip()), "")
            if rest and not _QUOTE.match(rest):
                older = parse(lines[i:], quoted_sender, removed, subjects, quoted_date)
                break
            continue
        if head := _headers(lines, i):
            used, who, subject, when = head
            removed += [("header", ln) for ln in lines[i : i + used]]
            if subject:
                subjects.append(subject)
            older = parse(lines[i + used :], who, removed, subjects, when)
            break
        if _signature(lines, i):
            signed = True
        if signed:
            removed.append(("signature", line))
        elif _DISCLAIMER.match(line):
            removed.append(("disclaimer", line))
        elif line.strip():
            if not runs or runs[-1][0]:
                runs.append((False, []))
            runs[-1][1].append(line)
        i += 1

    # text between two quoted parts means the writer answered inline, so the questions stay beside the answers
    quoted = [n for n, (q, _) in enumerate(runs) if q]
    inline = any(not runs[n][0] for n in range(quoted[0], quoted[-1])) if quoted else False
    own: list[str] = []
    for is_quote, block in runs:
        if not is_quote:
            own += block
        elif inline:
            own += [f"> {ln.strip()}" for ln in block if ln.strip() and not _QUOTE.match(ln)]
    if quoted:
        whole = [ln for is_quote, block in runs if is_quote for ln in block]
        older = parse(whole, quoted_sender, removed, subjects, quoted_date) + older
    return older + [Message(sender, own, date)]


def _copies(quote: Message, original: Message) -> bool:
    """Every line of the quote is in the original: a copy, whether whole, trimmed, or one sentence picked out."""
    lines = set(original.text.split("\n"))
    return all(line in lines or (len(line.split()) >= 5 and line in original.text) for line in quote.text.split("\n"))


def _export(lines: list[str], removed: list[tuple[str, str]], subjects: list[str]) -> list[Message]:
    """An export lists the messages oldest first, each with its headers, and each may quote the ones before it.
    A quoted copy of a message already listed is dropped; a quote of anything else is kept, before its reply."""
    blocks: list[list[str]] = [[]]
    for line in lines:
        if _EXPORT.match(line):
            removed.append(("header", line))
            blocks.append([])
        else:
            blocks[-1].append(line)
    out: list[Message] = []
    for block in blocks:
        start = next((n for n, line in enumerate(block) if line.strip()), None)
        if start is None:
            continue
        sender = date = ""
        if head := _headers(block, start):
            used, sender, subject, date = head
            removed += [("header", line) for line in block[start : start + used]]
            if subject:
                subjects.insert(0, subject)
            block = block[:start] + block[start + used :]
        *quoted, own = parse(block, sender, removed, [], date)
        for old in quoted:
            if old.text and any(_copies(old, kept) for kept in out):
                removed += [("duplicate", line) for line in old.lines]
            else:
                out.append(old)
        out.append(own)
    return out


def _label(sender: str, newest: bool, support_domains: tuple[str, ...]) -> str:
    address = re.search(r"[\w.+-]+@([\w-]+(?:\.[\w-]+)+)", sender)
    name = re.sub(r"\s*[<\[(].*$", "", sender).strip(" \"'*") or sender.strip("<> ")
    name = " ".join(name.split())
    if address and support_domains:
        role = "Support" if address.group(1).lower() in {d.lower() for d in support_domains} else "Customer"
        name = f"{role} ({name})"
    if newest:
        return f"{name or 'Sender'}, newest message"
    return name or "Earlier message"


def _once(messages: list[Message], removed: list[tuple[str, str]]) -> list[Message]:
    """Drop a later copy of a message (two mail programs quoting it). Short ones ("Yes.") may well be sent twice,
    and the newest message is always kept."""
    seen: list[tuple[str, str]] = []
    out = []
    for m in messages[:-1]:
        said = " ".join(m.text.casefold().split())
        if len(said.split()) >= 8 and any(said == t and (m.sender == s or not m.sender or not s) for s, t in seen):
            removed += [("duplicate", line) for line in m.lines]
            continue
        seen.append((m.sender, said))
        out.append(m)
    return [*out, messages[-1]]


def rebuild(text: str, support_domains: tuple[str, ...] = ()) -> tuple[str, list[tuple[str, str]]]:
    """(conversation, what was removed). A lone message comes back without labels."""
    removed: list[tuple[str, str]] = []
    subjects: list[str] = []
    lines = text.split("\n")
    exported = any(_EXPORT.match(line) for line in lines)
    found = _export(lines, removed, subjects) if exported else parse(lines, "", removed, subjects)
    messages = [m for m in found if m.text]
    if not messages:
        return "", removed
    if not exported:  # an export's messages are all real, however alike
        messages = _once(messages, removed)
    if len(messages) == 1 and not subjects:
        return messages[0].text, removed
    newest = messages[-1]
    out = []
    for m in messages:
        label = _label(m.sender, m is newest, support_domains)
        date = " ".join(m.date.split()).replace("[", "(").replace("]", ")")
        out.append(f"[{label}{', ' + date if date else ''}]\n{m.text}")
    if subjects:
        # every different subject, oldest first, without reply prefixes: they often hold order or ticket numbers
        plain = [" ".join(re.sub(r"^(?:\s*(?:re|fw|fwd)\s*:)+", "", s, flags=re.I).split()) for s in reversed(subjects)]
        out.insert(0, "Subject: " + " | ".join(dict.fromkeys(plain)))
    return "\n\n".join(out), removed


def _plain(line: str) -> str:
    """A line without its quote marks and spacing, so a quoted copy equals the original."""
    return " ".join(re.sub(r"^(?:\s*>)+", "", line).split())


def unaccounted(text: str, cleaned: str, removed: list[tuple[str, str]]) -> list[str]:
    """Lines of the email that are neither in the cleaned text nor listed as removed. Should always be empty.

    Counted, not just looked up: a line written twice must be accounted for twice. This catches lines that
    vanish, not lines filed under the wrong reason or given to the wrong sender."""
    have = Counter(_plain(ln) for ln in cleaned.split("\n"))
    have.update(_plain(ln) for _, ln in removed)
    need = Counter(_plain(ln) for ln in text.split("\n"))
    del need[""]
    return list((need - have).elements())
