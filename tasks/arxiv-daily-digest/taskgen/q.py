import sys
import time
import json
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

A = "{http://www.w3.org/2005/Atom}"
X = "{http://arxiv.org/schemas/atom}"


def query(q, start=0, n=200, id_list=""):
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": q, "id_list": id_list, "start": start, "max_results": n})
    for i in range(8):
        try:
            data = urllib.request.urlopen(url, timeout=60).read()
            break
        except Exception as e:
            print("retry", e, file=sys.stderr)
            time.sleep(5)
    root = ET.fromstring(data)
    total = int(root.find("{http://a9.com/-/spec/opensearch/1.1/}totalResults").text)
    out = []
    for e in root.findall(A + "entry"):
        out.append(dict(id=e.find(A + "id").text, pub=e.find(A + "published").text, upd=e.find(A + "updated").text,
                        title=" ".join(e.find(A + "title").text.split()), authors=[a.find(A + "name").text for a in e.findall(A + "author")],
                        prim=e.find(X + "primary_category").get("term"), cats=[c.get("term") for c in e.findall(A + "category")]))
    return total, out


def allq(q):
    res = []
    start = 0
    while True:
        t, o = query(q, start)
        res += o
        start += len(o)
        if start >= t or not o:
            return t, res
        time.sleep(3)


if __name__ == "__main__":
    t, res = allq(sys.argv[1])
    print("total", t, len(res))
    if len(sys.argv) > 2:
        json.dump(res, open(sys.argv[2], "w"), indent=1)
    for r in res:
        print(r["id"][21:], r["pub"], r["upd"][:10], r["prim"], "|", r["title"][:60], "|", "; ".join(r["authors"])[:200])
