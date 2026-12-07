"""Writes the five use cases of alaska-aam60-flight-policy. Run from the repo root."""

import json
from pathlib import Path

CASES = Path("tasks/alaska-aam60-flight-policy/use-cases")
PROMPTS = {
    "001": "Hi! Could you help me book a flight for Megan Tran, one of our fisheries biologists here in Anchorage? "
           "She's going to the Pacific Salmon Commission panel meetings in Vancouver and flies down Wednesday January "
           "13. The opening session is at 6 that evening. The trip is paid from our federal salmon grant, and the "
           "agency, the deputy commissioner and the Governor's office have all signed off.\n\n"
           "Here's what I found for the 13th, all nonrefundable economy fares. Air Canada 576 nonstop, leaves 10:05 am "
           "and gets in at 2:05 pm, $232. Alaska 94 to Seattle at 6:00 am, landing 10:15, then Alaska 2310 at 11:30 "
           "into Vancouver at 12:15, $259. Delta 1210 to Seattle at 8:40 am, landing 12:55, then Delta 4890 at 2:20 pm "
           "into Vancouver at 3:05, $244, but it shows sold out. Alaska 88 to Seattle at 1:00 pm, landing 5:15, then "
           "Alaska 2312 at 7:05 pm into Vancouver at 7:50, $236.\n\nWhich one should I buy?",
    "002": "Forwarding this from one of our hydrologists, can you tell me what I can book for her? All three approvals "
           "(agency, deputy commissioner and the Governor's office) came through last week.\n\n"
           "---------- Forwarded message ----------\nFrom: Rosa Etuk\nSubject: Seattle hearing flight\n\n"
           "Hi, I'm testifying at the Columbia River water rights hearing in Seattle at 12:30 pm on Thursday December "
           "10, so I need to be on the ground by noon. I'd like to fly down the evening before, Wednesday the 9th, on "
           "Alaska 98 at 5:30 pm. It gets in at 9:45 pm and it's only $229. If that's not allowed, book whatever is. "
           "The other flights I saw on the 10th are Alaska 72 at 6:15 am arriving 10:30 for $345, Alaska 106 at 7:00 "
           "am arriving 11:15 for $312, and Delta 2911 at 9:30 am arriving 1:45 pm for $246. All Anchorage to Seattle "
           "nonstops, economy, nonrefundable.\n\nThanks,\nRosa",
    "003": "One of our marine engineers, Tom Kashevaroff, is on the ferry overhaul assignment at the shipyard in "
           "Seattle from December 7 through February 12. The assignment was approved back in November by the agency, "
           "the deputy commissioner and the Governor's office. He wants to come home to Anchorage on his days off, "
           "flying up Friday January 8 and back down Monday the 11th, and his division director signed the "
           "authorization for this trip home on January 4. He was last home over the holidays, he flew up on December "
           "22. Being home those three nights saves about $880 in hotel, per diem and rental car.\n\n"
           "Round trips I found, all economy: Delta 1517 leaving Seattle at 6:05 pm and landing in Anchorage at 8:20 "
           "pm, back on Delta 1690 leaving Anchorage at 6:30 am Monday and landing in Seattle at 10:45 am, $372 "
           "nonrefundable or $612 refundable. Alaska 87 leaving Seattle at 4:00 pm and landing at 6:15 pm, back on "
           "Alaska 84 at 7:15 am Monday landing at 11:30 am, $398 nonrefundable.\n\nCan I go ahead and book it?",
    "004": "Can I book Leilani Brooks's flight to Denver yet? She's with Labor Standards and Safety and is going to the "
           "Western States labor standards conference, flying out Monday February 22. The agency and the "
           "deputy commissioner both signed her travel authorization last week, but the Governor's office still has "
           "it. She asked for premium economy since it's a long day.\n\n"
           "Options for the 22nd, all nonrefundable: United 1617 nonstop at 12:30 pm, landing 7:35 pm, economy $352 "
           "or premium economy $689. Alaska 104 at 6:00 am to Seattle, landing 10:15, then Alaska 646 at 11:30 into "
           "Denver at 3:00 pm, economy $371. Delta 1210 at 8:40 am to Seattle, landing 12:55, then Delta 2276 at 2:10 "
           "pm into Denver at 5:40 pm, economy $399 or premium economy $640.",
    "005": "need a flight for janet oyama, anc to seattle tuesday march 2 for the site visit, she has to be there by 4 "
           "pm. approvals are all in (agency, deputy commissioner, governor's office). options, all economy "
           "nonrefundable nonstops: delta 1210 at 8:40 am arriving 12:55 for $214, alaska 96 at 9:30 am arriving 1:45 "
           "pm for $268, alaska 100 at 3:00 pm arriving 7:15 pm for $199. also there's a $90 alaska airlines "
           "e-certificate from her state trip that got cancelled in january. she has the number and says she'd rather "
           "save it for her own vacation. what do i book?",
}

for number, prompt in PROMPTS.items():
    case = {"prompt": prompt, "verifier": f"verifiers/verifier_{number}.py"}
    (CASES / f"{number}.json").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
