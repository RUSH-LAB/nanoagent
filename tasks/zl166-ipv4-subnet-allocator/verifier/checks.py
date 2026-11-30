from contract import Allocation, Status


def result(valid, message):
    return {"valid": valid, "score": float(valid), "message": message, "details": {}}


def ip_number(text):
    parts = text.split(".")
    if len(parts) != 4 or any(
        not part.isdigit() or not 0 <= int(part) <= 255 or (len(part) > 1 and part[0] == "0") for part in parts
    ):
        return None
    value = 0
    for part in parts:
        value = value * 256 + int(part)
    return value


def ip_text(value):
    return ".".join(str((value >> shift) & 255) for shift in (24, 16, 8, 0))


def parse_cidr(text):
    pieces = text.split("/")
    if len(pieces) != 2 or not pieces[1].isdigit():
        return None
    address, prefix = ip_number(pieces[0]), int(pieces[1])
    if address is None or not 0 <= prefix <= 32:
        return None
    size = 2 ** (32 - prefix)
    if address % size or text != ip_text(address) + "/" + str(prefix):
        return None
    return address, prefix, size


def size_for(hosts):
    size = 4
    while size - 2 < hosts:
        size *= 2
    return size


def problem(value):
    base = parse_cidr(value.base_cidr)
    ids = [request.id for request in value.requests]
    if base is None or not 8 <= base[1] <= 28:
        return "base_cidr is not a canonical /8 through /28 network"
    if not 1 <= len(ids) <= 8 or len(set(ids)) != len(ids) or any(not name.strip() for name in ids):
        return "request ids are invalid"
    if any(not 1 <= request.hosts <= 1000 for request in value.requests):
        return "host requirement is out of range"
    return None


def expected(value):
    start, _prefix, total = parse_cidr(value.base_cidr)
    cursor, end = start, start + total
    made = []
    for request in sorted(value.requests, key=lambda item: (-size_for(item.hosts), item.id)):
        size = size_for(request.hosts)
        if cursor % size:
            cursor += size - cursor % size
        if cursor + size > end:
            return Status.INFEASIBLE, []
        subnet_prefix = 32 - (size.bit_length() - 1)
        made.append(Allocation(id=request.id, cidr=ip_text(cursor) + "/" + str(subnet_prefix), usable_hosts=size - 2))
        cursor += size
    return Status.ALLOCATED, sorted(made, key=lambda item: item.id)
