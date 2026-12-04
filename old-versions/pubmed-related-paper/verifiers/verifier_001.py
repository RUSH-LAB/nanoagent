"""Use case 001 of pubmed-related-paper: are the files in a run's workspace right? Standard-library Python, made by
benchmark/make_cases.py.

    python3 tasks/pubmed-related-paper/verifiers/verifier_001.py <run folder>

EXPECTED maps each file the agent writes (answer.json among them) to its content: a .json file's parsed
JSON, any other file's exact text. Each must equal EXPECTED's exactly: the same fields, every list in the
order the skill fixes, text as written, and true or false never taken for a number. The reason names the
first value that differs.
"""

import json
import sys
from pathlib import Path

EXPECTED = {'answer.json': {'related_pmid': '13433582', 'neighbor_score': 24310174},
 'neighbors.json': {'pmid': '13054692',
                    'neighbors': [{'pmid': '13433582', 'neighbor_score': 24310174},
                                  {'pmid': '13270137', 'neighbor_score': 19961081},
                                  {'pmid': '13235868', 'neighbor_score': 19665287},
                                  {'pmid': '14370232', 'neighbor_score': 19506493},
                                  {'pmid': '20257029', 'neighbor_score': 19474626},
                                  {'pmid': '7625688', 'neighbor_score': 19473928},
                                  {'pmid': '12668347', 'neighbor_score': 19362279},
                                  {'pmid': '8464128', 'neighbor_score': 19095949},
                                  {'pmid': '13383793', 'neighbor_score': 19074341},
                                  {'pmid': '12667029', 'neighbor_score': 18952639},
                                  {'pmid': '13809536', 'neighbor_score': 18914166},
                                  {'pmid': '14775712', 'neighbor_score': 18845370},
                                  {'pmid': '33300028', 'neighbor_score': 18499277},
                                  {'pmid': '13664943', 'neighbor_score': 18457731},
                                  {'pmid': '13197176', 'neighbor_score': 18257803},
                                  {'pmid': '31042360', 'neighbor_score': 18179037},
                                  {'pmid': '18929141', 'neighbor_score': 18147513},
                                  {'pmid': '18558755', 'neighbor_score': 17918189},
                                  {'pmid': '14223708', 'neighbor_score': 17900883},
                                  {'pmid': '13252041', 'neighbor_score': 17738563},
                                  {'pmid': '12911027', 'neighbor_score': 17644134},
                                  {'pmid': '7583633', 'neighbor_score': 17465826},
                                  {'pmid': '9833670', 'neighbor_score': 17378976},
                                  {'pmid': '3917012', 'neighbor_score': 17367551},
                                  {'pmid': '14240636', 'neighbor_score': 17309343},
                                  {'pmid': '17912379', 'neighbor_score': 16984387},
                                  {'pmid': '17804965', 'neighbor_score': 16957526},
                                  {'pmid': '4599080', 'neighbor_score': 16899845},
                                  {'pmid': '27835922', 'neighbor_score': 16500646},
                                  {'pmid': '42160832', 'neighbor_score': 16270270},
                                  {'pmid': '36613851', 'neighbor_score': 16078880},
                                  {'pmid': '11537226', 'neighbor_score': 16011239},
                                  {'pmid': '6401130', 'neighbor_score': 15988667},
                                  {'pmid': '24510799', 'neighbor_score': 15807206},
                                  {'pmid': '8060989', 'neighbor_score': 15713744},
                                  {'pmid': '11125100', 'neighbor_score': 15678033},
                                  {'pmid': '16569198', 'neighbor_score': 15542933},
                                  {'pmid': '24845216', 'neighbor_score': 15433586},
                                  {'pmid': '13054693', 'neighbor_score': 15432669},
                                  {'pmid': '21432950', 'neighbor_score': 15429368},
                                  {'pmid': '6825666', 'neighbor_score': 15408435},
                                  {'pmid': '8660503', 'neighbor_score': 15392791},
                                  {'pmid': '1250948', 'neighbor_score': 15390890},
                                  {'pmid': '41765403', 'neighbor_score': 15337963},
                                  {'pmid': '17430211', 'neighbor_score': 15315126},
                                  {'pmid': '8174683', 'neighbor_score': 15303016},
                                  {'pmid': '22263561', 'neighbor_score': 15296492},
                                  {'pmid': '22180030', 'neighbor_score': 15247476},
                                  {'pmid': '17001733', 'neighbor_score': 15238948},
                                  {'pmid': '25606980', 'neighbor_score': 15219531},
                                  {'pmid': '14206233', 'neighbor_score': 15201953},
                                  {'pmid': '7583642', 'neighbor_score': 15172423},
                                  {'pmid': '7583631', 'neighbor_score': 15156746},
                                  {'pmid': '7680620', 'neighbor_score': 15154936},
                                  {'pmid': '3207672', 'neighbor_score': 15107424},
                                  {'pmid': '13979174', 'neighbor_score': 15078955},
                                  {'pmid': '13584351', 'neighbor_score': 15056018},
                                  {'pmid': '18428873', 'neighbor_score': 15054865},
                                  {'pmid': '24510800', 'neighbor_score': 14988813},
                                  {'pmid': '10095763', 'neighbor_score': 14976472},
                                  {'pmid': '13741242', 'neighbor_score': 14973423},
                                  {'pmid': '34190284', 'neighbor_score': 14944937},
                                  {'pmid': '7826674', 'neighbor_score': 14928108},
                                  {'pmid': '13673042', 'neighbor_score': 14882703},
                                  {'pmid': '17268860', 'neighbor_score': 14868917},
                                  {'pmid': '18642866', 'neighbor_score': 14857559},
                                  {'pmid': '12854963', 'neighbor_score': 14848786},
                                  {'pmid': '12196936', 'neighbor_score': 14843877},
                                  {'pmid': '22911172', 'neighbor_score': 14836234},
                                  {'pmid': '39673482', 'neighbor_score': 14742243},
                                  {'pmid': '26254870', 'neighbor_score': 14731487},
                                  {'pmid': '21404424', 'neighbor_score': 14698965},
                                  {'pmid': '1164558', 'neighbor_score': 14660437},
                                  {'pmid': '34641475', 'neighbor_score': 14643584},
                                  {'pmid': '24529969', 'neighbor_score': 14640063},
                                  {'pmid': '21049099', 'neighbor_score': 14617066},
                                  {'pmid': '9493396', 'neighbor_score': 14485543},
                                  {'pmid': '26083668', 'neighbor_score': 14475763},
                                  {'pmid': '9080548', 'neighbor_score': 14448896},
                                  {'pmid': '11494858', 'neighbor_score': 14438156},
                                  {'pmid': '25236334', 'neighbor_score': 14432576},
                                  {'pmid': '18428869', 'neighbor_score': 14427496},
                                  {'pmid': '22538125', 'neighbor_score': 14425983},
                                  {'pmid': '19967787', 'neighbor_score': 14417261},
                                  {'pmid': '12688301', 'neighbor_score': 14410932},
                                  {'pmid': '19637175', 'neighbor_score': 14402322},
                                  {'pmid': '27212641', 'neighbor_score': 14392832},
                                  {'pmid': '22004054', 'neighbor_score': 14388081},
                                  {'pmid': '22210334', 'neighbor_score': 14387462},
                                  {'pmid': '25631536', 'neighbor_score': 14360828},
                                  {'pmid': '7691090', 'neighbor_score': 14341882},
                                  {'pmid': '19856354', 'neighbor_score': 14332259},
                                  {'pmid': '7528631', 'neighbor_score': 14308808},
                                  {'pmid': '6789143', 'neighbor_score': 14303123},
                                  {'pmid': '32950937', 'neighbor_score': 14290032},
                                  {'pmid': '8427937', 'neighbor_score': 14288757},
                                  {'pmid': '10736226', 'neighbor_score': 14222347},
                                  {'pmid': '10322207', 'neighbor_score': 14195075},
                                  {'pmid': '42469012', 'neighbor_score': 14189413},
                                  {'pmid': '2096911', 'neighbor_score': 14188222}]}}


def check(run):
    workspace = Path(run) / "workspace"
    pending = []
    for name in reversed(list(EXPECTED)):
        try:
            text = (Path(workspace) / name).read_text(encoding="utf-8")
        except FileNotFoundError:
            return {"correct": False, "reason": f"there is no {name}"}
        except UnicodeDecodeError:
            return {"correct": False, "reason": f"{name} is not UTF-8 text"}
        try:
            pending.append((name, json.loads(text) if name.endswith(".json") else text, EXPECTED[name]))
        except json.JSONDecodeError as error:
            return {"correct": False, "reason": f"{name} is not JSON: {error}"}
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
    return {"correct": True, "reason": "every file equals EXPECTED"}


if __name__ == "__main__":
    verdict = check(sys.argv[1])
    print(f"{'right' if verdict['correct'] else 'wrong'} · {verdict['reason']}")
    sys.exit(0 if verdict["correct"] else 1)
