"""Write dns-zone-resolution-simulator's zone files and verifiers; check that every plausible mistake changes some case.

Run: <repo>/.venv/bin/python gen.py <repo>
"""

import ipaddress
import re
import sys
from pathlib import Path

REPO = Path(sys.argv[1])
TASK = REPO / "tasks/dns-zone-resolution-simulator"
sys.path.insert(0, str(TASK / "verifiers"))
import zone  # noqa: E402

SOA = """\
@   IN  SOA ns1.{o} hostmaster.{o} (
            {serial} ; serial
            3600       ; refresh
            900        ; retry
            1209600    ; expire
            300 )      ; minimum
    IN  NS  ns1.{o}
    IN  NS  ns2.{o}
"""

CASES = {
    "001": ("db.example.org", "example.org.", [("A", "cdn.example.org"), ("AAAA", "www.example.org"), ("A", "shop.example.org"), ("A", "www.example.org")], """\
$ORIGIN example.org.
$TTL 3600
""" + SOA.format(o="example.org.", serial="2026120101") + """\
    IN  MX  10 mail
@       IN  A     192.0.2.1
ns1     IN  A     192.0.2.53
ns2     IN  A     198.51.100.53
mail    IN  A     192.0.2.25
www 300 IN  A     192.0.2.10
    300 IN  A     192.0.2.2
    300 IN  A     192.0.2.100
api  60 IN  CNAME www
cdn 120 IN  CNAME api.example.org.
shop    IN  CNAME store
store   IN  AAAA  2001:db8::50
"""),
    "002": ("corp.example.net.zone", "corp.example.net.", [("A", "webmail.corp.example.net"), ("A", "intranet.corp.example.net"), ("AAAA", "webmail.corp.example.net"), ("AAAA", "vpn.corp.example.net"), ("A", "old.corp.example.net")], """\
; corp.example.net, internal view
$ORIGIN corp.example.net.
$TTL 86400
""" + SOA.format(o="corp.example.net.", serial="2026112703") + """\
ns1         IN A      10.20.0.2
ns2         IN A      10.20.0.3
portal      IN A      10.20.1.10
            IN AAAA   fd12:3456::10
webmail     IN CNAME  portal
intranet    IN CNAME  portal.corp.example.net
vpn         IN A      10.20.9.1
            IN TXT    "vpn concentrator, rack 4"
legacy      IN A      10.20.7.77
old         IN CNAME  legacy.corp.example.net.
"""),
    "003": ("v6.example.zone", "v6.example.", [("AAAA", "www.v6.example"), ("A", "www.v6.example"), ("AAAA", "api.v6.example")], """\
$ORIGIN v6.example.
$TTL 600
""" + SOA.format(o="v6.example.", serial="7") + """\
ns1   IN A     203.0.113.53
ns2   IN A     203.0.113.54
www   IN AAAA  2001:db8::10
      IN AAAA  2001:db8::1:0
      IN AAAA  2001:db8::9
      IN AAAA  2001:db8:0:1::1
      IN AAAA  2001:db8::a
      IN A     203.0.113.80
      IN A     203.0.113.9
api   IN CNAME edge
edge  IN AAAA  2001:db8:ff::2
      IN AAAA  2001:db8:f::2
"""),
    "004": ("shop.example.com.db", "shop.example.com.", [("A", "store.shop.example.com"), ("A", "pay.shop.example.com"), ("AAAA", "edge.shop.example.com")], """\
$ORIGIN shop.example.com.
$TTL 300
""" + SOA.format(o="shop.example.com.", serial="2026120502") + """\
ns1     IN A      192.0.2.53
ns2     IN A      192.0.2.54
store   60 IN CNAME front
front   60 IN CNAME edge
edge    60 IN CNAME front.shop.example.com.
pay    120 IN A     192.0.2.50
"""),
    "005": ("lab.example.zone", "lab.example.", [("A", "db.lab.example"), ("AAAA", "db1.eu.lab.example"), ("A", "printer.lab.example"), ("AAAA", "nas.lab.example"), ("A", "gw.eu.lab.example")], """\
$ORIGIN lab.example.
$TTL 300
""" + SOA.format(o="lab.example.", serial="2026120600") + """\
ns1       IN A     10.0.0.2
ns2       IN A     10.0.0.3
gw        IN A     10.0.0.1
db        IN CNAME db1.eu
printer   IN AAAA  fd00::5
nas       IN A     10.0.0.40
          IN AAAA  fd00::40

$ORIGIN eu.lab.example.
db1       IN A     10.0.4.11
          IN AAAA  fd00:4::11
db2       IN A     10.0.4.12
gw        IN A     10.0.4.1
"""),
}


def parse(text, mistake):
    zone_origin, origin, owner, made = None, None, None, []
    text = re.sub(r"\(([^)]*)\)", lambda m: " ".join(m.group(1).split("\n")), text)
    for raw in text.splitlines():
        line = raw.split(";")[0].rstrip()
        if not line.strip():
            continue
        fields = line.split()
        if fields[0] == "$ORIGIN":
            origin = fields[1] if not (mistake == "one-origin" and zone_origin) else zone_origin
            zone_origin = zone_origin or fields[1]
            continue
        if fields[0] == "$TTL":
            continue

        def full(name):
            return origin if name == "@" else name if name.endswith(".") else f"{name}.{origin}"

        if not raw[0].isspace():
            owner = full(fields.pop(0))
        elif mistake == "blank-is-apex":
            owner = origin
        while fields[0].isdigit() or fields[0] == "IN":
            fields.pop(0)
        kind, value = fields[0], " ".join(fields[1:])
        if kind == "CNAME":
            value = value + "." if mistake == "dotless-absolute" and not value.endswith(".") and "." in value else full(value)
        made.append((owner, kind, value))
    return made


def resolve(text, lookups, origin, mistake=None):
    made = parse(text, mistake)
    owners = {o for o, _, _ in made}
    lines = []
    for kind, query in lookups:
        name, seen = query + ".", []
        while True:
            if name in seen:
                status, canonical, found = "CNAME_LOOP", (query + "." if mistake == "loop-start" else name), []
                break
            seen.append(name)
            found = [v for o, k, v in made if o == name and k == kind]
            if found:
                status, canonical = "ANSWER", (query + "." if mistake == "query-as-canonical" else name)
                break
            target = [v for o, k, v in made if o == name and k == "CNAME"]
            if target:
                name = target[0]
                continue
            status = "NODATA" if name in owners and mistake != "nodata-as-nxdomain" else "NXDOMAIN"
            canonical, found = name, []
            break
        key = (lambda a: a) if mistake == "text-sort" else (lambda a: int(ipaddress.ip_address(a)))
        addresses = "".join(f" {a}" for a in sorted(found, key=key))
        lines.append(f"{kind} {query}: {status} {canonical.removesuffix('.')}{addresses}")
    return lines


MISTAKES = ["dotless-absolute", "blank-is-apex", "one-origin", "text-sort", "nodata-as-nxdomain", "loop-start", "query-as-canonical"]

for case, (name, origin, lookups, text) in CASES.items():
    folder = TASK / "use-cases/files" / case
    folder.mkdir(parents=True, exist_ok=True)
    (folder / name).write_text(text, encoding="utf-8")
    want = zone.expected(case, name, lookups)
    assert resolve(text, lookups, origin) == want, (case, resolve(text, lookups, origin), want)
    print(case, " | ".join(want))
    (TASK / f"verifiers/verifier_{case}.py").write_text(
        f'''"""Use case {case} of dns-zone-resolution-simulator: the lookups its prompt asks for, against {name}."""

from zone import check_lines, expected

# The lookups the prompt asks for, in its order: (type, name).
LOOKUPS = {lookups!r}
EXPECTED = expected("{case}", {name!r}, LOOKUPS)


def check(run):
    return check_lines(run, EXPECTED)
''',
        encoding="utf-8",
    )
for mistake in MISTAKES:
    hits = [case for case, (_, origin, lookups, text) in CASES.items() if resolve(text, lookups, origin, mistake) != resolve(text, lookups, origin)]
    assert hits, mistake
    print(f"{mistake:20} caught by {', '.join(hits)}")
