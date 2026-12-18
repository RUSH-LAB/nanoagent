"""The store's help center: `python helpcenter.py search <words>` lists the articles that match, and
`python helpcenter.py article <slug>` shows one article in full, as Markdown."""

import re
import sys

from desk import load

WINDOW = (
    "This article covers returns and refunds for items in this category. Our general Refund policy (article: refunds) "
    "applies as well, and explains how return windows are counted and how fees are worked out.\n\n"
    "## Return window\n\nYou can ask for a refund on items in this category within **{window} days** of delivery.\n\n"
    "## Restocking fee\n\nA restocking fee of **{fee}%** of each item's price is taken off the refund.\n\n"
    "## Final sale\n\nItems in this category are not final sale."
)
FINAL = (
    "This article covers returns and refunds for items in this category. Our general Refund policy (article: refunds) "
    "applies as well.\n\n"
    "## Final sale\n\nItems in this category are **final sale**: they can't be returned or refunded, except for "
    "deliveries damaged in transit, as our Refund policy explains."
)


def body(article):
    """The article's text: a category's refund article is written from its policy fields."""
    if "text" in article:
        return article["text"]
    text = FINAL if article["final_sale"] else WINDOW.format(window=article["window_days"], fee=article["fee_percent"])
    return text + (f"\n\n## Good to know\n\n{article['note']}" if article.get("note") else "")


def page(store, article):
    return (
        f"{store['name']} Help Center › {article['section']} › {article['title']}\n\n"
        f"> **Need more help?** {store['help_box']}\n\n"
        f"# {article['title']}\n\n_Updated {article['updated']}_\n\n{body(article)}\n\n"
        f"---\n\n{store['help_footer']}"
    )


def search(articles, words):
    wanted = {word.lower() for word in re.findall(r"\w+", " ".join(words))}
    scored = []
    for article in articles:
        found = set(re.findall(r"\w+", f"{article['slug']} {article['title']} {body(article)}".lower()))
        if hits := len(wanted & found):
            scored.append((-hits, article["slug"], article))
    if not scored:
        return "No articles match."
    return "\n".join(
        f"{article['slug']}  {article['title']}\n    {body(article).split(chr(10))[0][:110]}" for _, _, article in sorted(scored, key=lambda row: row[:2])
    )


def main(arguments):
    data = load()
    if len(arguments) >= 2 and arguments[0] == "search":
        print(search(data["articles"], arguments[1:]))
    elif len(arguments) == 2 and arguments[0] == "article":
        found = [article for article in data["articles"] if article["slug"] == arguments[1]]
        if not found:
            sys.exit(f"There is no article {arguments[1]}. Try: python helpcenter.py search <words>")
        print(page(data["store"], found[0]))
    else:
        sys.exit("usage: python helpcenter.py search <words> | python helpcenter.py article <slug>")


if __name__ == "__main__":
    main(sys.argv[1:])
