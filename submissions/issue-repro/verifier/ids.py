"""How a member may name a SWE-bench Verified instance, and what is said when this plugin does not
offer it. This file is byte-identical in src/plugin/ids.py and verifier/ids.py (a test checks), so
the tools and the verifier read the task's input the same way. Standard library only: re, difflib."""

import difflib
import re

# owner__repo-N, the dataset's own form.
ID = re.compile(r"^([a-z0-9][a-z0-9_.-]*)__([a-z0-9][a-z0-9_.-]*)-([0-9]{1,7})$")
# https://github.com/owner/repo/pull/N, with or without the scheme (any case), its .diff or .patch
# form, and anything after the number.
URL = re.compile(
    r"^(?:https?://)?(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)/pull/([0-9]{1,7})(?:\.diff|\.patch)?(?:[/?#].*)?$",
    re.IGNORECASE,
)
# owner/repo#N
SHORT = re.compile(r"^([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)#([0-9]{1,7})$")
MAX_TEXT = 300


def canonical(text):
    """The instance id ``text`` names (``owner__repo-N``, lower case), or None when it is in no known form."""
    if not isinstance(text, str):
        return None
    value = text.strip()
    if not value or len(value) > MAX_TEXT:
        return None
    for pattern in (URL, SHORT):
        match = pattern.fullmatch(value)
        if match:
            owner, repo, number = match.groups()
            return f"{owner.lower()}__{repo.lower()}-{int(number)}"
    match = ID.fullmatch(value.lower())
    if match:
        owner, repo, number = match.groups()
        return f"{owner}__{repo}-{int(number)}"
    return None


def problem(text, offered, rejected):
    """Why ``text`` names no instance in ``offered`` (ids), or None. ``rejected`` maps the dataset's
    other ids to the plain reason they are not offered."""
    instance = canonical(text)
    if instance is None:
        return (
            f"{str(text).strip()[:80]!r} is not an instance id: give a SWE-bench Verified id such as "
            "django__django-16485, its pull request URL, or owner/repo#16485"
        )
    if instance in offered:
        return None
    if instance in rejected:
        return f"{instance} is in SWE-bench Verified but not offered: {rejected[instance]}"
    close = difflib.get_close_matches(instance, sorted(offered), n=3, cutoff=0.8)
    hint = f"; closest offered: {', '.join(close)}" if close else ""
    return f"{instance} is not a SWE-bench Verified issue this plugin offers{hint}"
