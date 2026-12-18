"""The review aggregator, read-only, driven from the command line. Run it from the folder that holds .reviews/:

    python reviews.py products                     the candidate products: id, name, brand
    python reviews.py product <id>                 its variants, current model year and the retailers that carry it
    python reviews.py reviews <id> [--variant <name>] [--retailer <name>] [--page <n>]
                                                   one page of up to 10 review cards, newest first, of one variant
                                                   (the first if none is named), at every retailer or the one named"""

import json
import sys
import zlib
from pathlib import Path

DATA = Path(".reviews/catalog.bin")
PAGE_SIZE = 10
USAGE = "usage: python reviews.py products | product <id> | reviews <id> [--variant <name>] [--retailer <name>] [--page <n>]"


def load(path=DATA):
    """The aggregator's records: {"products": [{"id", "name", "brand", "model_year", "variants", "retailers"}],
    "reviews": [{"id", "product", "retailer", "reviewer", "reviewer_id", "stars", "date", "edited" (a date or None),
    "verified", "incentive" (a label or None), "model_year", "variant", "pooled" (shown on every variant's page, or on
    its own variant's only), "original" ([retailer, review id] of the review a syndicated copy copies, or None),
    "title", "text", "response" (the seller's, or None), "helpful"}]}."""
    return json.loads(zlib.decompress(Path(path).read_bytes()))


def product_of(data, product_id):
    for product in data["products"]:
        if product["id"].lower() == product_id.lower():
            return product
    raise ValueError(f"no product {product_id!r}; the products are {', '.join(p['id'] for p in data['products'])}")


def named(names, given, kind, product):
    for name in names:
        if name.lower() == given.lower():
            return name
    raise ValueError(f"{product['id']} has no {kind} {given!r}; its {kind}s are {', '.join(names)}")


def cards(data, product, variant, retailer):
    """The listing's reviews, newest first: those shared by every variant and those of this variant only."""
    shown = [r for r in data["reviews"] if r["product"] == product["id"] and (r["pooled"] or r["variant"] == variant)
             and (retailer is None or r["retailer"] == retailer)]
    return sorted(shown, key=lambda r: (r["date"], r["id"]), reverse=True)


def summary(listed):
    count = len(listed)
    average = sum(r["stars"] for r in listed) / count if count else 0
    lines = [f"Customer rating: {average:.1f} out of 5 ({count} review{'' if count == 1 else 's'})"]
    for stars in range(5, 0, -1):
        many = sum(r["stars"] == stars for r in listed)
        share = round(100 * many / count) if count else 0
        label = f"{stars} star{'' if stars == 1 else 's'}"
        lines.append(f"  {label:<7}  {'#' * (share // 5):<20} {share:>3}%  ({many})")
    return lines


def card(review, product):
    badges = (["Verified purchase"] if review["verified"] else []) + ([review["incentive"]] if review["incentive"] else [])
    lines = [
        "-" * 72,
        f"Review {review['id']} | {review['reviewer']} (reviewer {review['reviewer_id']}) | {review['stars']} out of 5 stars | {review['date']}",
        *([" | ".join(badges)] if badges else []),
        f"Model: {review['model_year']} | Variant: {review['variant']} | Sold by {review['retailer']}",
        *([f"Originally posted on {review['original'][0]} as review {review['original'][1]}"] if review["original"] else []),
        *([f"Edited {review['edited']}"] if review["edited"] else []),
        f'"{review["title"]}"',
        review["text"],
        *([f"Response from {product['brand']}: {review['response']}"] if review["response"] else []),
        f"Helpful ({review['helpful']}) | Report",
    ]
    return lines


def listing(data, product_id, variant=None, retailer=None, page=1):
    product = product_of(data, product_id)
    variant = product["variants"][0] if variant is None else named(product["variants"], variant, "variant", product)
    retailer = None if retailer is None else named(product["retailers"], retailer, "retailer", product)
    listed = cards(data, product, variant, retailer)
    pages = max(1, -(-len(listed) // PAGE_SIZE))
    if not 1 <= page <= pages:
        raise ValueError(f"there is no page {page}: this listing has {pages} page{'' if pages == 1 else 's'}")
    head = [f"{product['name']} by {product['brand']} ({product['id']}), variant {variant}, at {retailer or 'all retailers'}", *summary(listed),
            f"Page {page} of {pages}"]
    body = [line for review in listed[(page - 1) * PAGE_SIZE:page * PAGE_SIZE] for line in card(review, product)]
    return "\n".join(head + body)


def details(data, product_id):
    product = product_of(data, product_id)
    return "\n".join([f"{product['id']}: {product['name']} by {product['brand']}",
                      f"Current model year: {product['model_year']}",
                      f"Variants: {', '.join(product['variants'])} (the first is shown when none is named)",
                      f"Sold by: {', '.join(product['retailers'])}"])


def options(arguments):
    """--variant, --retailer and --page from the arguments after the product id."""
    given = {}
    if len(arguments) % 2:
        raise ValueError(USAGE)
    for flag, value in zip(arguments[::2], arguments[1::2]):
        if flag not in ("--variant", "--retailer", "--page") or flag in given:
            raise ValueError(USAGE)
        given[flag] = value
    if "--page" in given and not given["--page"].isdigit():
        raise ValueError("--page takes a page number")
    return given.get("--variant"), given.get("--retailer"), int(given.get("--page", 1))


def main(arguments):
    data = load()
    try:
        if arguments == ["products"]:
            print("\n".join(f"{p['id']}  {p['name']}  ({p['brand']})" for p in data["products"]))
        elif len(arguments) == 2 and arguments[0] == "product":
            print(details(data, arguments[1]))
        elif len(arguments) >= 2 and arguments[0] == "reviews":
            print(listing(data, arguments[1], *options(arguments[2:])))
        else:
            raise ValueError(USAGE)
    except ValueError as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main(sys.argv[1:])
