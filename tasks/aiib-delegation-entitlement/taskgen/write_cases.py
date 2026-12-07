"""Writes the five use-case JSON files. Run from the worktree."""

import json
from pathlib import Path

TASK = Path.cwd() / "tasks/aiib-delegation-entitlement"
EXPORTS = ("staff_directory.csv", "org_units.csv")
CASES = {
    "001": (
        "Hi! Infrastructure is sending four people to Jakarta for the mission on 15 March. Yuki asked for business, "
        "Priya Nair from Climate is joining us and asked for first, Kwame is happy in economy, and Sam, who's coming "
        "straight from his site visit in Ho Chi Minh City, asked for business. I've put the travel desk's quote in the "
        "folder along with the staff directory and org units exports from the HR portal. Can you work out what everyone "
        "is entitled to, what they'd pay for anything above that, and who needs to sign off on each trip?",
        "Quote - Jakarta mission 15 March.eml",
    ),
    "002": (
        "hi, I'm organising our Learning and Development course in Singapore next month and need to sort out the flights "
        "before the travel desk's hold runs out. Sophie Laurent and Aisha Bello from Finance are attending as participants. "
        "Diego and I are going too, him to teach and me to run the logistics, so we're both on mission. Sophie, Aisha and "
        "Diego all asked for business, I'm fine with economy. HR is paying for the whole thing. The travel desk's reply is "
        "in the folder with the staff directory and the units list. What cabin is each of us entitled to, does anyone have "
        "to pay extra, and who has to approve each trip?",
        "RE_ Singapore course flights.eml",
    ),
    "003": (
        "Bangkok mission for Climate and Environment, all three asked for business. Ana flies nonstop from Beijing, exactly "
        "4 hours in the air, economy 560 or business 1,780 dollars. Arjun Mehta from Infrastructure joins from Hanoi on a "
        "1h50 nonstop, 210 or 690. Jonas comes from Ulaanbaatar via Guangzhou, 3h30 and then 2h40 with a long layover in "
        "between, 640 or 2,050. No first class on any of them. Directory and units exports attached. What is each of them "
        "entitled to, what do they pay, and who signs off?",
        None,
    ),
    "004": (
        "Can you help me with this before I answer the travel desk? This is what Lin's office sent me:\n\n"
        "\"Hi Elena, for the green bond roadshow in Seoul, Lin Hao would like to fly first class. The hosts at the ministry "
        "have offered to cover first class for him, so it shouldn't cost the Bank anything. Thanks, Fatima\"\n\n"
        "The Finance Department is organising and paying for the roadshow. Besides Lin it's me (I asked for business), "
        "Hugo Lam and Chen Wei in economy, and Kenji Watanabe in business. Chen flies in from Shanghai, everyone else from "
        "Beijing. The quote, the staff directory and the units list are attached. What is everyone entitled to, what do they "
        "pay, and who approves each trip?",
        "Seoul roadshow - flight options.eml",
    ),
    "005": (
        "The quote for our Ulaanbaatar evaluation mission is attached, with the HR directory and units files. Hassan and "
        "Ingrid Johansson asked for business, so did Julia Santos, who flies in from Tokyo, and I asked for first if at all "
        "possible. CEIU is planning and paying for the mission. Can you tell me everyone's entitlement, what each person "
        "would pay out of pocket, and who approves each trip?",
        "Ulaanbaatar evaluation mission - quote.eml",
    ),
}

for case, (prompt, quote) in CASES.items():
    names = [*EXPORTS, *([quote] if quote else [])]
    data = {
        "prompt": prompt,
        "verifier": f"verifiers/verifier_{case}.py",
        "files": {name: f"use-cases/files/{case}/{name}" for name in names},
    }
    (TASK / f"use-cases/{case}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
