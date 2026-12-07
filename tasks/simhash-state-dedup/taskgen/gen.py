"""Writes simhash-state-dedup's five cases: each a crawler's accessibility-tree snapshots (Playwright's aria snapshot
text) of a few real screens, every capture the screen plus noise lines (ad slots, clocks, session ids, badges), the
captures searched so that the threshold rule matters (a pair at exactly 6, a chain linked only through a middle
capture, a near-duplicate screen 7 apart, a chain of four, a near-duplicate within 6), then its use case and verifier.
Run from the repo root: python3 tasks/simhash-state-dedup/taskgen/gen.py"""

import hashlib
import itertools
import json
import sys
from pathlib import Path

TASK = Path("tasks/simhash-state-dedup")
sys.path.insert(0, str(TASK / "verifiers"))
from states import answer, groups, hamming, simhash  # noqa: E402


class Draws:
    """A deterministic stream of choices: SHA-256 of a seed and a counter."""

    def __init__(self, seed):
        self.seed, self.count = seed, 0

    def below(self, bound):
        digest = hashlib.sha256(f"simhash-dedup:{self.seed}:{self.count}".encode()).digest()
        self.count += 1
        return int.from_bytes(digest[:8], "big") % bound

    def pick(self, items):
        return items[self.below(len(items))]

    def shuffled(self, items):
        items = list(items)
        for index in range(len(items) - 1, 0, -1):
            other = self.below(index + 1)
            items[index], items[other] = items[other], items[index]
        return items


def node(line):
    """An aria-snapshot line as a Chrome accessibility-tree line: no bullet, StaticText for text."""
    indent = line[:len(line) - len(line.lstrip())]
    body = line.strip().removeprefix("- ").removesuffix(":")
    if body.startswith("text: "):
        body = f'StaticText "{body[6:].strip(chr(34))}"'
    return indent + body


def tree(text):
    return tuple(node(line) for line in text.strip("\n").splitlines())


SHOP_TOP = """- banner:
  - link "Fernhill Supply home"
  - search:
    - searchbox "Search Fernhill Supply"
    - button "Search"
  - link "Account"
  - link "Cart"
"""
SHOP_FOOT = """- contentinfo:
  - link "Shipping & returns"
  - link "Contact us"
  - link "Privacy policy"
  - text: © Fernhill Supply Co.
"""
CART = tree(SHOP_TOP + """- main:
  - heading "Your cart" [level=1]
  - list "Cart items":
    - listitem:
      - link "Waxed canvas tote, olive"
      - spinbutton "Quantity": "1"
      - text: $68.00
      - button "Remove Waxed canvas tote"
    - listitem:
      - link "Merino crew socks, 3 pack"
      - spinbutton "Quantity": "2"
      - text: $42.00
      - button "Remove Merino crew socks"
  - textbox "Promo code"
  - button "Apply"
  - text: "Subtotal: $110.00"
  - button "Check out"
  - link "Continue shopping"
""" + SHOP_FOOT)
SHIPPING = tree(SHOP_TOP + """- main:
  - navigation "Checkout steps":
    - text: 1 Shipping
    - text: 2 Payment
    - text: 3 Review
  - heading "Shipping address" [level=1]
  - textbox "Full name"
  - textbox "Street address"
  - textbox "Apartment, suite (optional)"
  - textbox "City"
  - combobox "State"
  - textbox "ZIP code"
  - textbox "Phone"
  - heading "Delivery method" [level=2]
  - radio "Standard, 5 to 7 business days, free" [checked]
  - radio "Express, 2 business days, $14.00"
  - button "Continue to payment"
  - link "Return to cart"
""" + SHOP_FOOT)
PAYMENT = tree(SHOP_TOP + """- main:
  - navigation "Checkout steps":
    - link "1 Shipping"
    - text: 2 Payment
    - text: 3 Review
  - heading "Payment" [level=1]
  - radio "Credit or debit card" [checked]
  - radio "PayPal"
  - textbox "Card number"
  - textbox "Expiration (MM/YY)"
  - textbox "Security code"
  - textbox "Name on card"
  - checkbox "Billing address same as shipping" [checked]
  - button "Review order"
  - link "Return to shipping"
""" + SHOP_FOOT)

ACCOUNT_TOP = """- banner:
  - link "Ledgerline"
  - navigation "Main":
    - link "Dashboard"
    - link "Invoices"
    - link "Clients"
    - link "Settings"
  - button "Account menu"
- navigation "Settings":
  - link "Profile"
  - link "Security"
  - link "Notifications"
  - link "Billing"
"""
PROFILE = tree(ACCOUNT_TOP + """- main:
  - heading "Profile" [level=1]
  - img "Profile photo"
  - button "Change photo"
  - textbox "First name": Maren
  - textbox "Last name": Okafor
  - textbox "Email": maren@okafor-design.com
  - button "Verify email"
  - combobox "Time zone": (UTC-05:00) Eastern Time
  - combobox "Language": English (US)
  - button "Save changes"
""")
PROFILE_VERIFIED = tuple('  StaticText "Email verified"' if line == '  button "Verify email"' else line for line in PROFILE)
SECURITY = tree(ACCOUNT_TOP + """- main:
  - heading "Security" [level=1]
  - heading "Password" [level=2]
  - text: Last changed 3 months ago
  - button "Change password"
  - heading "Two-step verification" [level=2]
  - switch "Two-step verification" [checked]
  - text: Codes are sent by authenticator app
  - button "Show recovery codes"
  - heading "Signed-in devices" [level=2]
  - table "Devices":
    - row "MacBook Pro, Chrome, this device"
    - row "iPhone 15, Ledgerline app"
    - row "Windows PC, Edge"
  - button "Sign out of all other devices"
""")

STORE_TOP = """- banner:
  - link "Kettle & Crumb"
  - navigation "Shop":
    - link "Coffee"
    - link "Tea"
    - link "Brewing gear"
    - link "Gifts"
  - searchbox "Search"
  - link "Wishlist"
  - link "Bag"
"""
RESULTS = tree(STORE_TOP + """- main:
  - heading "Results for “pour over”" [level=1]
  - text: 24 products
  - combobox "Sort by": Featured
  - group "Filter":
    - checkbox "In stock only"
    - checkbox "Under $50"
  - list "Products":
    - listitem: link "Ceramic pour-over dripper, white" $32.00
    - listitem: link "Glass carafe, 600 ml" $28.00
    - listitem: link "Gooseneck kettle, matte black" $79.00
    - listitem: link "Paper filters, size 02, 100 count" $8.50
    - listitem: link "Hand grinder, steel burr" $64.00
  - navigation "Pagination":
    - link "Page 2"
    - link "Next"
""")
PRODUCT = tree(STORE_TOP + """- main:
  - navigation "Breadcrumb":
    - link "Brewing gear"
    - text: Gooseneck kettle, matte black
  - img "Gooseneck kettle, matte black, side view"
  - heading "Gooseneck kettle, matte black" [level=1]
  - text: $79.00
  - text: Rated 4.7 out of 5, 312 reviews
  - radiogroup "Finish":
    - radio "Matte black" [checked]
    - radio "Brushed steel"
  - spinbutton "Quantity": "1"
  - button "Add to bag"
  - button "Add to wishlist"
  - heading "Details" [level=2]
  - text: Stovetop and induction safe, 1 litre, built-in thermometer
""")
WISHLIST = tree(STORE_TOP + """- main:
  - heading "Your wishlist" [level=1]
  - text: 3 items
  - list:
    - listitem:
      - link "Single-origin Ethiopia Guji, 250 g"
      - text: $19.00
      - button "Move to bag"
    - listitem:
      - link "Cast iron teapot, 0.8 l"
      - text: $54.00
      - button "Move to bag"
    - listitem:
      - link "Bamboo tea tray"
      - text: Out of stock
      - button "Notify me"
  - button "Share wishlist"
""")

HELP_TOP = """- banner:
  - link "Brightpath Internet Help Center"
  - searchbox "Search help articles"
  - link "Sign in"
"""
ARTICLE = tree(HELP_TOP + """- main:
  - navigation "Breadcrumb":
    - link "Help Center"
    - link "Wi-Fi & equipment"
  - heading "Restart your modem and router" [level=1]
  - text: Updated for the BP-500 gateway
  - list:
    - listitem: Unplug the power cord from the back of the gateway.
    - listitem: Wait 30 seconds.
    - listitem: Plug it back in and wait for the light to turn solid white.
    - listitem: Reconnect your devices to your Wi-Fi network.
  - heading "Still not working?" [level=2]
  - link "Run a line check"
  - link "Contact support"
  - group "Was this article helpful?":
    - button "Yes"
    - button "No"
""")
CONTACT = tree(HELP_TOP + """- main:
  - heading "Contact support" [level=1]
  - combobox "What do you need help with?": Internet connection
  - textbox "Account number"
  - textbox "Describe the problem"
  - radiogroup "How should we reach you?":
    - radio "Call me" [checked]
    - radio "Chat"
    - radio "Email"
  - textbox "Phone number"
  - button "Submit request"
  - text: Average wait for a call back is under 10 minutes
""")

ADMIN_NAV = """- navigation "Sidebar":
  - link "Overview"
  - link "Orders"
  - link "Products"
  - link "Customers"
  - link "Reports"
  - link "Settings"
"""
OVERVIEW = tree("""- banner:
  - link "Tidewater Goods admin"
  - searchbox "Search orders, products, customers"
  - button "Notifications"
  - button "Store menu"
""" + ADMIN_NAV + """- main:
  - heading "Overview" [level=1]
  - combobox "Date range": Last 7 days
  - region "Total sales":
    - text: $18,420.55
    - text: up 12% from the previous 7 days
  - region "Orders":
    - text: "214"
  - region "Conversion rate":
    - text: 2.9%
  - heading "Top products" [level=2]
  - table:
    - row "Linen napkins, set of 4, 61 sold"
    - row "Stoneware mug, slate, 48 sold"
    - row "Beeswax candle, 37 sold"
  - link "View all reports"
""")
OVERVIEW_ANALYTICS = tuple('  link "Analytics"' if line == '  link "Reports"' else line for line in OVERVIEW)
ORDERS = tree("""- banner:
  - link "Tidewater Goods admin"
  - searchbox "Search orders, products, customers"
  - button "Notifications"
  - button "Store menu"
""" + ADMIN_NAV + """- main:
  - heading "Orders" [level=1]
  - button "Export"
  - button "Create order"
  - tablist:
    - tab "All" [selected]
    - tab "Unfulfilled"
    - tab "Unpaid"
    - tab "Open"
  - table "Orders":
    - row "#4471 Priya Natarajan, paid, unfulfilled, $86.00"
    - row "#4470 Glen Abernathy, paid, fulfilled, $142.50"
    - row "#4469 Sofia Reyes, pending, unfulfilled, $39.00"
    - row "#4468 Theo Lindqvist, paid, fulfilled, $64.25"
""")
CUSTOMERS = tree("""- banner:
  - link "Tidewater Goods admin"
  - searchbox "Search orders, products, customers"
  - button "Notifications"
  - button "Store menu"
""" + ADMIN_NAV + """- main:
  - heading "Customers" [level=1]
  - button "Add customer"
  - textbox "Filter customers"
  - table "Customers":
    - row "Priya Natarajan, Portland OR, 6 orders, $512.00 spent"
    - row "Glen Abernathy, Bend OR, 2 orders, $203.50 spent"
    - row "Sofia Reyes, Tacoma WA, 1 order, $39.00 spent"
  - link "Customer segments"
""")


def noise(draws):
    """One to three lines that change from capture to capture of the same screen."""
    kinds = (
        lambda: f'  iframe "Advertisement" src=https://ads.adpoint.net/serve?slot={draws.below(90000) + 10000}',
        lambda: f'  status "Last updated {draws.below(12) + 1}:{draws.below(60):02d} {draws.pick(("AM", "PM"))}"',
        lambda: f'  link "Live chat" url=/chat?sid={draws.below(16 ** 10):010x}',
        lambda: f'  status "{draws.below(9) + 1} new"',
        lambda: f'  StaticText "Offer ends in {draws.below(24):02d}:{draws.below(60):02d}:{draws.below(60):02d}"',
    )
    return [draws.pick(kinds)() for _ in range(1 + draws.below(3))]


def pool(base, seed, size=80):
    """(lines, fingerprint) of captures of one screen: its lines with noise lines inserted at random places."""
    draws = Draws(seed)
    found = []
    for _ in range(size):
        lines = list(base)
        for line in noise(draws):  # a child of a top-level region: before a line indented two spaces
            places = [i for i, text in enumerate(lines) if i and text.startswith("  ") and not text.startswith("   ")]
            lines.insert(draws.pick(places), line)
        found.append((tuple(lines), simhash(lines)))
    return found


def pick(captures, size, ok):
    for chosen in itertools.combinations(captures, size):
        if ok([fingerprint for _, fingerprint in chosen]):
            return [lines for lines, _ in chosen]
    raise ValueError("no such captures")


def close(prints):
    return all(hamming(a, b) <= 6 for a, b in itertools.combinations(prints, 2))


def d(prints, i, j):
    return hamming(prints[i], prints[j])


def build(case):
    """[(state label, lines)] for a case."""
    if case == "001":  # a pair at exactly 6 is linked
        return ([("P", x) for x in pick(pool(CART, 1), 2, lambda f: hamming(*f) == 6)]
                + [("Q", x) for x in pick(pool(SHIPPING, 2), 2, close)] + [("R", pool(PAYMENT, 3)[0][0])])
    if case == "002":  # a chain: the two ends are 7 or more apart, linked through the middle
        return ([("P", x) for x in pick(pool(RESULTS, 4), 3, lambda f: d(f, 0, 1) <= 6 and d(f, 1, 2) <= 6 and d(f, 0, 2) >= 7)]
                + [("Q", x) for x in pick(pool(PRODUCT, 5), 3, close)] + [("R", x) for x in pick(pool(WISHLIST, 6), 2, close)])
    if case == "003":  # a near-duplicate screen whose captures are all 7 or more away
        caps = pool(PROFILE, 7, 40) + pool(PROFILE_VERIFIED, 8, 40)
        first, second = {c for _, c in caps[:40]}, {c for _, c in caps[40:]}
        chosen = pick(caps, 4, lambda f: close(f[:2]) and close(f[2:])
                      and min(hamming(a, b) for a in f[:2] for b in f[2:]) == 7
                      and set(f[:2]) <= first and set(f[2:]) <= second)
        return [("P", chosen[0]), ("P", chosen[1]), ("P'", chosen[2]), ("P'", chosen[3]), ("S", pool(SECURITY, 9)[0][0])]
    if case == "004":  # a chain of four captures, only neighbours linked
        def ok(f):  # the links form a path: three of them, every capture on at most two, all connected
            links = [(i, j) for i, j in itertools.combinations(range(4), 2) if d(f, i, j) <= 6]
            degree = [sum(k in link for link in links) for k in range(4)]
            return len(links) == 3 and max(degree) == 2 and min(degree) == 1 and len(groups(dict(enumerate(f)))) == 1

        return [("P", x) for x in pick(pool(ARTICLE, 10), 4, ok)] + [("Q", x) for x in pick(pool(CONTACT, 11), 2, close)]
    if case == "005":  # a near-duplicate screen (one menu entry renamed) within 6 of the first: the rule links them
        a, b = pool(OVERVIEW, 12, 30), pool(OVERVIEW_ANALYTICS, 13, 30)
        for x, y in itertools.product(itertools.combinations(a, 2), itertools.combinations(b, 2)):
            prints = [x[0][1], x[1][1], y[0][1], y[1][1]]
            if close(prints[:2]) and close(prints[2:]) and hamming(prints[0], prints[2]) <= 6 \
                    and max(hamming(u, v) for u in prints[:2] for v in prints[2:]) >= 7:
                return ([("P", x[0][0]), ("P", x[1][0]), ("P'", y[0][0]), ("P'", y[1][0]), ("Q", pool(ORDERS, 14)[0][0])]
                        + [("R", z) for z in pick(pool(CUSTOMERS, 15), 2, close)])
        raise ValueError("no near-duplicate pair")
    raise ValueError(case)


PROMPTS = {
    "001": "The crawler captured these snapshots of the checkout flow, one accessibility tree each. Some are the same "
           "screen with a different ad or clock. Can you group them into page states with our SimHash rule?",
    "002": "I need the distinct page states among the attached snapshots from the Kettle & Crumb crawl. Dedupe them "
           "the usual way.",
    "003": "Here are snapshots of the account settings area from last night's run. How many distinct page states are "
           "there, and which snapshots belong to each?",
    "004": "Our state graph for the help center has too many nodes again. Please group the attached captures into "
           "page states so I can merge them.",
    "005": "Two of these admin snapshots look like different pages to me (one has a renamed menu entry), but run the "
           "dedup properly and tell me which page states we end up with.",
}
# The intended states per case: P and P' are one state only in 005 (the rule links them there).
MERGED = {"005": {"P'": "P"}}
WHAT = {"001": "a pair of captures exactly 6 apart is linked.",
        "002": "two captures 7 or more apart are linked through a third.",
        "003": "a near-duplicate page state whose captures are all 7 or more away stays apart.",
        "004": "a chain of four captures, only neighbours within 6.",
        "005": "a near-duplicate page state within 6 of the first is linked into one state."}
VERIFIER = '''"""Use case {case} of simhash-state-dedup: {what}"""

from states import answer, check_answer

EXPECTED = answer("{case}")  # from the case's snapshots/ files


def check(run):
    return check_answer(run, EXPECTED)
'''

for case in PROMPTS:
    captures = build(case)
    order = Draws(int(case)).shuffled(captures)
    folder = TASK / "use-cases" / "files" / case / "snapshots"
    for old in folder.glob("*.txt"):
        old.unlink()
    folder.mkdir(parents=True, exist_ok=True)
    files, labels = {}, {}
    for index, (label, lines) in enumerate(order, 1):
        name = f"cap-{index:03d}"
        (folder / f"{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        files[f"snapshots/{name}.txt"] = f"use-cases/files/{case}/snapshots/{name}.txt"
        labels[name] = MERGED.get(case, {}).get(label, label)
    body = {"prompt": PROMPTS[case], "verifier": f"verifiers/verifier_{case}.py", "files": files}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (TASK / "verifiers" / f"verifier_{case}.py").write_text(VERIFIER.format(case=case, what=WHAT[case]), encoding="utf-8")
    intended = {}
    for name in sorted(labels):
        intended.setdefault(labels[name], []).append(name)
    want = sorted(", ".join(names) for names in intended.values())
    print(case, answer(case), {name: labels[name] for name in sorted(labels)})
    assert answer(case) == want, (case, answer(case), want)
