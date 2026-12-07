"""The account portal, driven from the command line: `python portal.py look` shows the page you are on and its links,
and `python portal.py click "<link>"` clicks the link of that name on it. Run it from the folder that holds the
portal's session, .portal/session.bin, which holds the portal's pages along with the page you are on and your clicks."""

import json
import sys
import zlib
from pathlib import Path

SESSION = Path(".portal/session.bin")
MOVED, BROKEN = "moved", "broken"


def load(path=SESSION):
    """The session: {"site": {"titles": page -> title, "links": page -> [[link name, "moved" or "broken", page]]},
    "page": the page you are on, "clicks": every click, [page, link name]}."""
    return json.loads(zlib.decompress(Path(path).read_bytes()))


def save(session, path=SESSION):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(zlib.compress(json.dumps(session, sort_keys=True).encode()))


def click(session, label):
    """The session after clicking the link named label on the current page, and what the portal shows."""
    site, page = session["site"], session["page"]
    found = [link for link in site["links"][page] if link[0] == label]
    if not found:
        raise ValueError(f"there is no link {label!r} on {site['titles'][page]}")
    _, outcome, target = found[0]
    session = {**session, "clicks": [*session["clicks"], [page, label]]}
    if outcome == BROKEN:
        return session, f"The page could not be loaded (error 500). You are still on {site['titles'][page]}."
    return {**session, "page": target}, ""


def view(session):
    site, page = session["site"], session["page"]
    return "\n".join([f"Page: {site['titles'][page]}", "Links:"] + [f"  {link[0]}" for link in site["links"][page]])


def main(arguments):
    session = load()
    if arguments == ["look"]:
        print(view(session))
    elif len(arguments) == 2 and arguments[0] == "click":
        try:
            session, message = click(session, arguments[1])
        except ValueError as error:
            sys.exit(f"{error}\n\n{view(session)}")
        save(session)
        if message:
            print(message)
        print(view(session))
    else:
        sys.exit('usage: python portal.py look | python portal.py click "<link name>"')


if __name__ == "__main__":
    main(sys.argv[1:])
