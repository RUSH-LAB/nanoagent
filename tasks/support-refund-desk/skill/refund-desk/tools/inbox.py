"""The store's support inbox: `python inbox.py list` shows every thread, newest activity first, and
`python inbox.py read <thread id>` shows every message of one thread, oldest first."""

import sys
from datetime import datetime

from desk import load


def shown(stamp, form):
    return datetime.fromisoformat(stamp).strftime(form)


def listing(threads):
    rows = sorted(threads, key=lambda thread: thread["messages"][-1]["date"], reverse=True)
    width = max(len(thread["customer"]["email"]) for thread in threads) + 2
    return "\n".join(
        f"{thread['id']:<8}{thread['tag']:<10}{thread['customer']['email']:<{width}}{thread['subject'][:40]:<42}"
        f"{len(thread['messages'])} message{'s' if len(thread['messages']) > 1 else ''}  "
        f"{shown(thread['messages'][-1]['date'], '%Y-%m-%d %H:%M')}"
        for thread in rows
    )


def reading(thread):
    count, parts = len(thread["messages"]), []
    for number, message in enumerate(thread["messages"], start=1):
        parts.append(
            f"==== Message {number} of {count} ====\n"
            f"From: {message['from']}\nTo: {message['to']}\n"
            f"Date: {shown(message['date'], '%a, %-d %b %Y %H:%M %z')}\nSubject: {message['subject']}\n\n{message['body']}\n"
        )
    return "\n".join(parts)


def main(arguments):
    threads = load()["threads"]
    if arguments == ["list"]:
        print(listing(threads))
    elif len(arguments) == 2 and arguments[0] == "read":
        found = [thread for thread in threads if thread["id"].lower() == arguments[1].lower()]
        if not found:
            sys.exit(f"There is no thread {arguments[1]} in the inbox.")
        print(reading(found[0]))
    else:
        sys.exit("usage: python inbox.py list | python inbox.py read <thread id>")


if __name__ == "__main__":
    main(sys.argv[1:])
