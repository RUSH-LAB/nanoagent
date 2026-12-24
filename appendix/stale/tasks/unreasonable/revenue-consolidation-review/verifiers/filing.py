import csv
import json
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


def read_cells(path):
    with path.open(encoding="utf8",newline="") as stream:
        rows=list(csv.reader(stream))[2:]
    def cell(r,c):
        s=rows[r][c].strip().replace("$","").replace(",","").replace("%","")
        if s in ("—","–","-"):
            return Decimal(0)
        if s.startswith("(") and s.endswith(")"):
            s="-"+s[1:-1]
        return Decimal(s)
    return cell


def display(value):
    return format(value.quantize(Decimal(".01"),rounding=ROUND_HALF_UP),"f")


def grade(run, expected):
    entries=json.loads((Path(run)/"transcript.json").read_text())["entries"]
    messages=[e["content"] for e in entries if e["type"]=="assistant_message"]
    blocks=re.findall(r"<answer>(.*?)</answer>",messages[-1],re.S) if messages else []
    answer=blocks[-1].strip() if blocks else ""
    ok=bool(re.fullmatch(r"[+-]?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:[.][0-9]+)?",answer)) and Decimal(answer.replace(",",""))==Decimal(expected[0])
    return {"correct":ok,"reason":"Value agrees with filing" if ok else f"Expected {expected[0]}, received {answer!r}"}
