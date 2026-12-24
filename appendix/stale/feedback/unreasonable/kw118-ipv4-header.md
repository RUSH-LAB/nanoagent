# [ ] kw118-ipv4-header

**Decision: Drop. Decoding an internet packet's header and checking its check number is a job only network engineers do, and the tool they copy the packet from (Wireshark) already decodes it automatically; the layout is a fixed standard any model can decode with a short script without the skill**

Author: Kaijian Wang (AlbedoWang)
Reviewer 1: Zeyu
Reviewer 2: Anshu

Type: parsing, network packets

Skill summary: It reads the start of an internet data packet, where the addresses and other details are stored, checks that it is well formed, and checks the number it carries for catching errors

Background (non-technical general description): IPv4 is the main protocol that addresses and routes data packets across the internet, and each packet starts with a header holding fields such as addresses, length and a checksum. Network engineers and students inspect captured packets with tools like Wireshark or tcpdump and decode these headers to check that a packet is well formed

## [ ] Task prompt

- Example: I captured one packet on the tun interface, it's attached. Can you decode its IPv4 header for me and tell me whether the header checksum is right? It has some option in it I don't recognise.
- Natural or too structured: Natural
  - Reason: N/A

## [ ] Skills

- Tool bundle or custom: Bundle
  - Reason:
    - Why custom: N/A
    - Why bundle: Anyone who looks at network captures can use it, and it can work together with other networking skills
- Unique and specific to the task prompt: No
  - Reason: It works for any raw-IP capture or hex stream
- Reasonable: No
  - Reason: Only network engineers do it, and their packet tool already decodes it automatically
- Why this specific skill: It fixes the order of the malformed-header checks and their error codes, and how the flags and fragment offset are written
- Could other common skills do it: No
  - Reason: The IPv4 header is public, but the error codes and the order of the checks, and that only the captured bytes count in a pcap, exist only in the skill

## [ ] Verifier

- [x] No LLM involved in the verifier

Deterministic verifier judged by LLMs:

- Reasonable: Yes
  - Reason: It checks every field the prompts ask about and the checksum verdict, or the one error line. The expected lines come from logic.py run on the first packet of the pcap (read by header.py with its captured length) or on the pasted hex. The line format is in the skill's Output format
- Too vague, what it would miss: Not too vague; every field line is compared exactly
- Corner cases: logic.py uses bytes.fromhex, which accepts spaces between bytes, while the skill makes anything that is not whole pairs of hex digits the error hex; no case has spaces. header.py reads only little-endian pcap files and raises on others, but the case files are little-endian

Feedback from human on verifiers:

TBA
