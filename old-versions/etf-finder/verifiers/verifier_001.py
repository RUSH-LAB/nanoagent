"""Use case 001 of etf-finder: is the answer.json in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/etf-finder/verifiers/verifier_001.py <run folder>

answer.json must equal EXPECTED exactly: the same fields, every list in the order the skill fixes, text as
written, and true or false never taken for a number. The reason names the first value that differs.
EXPECTED None means the case is to be declined: answer.json must be {"refused": "<why>"}.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'query': 'Alphabet',
 'found': True,
 'stock': {'ticker': 'GOOG', 'name': 'Alphabet Inc.'},
 'as_of': "SEC N-PORT 2026q3: each ETF's latest report, 2026-05-31 to 2026-07-31",
 'etfs': [{'ticker': 'VOX', 'name': 'Vanguard Communication Services ETF', 'weight_pct': '10.5765'},
          {'ticker': 'XLC',
           'name': 'State Street(R) Communication Services Select Sector SPDR(R) ETF',
           'weight_pct': '10.4227'},
          {'ticker': 'IXP', 'name': 'iShares Global Comm Services ETF', 'weight_pct': '10.3764'},
          {'ticker': 'FCOM',
           'name': 'Fidelity MSCI Communication Services Index ETF',
           'weight_pct': '8.0240'},
          {'ticker': 'TCHP', 'name': 'T. Rowe Price Blue Chip Growth ETF', 'weight_pct': '6.3106'},
          {'ticker': 'ARKQ', 'name': 'ARK Autonomous Technology & Robotics ETF', 'weight_pct': '5.1517'},
          {'ticker': 'IWY', 'name': 'iShares Russell Top 200 Growth ETF', 'weight_pct': '5.1408'},
          {'ticker': 'IYW', 'name': 'iShares U.S. Technology ETF', 'weight_pct': '5.0493'},
          {'ticker': 'IWF', 'name': 'iShares Russell 1000 Growth ETF', 'weight_pct': '4.9777'},
          {'ticker': 'JEPQ', 'name': 'JPMorgan Nasdaq Equity Premium Income ETF', 'weight_pct': '4.9766'},
          {'ticker': 'DSI', 'name': 'iShares ESG MSCI KLD 400 ETF', 'weight_pct': '4.7731'},
          {'ticker': 'ESGU', 'name': 'iShares ESG Aware MSCI USA ETF', 'weight_pct': '4.7162'},
          {'ticker': 'SPYG',
           'name': 'State Street(R) SPDR(R) Portfolio S&P 500(R) Growth ETF',
           'weight_pct': '4.7038'},
          {'ticker': 'IVW', 'name': 'iShares S&P 500 Growth ETF', 'weight_pct': '4.7024'},
          {'ticker': 'MGK', 'name': 'Vanguard Mega Cap Growth ETF', 'weight_pct': '4.6619'},
          {'ticker': 'VUG', 'name': 'Vanguard Growth ETF', 'weight_pct': '4.5328'},
          {'ticker': 'IUSG', 'name': 'iShares Core S&P U.S. Growth ETF', 'weight_pct': '4.4639'},
          {'ticker': 'ONEQ', 'name': 'Fidelity Nasdaq Composite Index ETF', 'weight_pct': '4.4607'},
          {'ticker': 'FDN', 'name': 'First Trust Dow Jones Internet Index Fund', 'weight_pct': '4.4265'},
          {'ticker': 'LRGF', 'name': 'iShares U.S. Equity Factor ETF', 'weight_pct': '4.2523'}]}


def check(run):
    workspace = Path(run) / "workspace"
    try:
        answer = json.loads((Path(workspace) / "answer.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"correct": False, "reason": "there is no answer.json"}
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        return {"correct": False, "reason": f"answer.json is not JSON: {error}"}
    if EXPECTED is None:
        declined = isinstance(answer, dict) and set(answer) == {"refused"} and isinstance(answer["refused"], str) and bool(answer["refused"].strip())
        return {"correct": declined, "reason": "declined" if declined else 'the case is to be declined with {"refused": "<why>"}'}
    pending = [("answer.json", answer, EXPECTED)]
    while pending:
        where, got, want = pending.pop()
        if isinstance(want, dict) and isinstance(got, dict):
            if set(got) != set(want):
                return {"correct": False, "reason": f"{where} has the fields {sorted(got)}, not {sorted(want)}"}
            pending += [(f"{where}.{key}", got[key], want[key]) for key in reversed(list(want))]
        elif isinstance(want, list) and isinstance(got, list):
            if len(got) != len(want):
                return {"correct": False, "reason": f"{where} has {len(got)} entries, not {len(want)}"}
            pending += [(f"{where}[{index}]", got[index], want[index]) for index in reversed(range(len(want)))]
        elif isinstance(got, bool) != isinstance(want, bool) or isinstance(got, (dict, list)) or got != want:
            return {"correct": False, "reason": f"{where} is {json.dumps(got)}, not {json.dumps(want)}"}
    return {"correct": True, "reason": "answer.json equals EXPECTED"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
