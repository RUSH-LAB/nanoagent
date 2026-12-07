import json
import sys

T = sys.argv[1]
cases = {
    "001": ("I asked ChatGPT to write the BibTeX for the related-work chapter of my thesis and it's in draft_refs.bib. Our lab keeps a checked library in library.bib. Before I paste anything into the thesis, can you go through the generated file and tell me which entries are real and which ones it made up?",
            "library.bib", "draft_refs.bib"),
    "002": ("Forwarding this from my co-author: \"The reference list for our review on coastal and alpine ecosystems was drafted by an AI assistant and saved as generated.bib. The group's verified bibliography is verified.bib. Could someone check every generated entry against it before we submit on Friday? I don't trust a single one of them until it's been checked.\" Could you do that for us?",
            "verified.bib", "generated.bib"),
    "003": ("check llm_output.bib against reference.bib, real or hallucinated for each key please",
            "reference.bib", "llm_output.bib"),
    "004": ("Our group is finishing a big survey on efficient language models and one of the students used a chatbot to produce the citations for the whole background section, close to ninety of them. They're in survey_citations.bib. We keep a verified bibliography for the group, exported this morning as group_verified.bib, and anything we cite has to be in there. Some of the generated ones look perfectly plausible but I've already caught a couple with the wrong year or a co-author who has nothing to do with the paper. Can you sort out which entries are genuine and which are hallucinated?",
            "group_verified.bib", "survey_citations.bib"),
    "005": ("Part of the bibliography for my history dissertation was drafted with an AI tool and saved as ai_bibliography.bib. The department's verified bibliography export is department_verified.bib. Which of the AI entries hold up, and which are hallucinated?",
            "department_verified.bib", "ai_bibliography.bib"),
}
for c, (p, ref, raw) in cases.items():
    d = {"prompt": p, "verifier": f"verifiers/verifier_{c}.py",
         "files": {ref: f"use-cases/files/{c}/reference.bib", raw: f"use-cases/files/{c}/raw.bib"}}
    with open(f"{T}/use-cases/{c}.json", "w") as fh:
        fh.write(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    bad = [ch for ch in "{}=;|>`" if ch in p]
    assert not bad and "skill" not in p.lower() and "answer" not in p.lower(), (c, bad)
print("ok")
