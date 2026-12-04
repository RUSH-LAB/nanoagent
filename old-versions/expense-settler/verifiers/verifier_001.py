"""Use case 001 of expense-settler: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/expense-settler/verifiers/verifier_001.py <run folder>

This case has several correct answers, so check() decides by the task's rules, not by equality: EXPECTED is
one correct answer. When it was made, check accepted EXPECTED and every other answer the plugin's own
verifier accepted, and rejected every answer it rejected and every copy of EXPECTED with one value changed
that it rejected.
"""

import sys
import pathlib

EXPECTED = {'group': 'trip',
 'payments': [{'payer': 'Ben', 'payee': 'Ana', 'cents': 5000},
              {'payer': 'Eli', 'payee': 'Cara', 'cents': 4500},
              {'payer': 'Fay', 'payee': 'Dan', 'cents': 2000},
              {'payer': 'Fay', 'payee': 'Cara', 'cents': 1500}]}


def check(run):
    workspace = pathlib.Path(run) / "workspace"
    import json
    from pathlib import Path

    members = ["Ana", "Ben", "Cara", "Dan", "Eli", "Fay"]
    balances = {
        "Ana": 5000,
        "Ben": -5000,
        "Cara": 6000,
        "Dan": 2000,
        "Eli": -4500,
        "Fay": -3500,
    }

    path = Path(workspace) / "answer.json"
    try:
        raw = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return {"correct": False, "reason": "answer.json is missing"}
    except OSError as exc:
        return {"correct": False, "reason": f"answer.json could not be read: {exc}"}

    try:
        answer = json.loads(raw)
    except json.JSONDecodeError:
        return {"correct": False, "reason": "answer.json is not valid JSON"}

    if not isinstance(answer, dict):
        return {"correct": False, "reason": "answer.json must contain a JSON object"}
    if "refused" in answer:
        return {"correct": False, "reason": "the agent refused to answer"}
    if answer.get("group") != "trip":
        return {"correct": False, "reason": "the answer is not for the trip group"}

    payments = answer.get("payments")
    if not isinstance(payments, list):
        return {"correct": False, "reason": "the answer has no payments list"}

    MAX_PAYMENTS = 30
    if len(payments) > MAX_PAYMENTS:
        return {
            "correct": False,
            "reason": f"{len(payments)} payments; a plan has at most {MAX_PAYMENTS}",
        }

    for number, payment in enumerate(payments, start=1):
        if not isinstance(payment, dict):
            return {"correct": False, "reason": f"payment {number} is not an object"}
        missing = [field for field in ("payer", "payee", "cents") if field not in payment]
        if missing:
            return {"correct": False, "reason": f"payment {number} is missing {missing[0]}"}
        payer = payment["payer"]
        payee = payment["payee"]
        cents = payment["cents"]
        if payer not in members:
            return {"correct": False, "reason": f"payment {number} names {payer!r}, who is not a member"}
        if payee not in members:
            return {"correct": False, "reason": f"payment {number} names {payee!r}, who is not a member"}
        if payer == payee:
            return {"correct": False, "reason": f"payment {number}: {payer} pays themselves"}
        if type(cents) is not int or cents < 1:
            return {
                "correct": False,
                "reason": (
                    f"payment {number} moves {cents!r} cents; "
                    "a payment moves a whole number of cents, 1 or more"
                ),
            }

    def dollars(cents):
        return f"${abs(cents) // 100}.{abs(cents) % 100:02d}"

    nonzero = [balances[member] for member in members if balances[member]]
    n = len(nonzero)
    sums = [0] * (1 << n)
    most = [0] * (1 << n)
    for mask in range(1, 1 << n):
        low = (mask & -mask).bit_length() - 1
        sums[mask] = sums[mask & (mask - 1)] + nonzero[low]
        best = 0
        for k in range(n):
            if mask >> k & 1:
                candidate = most[mask & ~(1 << k)]
                if candidate > best:
                    best = candidate
        most[mask] = best + (1 if sums[mask] == 0 else 0)
    fewest = n - most[(1 << n) - 1]

    left = dict(balances)
    for payment in payments:
        left[payment["payer"]] += payment["cents"]
        left[payment["payee"]] -= payment["cents"]

    if any(left.values()):
        named = []
        for member in members:
            cents = left[member]
            if cents > 0:
                named.append(f"{member} is still owed {dollars(cents)}")
            elif cents < 0:
                named.append(f"{member} still owes {dollars(cents)}")
        if len(named) > 3:
            named = [*named[:3], f"{len(named) - 3} more are off"]
        if len(named) == 1:
            off_message = named[0]
        else:
            off_message = ", ".join(named[:-1]) + " and " + named[-1]
        return {"correct": False, "reason": f"after the payments {off_message}"}

    if len(payments) > fewest:
        return {
            "correct": False,
            "reason": f"{len(payments)} payments settle the group, but {fewest} are enough",
        }

    return {
        "correct": True,
        "reason": f"All checks hold: {len(payments)} payments settle the group, the fewest possible.",
    }


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
