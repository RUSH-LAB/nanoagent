"""Switches alaska-aam60-flight-policy's verifiers from offers held in words to the case's search_results.csv, and
rewrites the prompts to attach the export instead of listing the flights. Run from the repo root."""

import json
import re
from pathlib import Path

TASK = Path("tasks/alaska-aam60-flight-policy")
PROMPTS = {
    "001": "Hi! Could you help me book a flight for Megan Tran, one of our fisheries biologists here in Anchorage? "
           "She's going to the Pacific Salmon Commission panel meetings in Vancouver and flies down Wednesday January "
           "13. The opening session is at 6 that evening. The trip is paid from our federal salmon grant, and the "
           "agency, the deputy commissioner and the Governor's office have all signed off. What the booking tool "
           "found for the 13th is in search_results.csv. Which one should I buy?",
    "002": "Forwarding this from one of our hydrologists, can you tell me what I can book for her? All three approvals "
           "(agency, deputy commissioner and the Governor's office) came through last week. I've exported the "
           "flights for both days to search_results.csv.\n\n"
           "---------- Forwarded message ----------\nFrom: Rosa Etuk\nSubject: Seattle hearing flight\n\n"
           "Hi, I'm testifying at the Columbia River water rights hearing in Seattle at 12:30 pm on Thursday December "
           "10, so I need to be on the ground by noon. I'd like to fly down the evening before, Wednesday the 9th, on "
           "Alaska 98 at 5:30 pm. It gets in at 9:45 pm and it's only $229. If that's not allowed, book whatever "
           "is.\n\nThanks,\nRosa",
    "003": "One of our marine engineers, Tom Kashevaroff, is on the ferry overhaul assignment at the shipyard in "
           "Seattle from December 7 through February 12. The assignment was approved back in November by the agency, "
           "the deputy commissioner and the Governor's office. He wants to come home to Anchorage on his days off, "
           "flying up Friday January 8 and back down Monday the 11th, and his division director signed the "
           "authorization for this trip home on January 4. He was last home over the holidays, he flew up on December "
           "22. Being home those three nights saves about $880 in hotel, per diem and rental car. The round trips I "
           "found are in search_results.csv. Can I go ahead and book it?",
    "004": "Can I book Leilani Brooks's flight to Denver yet? She's with Labor Standards and Safety and is going to the "
           "Western States labor standards conference, flying out Monday February 22. The agency and the deputy "
           "commissioner both signed her travel authorization last week, but the Governor's office still has it. She "
           "asked for premium economy since it's a long day. Options for the 22nd are in search_results.csv.",
    "005": "need a flight for janet oyama, anc to seattle tuesday march 2 for the site visit, she has to be there by 4 "
           "pm. approvals are all in (agency, deputy commissioner, governor's office). search results attached. also "
           "there's a $90 alaska airlines e-certificate from her state trip that got cancelled in january. she has "
           "the number and says she'd rather save it for her own vacation. what do i book?",
}

for case, prompt in PROMPTS.items():
    body = {"prompt": prompt, "verifier": f"verifiers/verifier_{case}.py",
            "files": {"search_results.csv": f"use-cases/files/{case}/search_results.csv"}}
    (TASK / "use-cases" / f"{case}.json").write_text(json.dumps(body, indent=2, ensure_ascii=False) + "\n",
                                                    encoding="utf-8")
    path = TASK / "verifiers" / f"verifier_{case}.py"
    code = path.read_text(encoding="utf-8")
    code = re.sub(r"\n(UNITED|DELTA) = \[.*?\]\)?\]\n", "\n", code, flags=re.S)
    code = re.sub(r"OFFERS = \[\n.*?\n\]\n", f'OFFERS = search_results("{case}")\n', code, flags=re.S)
    code = code.replace("check_answer, offer, sign_off", "check_answer, search_results, sign_off")
    code = code.replace("certificate, check_answer, offer,", "certificate, check_answer, search_results,")
    code = re.sub(r"\nE(, P)? = Cabin\.ECONOMY(, Cabin\.PREMIUM_ECONOMY)?\n", "\n", code)
    path.write_text(code, encoding="utf-8")
