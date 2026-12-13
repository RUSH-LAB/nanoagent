"""A router's saved running-config, read strictly: the lines that decide where a packet goes, and an explicit list of
lines that never do. Any other line is an error, so no config is ever half read."""

import ipaddress
from dataclasses import dataclass, field


@dataclass
class Interface:
    name: str
    address: ipaddress.IPv4Interface | None = None
    shut: bool = False
    acl_in: str | None = None
    acl_out: str | None = None
    nat: str | None = None  # inside or outside


@dataclass
class Entry:
    seq: int
    action: str  # permit or deny
    protocol: str  # ip, tcp, udp or icmp; ip for a standard list
    source: tuple[int, int]  # (address, wildcard)
    destination: tuple[int, int]
    port: tuple[str, int, int] | None = None  # (eq, neq, lt, gt or range, low, high)


@dataclass
class Route:
    network: ipaddress.IPv4Network
    next_hop: ipaddress.IPv4Address
    distance: int


@dataclass
class Router:
    hostname: str
    interfaces: dict[str, Interface] = field(default_factory=dict)
    routes: list[Route] = field(default_factory=list)
    acls: dict[str, list[Entry]] = field(default_factory=dict)
    nat: dict[ipaddress.IPv4Address, ipaddress.IPv4Address] = field(default_factory=dict)  # {local: global}


ANY = (0, 0xFFFFFFFF)
PORTS = {"ftp": 21, "telnet": 23, "smtp": 25, "domain": 53, "www": 80, "pop3": 110}
# Top-level lines that never change where a packet goes, by their first words.
IGNORED = ("!", "Building configuration", "Current configuration", "Last configuration change", "version ", "service ", "no service ",
           "boot-start-marker", "boot-end-marker", "no aaa new-model", "ip cef", "no ipv6 cef", "ip domain name ", "ip domain-name ",
           "ip name-server ", "logging ", "clock ", "ntp ", "ip ssh ", "ip http ", "no ip http ", "end", "memory-size ",
           "license ", "redundancy", "spanning-tree ", "ip forward-protocol ", "no ip domain lookup", "control-plane", "login ")
# Lines inside an interface that never change where a packet goes.
INTERFACE_IGNORED = ("description ", "duplex ", "speed ", "negotiation ", "encapsulation ", "media-type ", "no ip redirects",
                     "no ip unreachables", "no ip proxy-arp", "no mop enabled", "no shutdown", "ip mtu ", "ip tcp adjust-mss ", "load-interval ")


def address(words):
    """(address, wildcard) and the words left, from any, host A, or A WILDCARD."""
    if words[0] == "any":
        return ANY, words[1:]
    if words[0] == "host":
        return (int(ipaddress.IPv4Address(words[1])), 0), words[2:]
    return (int(ipaddress.IPv4Address(words[0])), int(ipaddress.IPv4Address(words[1]))), words[2:]


def entry(seq, words, standard):
    action, words = words[0], words[1:]
    if action not in ("permit", "deny"):
        raise ValueError(f"access list entry {' '.join(words)!r} is neither permit nor deny")
    if words and words[-1] == "log":
        words = words[:-1]
    if standard:
        if words[0] == "any":
            source, rest = ANY, words[1:]
        elif words[0] == "host" or len(words) == 2:
            source, rest = address(words)
        else:
            source, rest = (int(ipaddress.IPv4Address(words[0])), 0), words[1:]
        if rest:
            raise ValueError(f"cannot read the standard entry {' '.join(words)!r}")
        return Entry(seq, action, "ip", source, ANY)
    protocol, words = words[0], words[1:]
    if protocol not in ("ip", "tcp", "udp", "icmp"):
        raise ValueError(f"unknown protocol {protocol!r}")
    source, words = address(words)
    if words and words[0] in ("eq", "neq", "lt", "gt", "range"):
        raise ValueError("an entry filters on the source port, which these configs never do")
    destination, words = address(words)
    port = None
    if words:
        if protocol not in ("tcp", "udp"):
            raise ValueError(f"a port condition on {protocol}")

        def number(word):
            return PORTS[word] if word in PORTS else int(word)

        if words[0] == "range" and len(words) == 3:
            port = ("range", number(words[1]), number(words[2]))
        elif words[0] in ("eq", "neq", "lt", "gt") and len(words) == 2:
            port = (words[0], number(words[1]), number(words[1]))
        else:
            raise ValueError(f"cannot read the port condition {' '.join(words)!r}")
    return Entry(seq, action, protocol, source, destination, port)


def add_entry(acls, name, words, standard, seq=None):
    entries = acls.setdefault(name, [])
    seq = seq if seq is not None else (entries[-1].seq + 10 if entries else 10)
    if entries and seq <= entries[-1].seq:
        raise ValueError(f"access list {name}: sequence {seq} is out of order")
    entries.append(entry(seq, words, standard))


def read_config(text):
    lines = text.splitlines()
    hostname = None
    interfaces, routes, acls, nat = {}, [], {}, {}
    block = None  # ("interface", Interface), ("acl", name, standard), ("ignored",)
    at = 0
    while at < len(lines):
        raw = lines[at].rstrip()
        at += 1
        if not raw.strip():
            continue
        if raw.startswith(" "):
            line = raw.strip()
            if block is None:
                raise ValueError(f"indented line outside a block: {raw!r}")
            if block[0] == "ignored" or line == "!":
                continue
            if block[0] == "interface":
                face = block[1]
                words = line.split()
                if line.startswith("ip address "):
                    face.address = ipaddress.IPv4Interface(f"{words[2]}/{words[3]}")
                elif line == "no ip address":
                    face.address = None
                elif line == "shutdown":
                    face.shut = True
                elif line.startswith("ip access-group ") and len(words) == 4 and words[3] in ("in", "out"):
                    setattr(face, f"acl_{words[3]}", words[2])
                elif line in ("ip nat inside", "ip nat outside"):
                    face.nat = words[2]
                elif not line.startswith(INTERFACE_IGNORED):
                    raise ValueError(f"{face.name}: unknown line {line!r}")
                continue
            _, name, standard = block
            words = line.split()
            seq = None
            if words[0].isdigit():
                seq, words = int(words[0]), words[1:]
            if not words:
                raise ValueError(f"access list {name}: missing entry after sequence {seq}")
            if words[0] == "remark":
                continue
            add_entry(acls, name, words, standard, seq)
            continue
        line = raw
        words = line.split()
        block = None
        if line.startswith("hostname "):
            hostname = words[1]
        elif line.startswith("interface "):
            face = Interface(words[1])
            if face.name in interfaces:
                raise ValueError(f"interface {face.name} twice")
            interfaces[face.name] = face
            block = ("interface", face)
        elif line.startswith("ip route "):
            if len(words) not in (5, 6):
                raise ValueError(f"cannot read the route {line!r}")
            network = ipaddress.IPv4Network(f"{words[2]}/{words[3]}")
            routes.append(Route(network, ipaddress.IPv4Address(words[4]), int(words[5]) if len(words) == 6 else 1))
        elif line.startswith("ip access-list "):
            if words[2] not in ("standard", "extended") or len(words) != 4:
                raise ValueError(f"cannot read {line!r}")
            block = ("acl", words[3], words[2] == "standard")
            acls.setdefault(words[3], [])
        elif line.startswith("access-list "):
            number = int(words[1])
            if words[2] == "remark":
                continue
            if not (1 <= number <= 99 or 100 <= number <= 199):
                raise ValueError(f"access list number {number}")
            add_entry(acls, words[1], words[2:], number <= 99)
        elif line.startswith("ip nat inside source static "):
            if len(words) != 7:
                raise ValueError(f"cannot read {line!r}")
            nat[ipaddress.IPv4Address(words[5])] = ipaddress.IPv4Address(words[6])
        elif line.startswith("banner "):
            delimiter = words[2][:2] if words[2].startswith("^C") else words[2][0]
            if line.count(delimiter) < 2:
                while delimiter not in lines[at]:
                    at += 1
                at += 1
        elif line.startswith("line ") or line in ("redundancy", "control-plane"):
            block = ("ignored",)
        elif not line.startswith(IGNORED):
            raise ValueError(f"unknown line {line!r}")
    if hostname is None:
        raise ValueError("no hostname")
    return Router(hostname, interfaces, routes, acls, nat)


def matches(spec, value):
    base, wildcard = spec
    return (int(value) ^ base) & ~wildcard & 0xFFFFFFFF == 0


def entry_matches(item, packet):
    if item.protocol != "ip" and item.protocol != packet.protocol:
        return False
    if not (matches(item.source, packet.source) and matches(item.destination, packet.destination)):
        return False
    if item.port is None:
        return True
    op, low, high = item.port
    port = packet.port
    return {"eq": port == low, "neq": port != low, "lt": port < low, "gt": port > low, "range": low <= port <= high}[op]


def decide(router, name, packet):
    """(permitted, the sequence number of the deciding entry or None for the implicit deny or an undefined list)."""
    if name not in router.acls:
        return True, None
    for item in router.acls[name]:
        if entry_matches(item, packet):
            return item.action == "permit", item.seq
    return False, None


def read_configs(folder):
    routers = {}
    for path in sorted(folder.iterdir()):
        router = read_config(path.read_text(encoding="utf-8"))
        if router.hostname in routers:
            raise ValueError(f"two configs for {router.hostname}")
        routers[router.hostname] = router
    return routers
