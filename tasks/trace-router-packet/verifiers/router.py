"""One packet traced through a case's router configs as the skill states it, written as the skill's answer lines,
and the check of a run's answer against them."""

import ipaddress
import json
import re
from dataclasses import dataclass, replace
from pathlib import Path

from configs import decide, read_configs

CASES = Path(__file__).resolve().parent.parent / "use-cases/files"


@dataclass(frozen=True)
class Packet:
    source: ipaddress.IPv4Address
    destination: ipaddress.IPv4Address
    protocol: str
    port: int | None = None


def up_interfaces(routers):
    """{(hostname, interface name): interface} of every interface that is up: not shut down, and not on a link whose
    other end is shut down."""
    down = {face.address.network for router in routers.values() for face in router.interfaces.values() if face.shut and face.address}
    return {(router.hostname, face.name): face for router in routers.values() for face in router.interfaces.values()
            if face.address and not face.shut and face.address.network not in down}


def owner(routers, address):
    """(hostname, interface name) of the interface with this address, or None."""
    found = [(router.hostname, face.name) for router in routers.values() for face in router.interfaces.values() if face.address and face.address.ip == address]
    if len(found) > 1:
        raise ValueError(f"{address} belongs to several interfaces: {found}")
    return found[0] if found else None


def candidates(router, up):
    """(network, distance, exit interface, next hop or None) of every route the router can use."""
    faces = [face for (host, _), face in up.items() if host == router.hostname]
    routes = [(face.address.network, 0, face.name, None) for face in faces]
    for route in router.routes:
        exits = [face.name for face in faces if route.next_hop in face.address.network]
        if exits:
            routes.append((route.network, route.distance, exits[0], route.next_hop))
    return routes


def lookup(router, up, destination):
    matching = [route for route in candidates(router, up) if destination in route[0]]
    if not matching:
        return None
    best = min(matching, key=lambda route: (-route[0].prefixlen, route[1]))
    ties = [route for route in matching if (route[0].prefixlen, route[1]) == (best[0].prefixlen, best[1])]
    if len(ties) > 1:
        raise ValueError(f"{router.hostname}: equal routes to {destination}: {ties}")
    return best


def start(routers, up, packet):
    """(hostname, interface) where the packet first arrives."""
    gateways = [key for key, face in up.items() if packet.source in face.address.network]
    if len(gateways) > 1:
        raise ValueError(f"the source {packet.source} is on several routers' subnets: {gateways}")
    if gateways:
        return gateways[0]
    edges = []
    for router in routers.values():
        for route in router.routes:
            if route.network.prefixlen == 0 and owner(routers, route.next_hop) is None:
                edges += [(router.hostname, face.name) for (host, _), face in up.items() if host == router.hostname and route.next_hop in face.address.network]
    if len(edges) != 1:
        raise ValueError(f"the source {packet.source} comes from outside, but the edge router is not unique: {edges}")
    return edges[0]


def trace(routers, packet):
    """(result, path, stopped at, final addresses or None)."""
    up = up_interfaces(routers)
    hostname, arrival = start(routers, up, packet)
    path = []
    while True:
        if hostname in path:
            path.append(hostname)
            return "loop", path, f"{hostname} loop", None
        path.append(hostname)
        router = routers[hostname]
        face = router.interfaces[arrival]
        if face.acl_in:
            permitted, seq = decide(router, face.acl_in, packet)
            if not permitted:
                return "dropped", path, f"{hostname} {arrival} in, access list {face.acl_in} {'implicit deny' if seq is None else f'line {seq}'}", None
        if face.nat == "outside":
            local = {glob: loc for loc, glob in router.nat.items()}
            if packet.destination in local:
                packet = replace(packet, destination=local[packet.destination])
        route = lookup(router, up, packet.destination)
        if route is None:
            return "dropped", path, f"{hostname} no route", None
        _, _, exit_name, next_hop = route
        exit_face = router.interfaces[exit_name]
        if face.nat == "inside" and exit_face.nat == "outside" and packet.source in router.nat:
            packet = replace(packet, source=router.nat[packet.source])
        if exit_face.acl_out:
            permitted, seq = decide(router, exit_face.acl_out, packet)
            if not permitted:
                return "dropped", path, f"{hostname} {exit_name} out, access list {exit_face.acl_out} {'implicit deny' if seq is None else f'line {seq}'}", None
        if next_hop is None:
            return "delivered", path, "none", packet
        arrives = owner(routers, next_hop)
        if arrives is None:
            return "left the network", path, "none", packet
        hostname, arrival = arrives


def expected(case, source, destination, protocol, port=None):
    """The answer's lines for the packet traced through the case's configs."""
    packet = Packet(ipaddress.IPv4Address(source), ipaddress.IPv4Address(destination), protocol, port)
    result, path, stopped, final = trace(read_configs(CASES / case), packet)
    return [
        f"Result: {result}",
        f"Path: {', '.join(path)}",
        f"Stopped at: {stopped}",
        f"Final addresses: {'none' if final is None else f'{final.source} to {final.destination}'}",
    ]


def answer_lines(run):
    entries = json.loads((Path(run) / "transcript.json").read_text(encoding="utf-8"))["entries"]
    replies = [entry["content"] for entry in entries if entry["type"] == "assistant_message"]
    found = re.findall(r"<answer>(.*?)</answer>", replies[-1], re.S) if replies else []
    return [" ".join(line.split()) for line in found[-1].splitlines() if line.strip()] if found else None


def check_answer(run, expected_lines):
    got = answer_lines(run)
    if got is None:
        return {"correct": False, "reason": "the final reply has no <answer> ... </answer> block"}
    for index, want in enumerate(expected_lines):
        line = got[index] if index < len(got) else None
        if line != want:
            return {"correct": False, "reason": f"line {index + 1} is {line!r}, expected {want!r}"}
    if len(got) > len(expected_lines):
        return {"correct": False, "reason": f"extra line {got[len(expected_lines)]!r}"}
    return {"correct": True, "reason": "every line matches"}
