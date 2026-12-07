"""Writes context-trimmer's session logs: a support bot's JSONL log per session, each message with its token count.

    python3 gen.py <repo root>

A message is (role, tokens, text) or for a tool call (role, tokens, tool name, arguments). Text is filled out to
about four characters per token, so each line's size agrees with its count.
"""

import json
import random
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "tasks/context-trimmer/use-cases/files"
rng = random.Random(7)

SYSTEM = ("You are Juniper, the support assistant for Fernway Outfitters, an outdoor gear shop. Be brief and friendly, "
          "and answer in the customer's language. Look up orders with the tools before answering any question about "
          "an order, and never guess a delivery date. Returns are free within 60 days for unworn items; boots and "
          "jackets can be exchanged for another size at no cost. Never promise a refund over $200: say a teammate "
          "will approve it. If the customer is upset, apologise once and move on to fixing the problem. Do not share "
          "another customer's details, and do not discuss prices of items that are not in stock.")
COMPLAINT = ("On October 14 I received order 77310, a two-burner camp stove and two fuel canisters. One canister was dented "
             "and the stove's left burner would not light. I wrote to your warehouse the same day and attached photos of "
             "the dent and of the burner. I was told someone would reply within two business days. Nobody did. I wrote "
             "again on October 21 and again on October 30. Each time I got the automatic reply and nothing else. I have "
             "now bought a replacement canister elsewhere so I could use the stove on a trip, and I would like to be "
             "refunded for the dented one. I would also like to know whether the burner is covered by the warranty or "
             "whether I need to send the whole stove back. I have been a customer for six years and this is the first "
             "time I have had to chase anyone. ")
COMPLAINT_2 = ("For reference, my first message to the warehouse said: Hello, my order 77310 arrived today. The second fuel "
               "canister has a deep dent near the valve and I do not feel safe using it. The stove's left burner clicks "
               "but never lights, even with a fresh canister from the box. Photos are attached. Please let me know how "
               "to return the canister and whether you can send a replacement burner or a new stove. Thank you. My second "
               "message, a week later, asked again for an answer and mentioned that I had a trip planned for the start of "
               "November. My third message asked for a phone number I could call, since email did not seem to work. ")


def count(text):
    """About four characters a token, plus the message's own overhead."""
    return len(text) // 4 + 4


def records(tool, tokens):
    rows, text = [], ""
    while len(text) < tokens * 4:
        rows.append({"sku": f"FW-{rng.randint(10000, 99999)}", "status": rng.choice(["shipped", "in transit", "delivered", "backordered"]),
                     "carrier": rng.choice(["UPS", "FedEx", "USPS"]), "eta": f"2026-11-{rng.randint(10, 28)}"})
        text = json.dumps({"tool": tool, "rows": rows})
    return text


def session(messages):
    lines, n, calls = [], 0, {}
    for message in messages:
        n += 1
        identifier = f"m{n:02d}"
        role = message[0]
        if role == "tool_call":
            body = {"name": message[2], "arguments": message[3]}
            calls[message[2]] = identifier
        elif role == "tool_result":
            body = {"answers": calls[message[2]], "content": records(message[2], message[1])}
        else:
            body = {"content": message[2]}
        tokens = count(json.dumps(body))
        lines.append(json.dumps({"id": identifier, "role": role, "tokens": tokens, **body}))
    return "\n".join(lines) + "\n"


def S(tokens, text=SYSTEM):
    return ("system", tokens, text)


def U(tokens, text):
    return ("user", tokens, text)


def A(tokens, text):
    return ("assistant", tokens, text)


def C(tokens, name, arguments):
    return ("tool_call", tokens, name, arguments)


def R(tokens, name):
    return ("tool_result", tokens, name)


LONG = [
    "I'm sorry the pole arrived broken. The Ridgeline 2 has a two-year warranty that covers the poles, so you won't pay anything for the replacement, and you don't need to send the broken pole back.",
    "I can ship the replacement pole set today. Standard shipping takes four to six business days, but courier delivery is free for warranty parts and usually arrives in two.",
    "Courier parcels from Reno go out at 3 pm Pacific, so if I book it in the next hour it leaves today and the courier's estimate is Friday before 8 pm. They'll text you a tracking link once it's scanned.",
    "While you wait, a strip of duct tape and a tent stake splinted along the break will hold the pole for a night or two if you need it. Please don't bend it back into shape, as the aluminium can snap.",
]

CASES = {
    # Over by a little: the first tool result alone brings it under the budget; the later ones stay.
    "001/session-0412.jsonl": (1500, [
        S(0), U(0, "Hi, where is my order 88213? It was supposed to come Friday."),
        C(0, "lookup_order", {"order": "88213"}), R(560, "lookup_order"),
        A(0, "Your order 88213 left our Reno warehouse on Tuesday and is with UPS."),
        U(0, "Can you check if the boots in it are the right size? I ordered 10."),
        C(0, "lookup_items", {"order": "88213"}), R(330, "lookup_items"),
        A(0, "The boots in the order are size 10 wide, and the trail jacket is a medium."),
        C(0, "lookup_tracking", {"carrier": "UPS", "order": "88213"}), R(300, "lookup_tracking"),
        A(0, "UPS shows it at the Sacramento depot, out for delivery tomorrow."),
        U(0, "Great. Also can I return the jacket if it doesn't fit?"),
    ]),
    # Every tool result goes and it is still over: then the oldest unprotected messages, an earlier question included.
    "002/session-0977.jsonl": (500, [
        S(0), U(0, "My tent arrived with a broken pole, order 90144. What can I do? I'm going camping this weekend and I really need it to work."),
        A(0, "Sorry about that! Let me pull up the order and the warranty terms."),
        C(0, "lookup_order", {"order": "90144"}), R(260, "lookup_order"),
        C(0, "warranty_terms", {"sku": "FW-41207"}), R(240, "warranty_terms"),
        A(0, LONG[0]), U(0, "OK good. Can it get here before Saturday?"),
        A(0, LONG[1]), U(0, "Courier please. When would it actually arrive?"),
        A(0, LONG[2]), A(0, LONG[3]),
        U(0, "Thanks, book the courier, same address as the order."),
    ]),
    # The protected messages alone exceed the budget: overflow.
    "003/session-1150.jsonl": (500, [
        S(0), U(0, "I need the invoice for order 77310, the one with the stove."),
        C(0, "lookup_invoice", {"order": "77310"}), R(300, "lookup_invoice"),
        A(0, "Here's the invoice for order 77310: the camp stove and two fuel canisters."),
        U(0, "Thanks. Also, here's the complaint I sent your warehouse last month, can you tell me if anyone ever "
             "replied to it? " + COMPLAINT + COMPLAINT_2),
    ]),
    # Two sessions under one budget: one exactly at it (nothing to do), one over.
    "004/logs/session-2001.jsonl": (1000, [
        S(0), U(0, "Do you still have the Alder fleece in large?"),
        C(0, "check_stock", {"sku": "FW-23310", "size": "L"}), R(633, "check_stock"),
        A(0, "Yes, we have 14 in large at the Reno warehouse."), U(0, "Perfect, thanks!"),
    ]),
    "004/logs/session-2002.jsonl": (1000, [
        S(0), U(0, "I want to exchange my boots for a half size up, order 66120."),
        C(0, "lookup_order", {"order": "66120"}), R(560, "lookup_order"),
        C(0, "check_stock", {"sku": "FW-55102", "size": "10.5"}), R(420, "check_stock"),
        A(0, "We have the 10.5 in stock. I can send an exchange label now."),
        U(0, "Do it, thanks."),
    ]),
    # A second system message (a handoff note) partway through: protected like the first.
    "005/session-3318.jsonl": (250, [
        S(0), U(0, "My refund for order 50981 hasn't shown up, it's been two weeks."),
        C(0, "lookup_refund", {"order": "50981"}), R(230, "lookup_refund"),
        A(0, "The refund of $240 is waiting for approval because it is over $200."),
        S(0, "Handoff note from Dana (human agent): refund for 50981 approved, tell the customer it posts in three to five business days."),
        A(0, "Good news, a teammate approved your refund. It will post in three to five business days."),
        U(0, "Thanks, and can you send me the receipt again?"),
        C(0, "send_receipt", {"order": "50981"}), R(160, "send_receipt"),
        A(0, "Sent! Check your inbox."),
        U(0, "Got it, thank you!"),
    ]),
}
EXACT = {"004/logs/session-2001.jsonl"}

for name, (budget, messages) in CASES.items():
    for seed in range(100000):
        rng.seed(f"{name}:{seed}")
        text = session(messages)
        total = sum(json.loads(line)["tokens"] for line in text.splitlines())
        if name not in EXACT or total == budget:
            break
    path = ROOT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(name, budget, total)
