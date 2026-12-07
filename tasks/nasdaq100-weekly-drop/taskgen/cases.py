import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
moments = {"001": "2026-10-17 09:00", "002": "2026-11-27 14:00", "003": "2026-12-03 10:00", "004": "2026-01-20 08:00", "005": "2026-07-06 07:00"}
prompts = {
    "001": "Morning! It's Saturday, October 17, 2026, 9 am New York time, and I'm doing my weekly portfolio review. Which Nasdaq-100 stocks fell 5% or more over the past week, and by how much? Everything I pulled is in this folder: the member list I saved at the start of the month, the notices feed, the market calendar, the trade tape and its corrections.",
    "002": "Quick one before I head out: it's 2 pm New York time on Friday, November 27, 2026. Which Nasdaq-100 names are down at least 5% on the week, and how much is each down? The member list, the notices, the calendar, the trades and the trade corrections are all here.",
    "003": "Forwarding this from our risk desk: \"Please send back the Nasdaq-100 constituents that dropped 5% or more over the past week, with each one's change, as of 10:00 am Eastern on Thursday, December 3, 2026. The data snapshot we took at that time is attached: members, the notices feed, the trading calendar, the full trade tape and the trade corrections.\" Can you work it out for me?",
    "004": "It's 8 in the morning on Tuesday, January 20, 2026, New York time, and I want to know which Nasdaq-100 stocks lost 5% or more over the past week, and how much each lost. I dumped the member list, every notice published so far, the exchange calendar, the trade tape and the corrections file into this folder.",
    "005": "As of 7 am New York time on Monday, July 6, 2026, which Nasdaq-100 stocks are down 5% or more over the past week, and by how much? The files are in this folder.",
}
files = ["constituents.json", "notices.txt", "calendar.csv", "trades.csv", "trade_corrections.csv"]
for n, moment in moments.items():
    assert not any(c in prompts[n] for c in "{};|>=`")
    case = {"prompt": prompts[n], "verifier": f"verifiers/verifier_{n}.py", "files": {f: f"use-cases/files/{n}/{f}" for f in files}}
    (root / f"use-cases/{n}.json").write_text(json.dumps(case, indent=2) + "\n")
