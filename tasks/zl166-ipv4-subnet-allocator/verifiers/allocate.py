"""The student's allocate_subnets (src/plugin/allocate.py), unchanged."""

from ipaddress import IPv4Network

from contract import AllocateOutput, Allocation, Status


def block_size(hosts):
    size = 4
    while size - 2 < hosts:
        size *= 2
    return size


def allocate_subnets(value, workspace):
    try:
        base = IPv4Network(value.base_cidr, strict=True)
    except ValueError as error:
        raise ValueError("base_cidr must be a canonical IPv4 network") from error
    ids = [request.id for request in value.requests]
    if (
        not 8 <= base.prefixlen <= 28
        or not 1 <= len(ids) <= 8
        or len(set(ids)) != len(ids)
        or any(not name.strip() for name in ids)
    ):
        raise ValueError("invalid base network or request ids")
    if any(not 1 <= request.hosts <= 1000 for request in value.requests):
        raise ValueError("hosts must be between 1 and 1000")
    ordered = sorted(value.requests, key=lambda item: (-block_size(item.hosts), item.id))
    cursor = int(base.network_address)
    end = int(base.broadcast_address) + 1
    made = []
    for request in ordered:
        size = block_size(request.hosts)
        if cursor % size:
            cursor += size - cursor % size
        if cursor + size > end:
            return AllocateOutput(status=Status.INFEASIBLE, allocations=[])
        prefix = 32 - (size.bit_length() - 1)
        made.append(Allocation(id=request.id, cidr=f"{IPv4Network((cursor, prefix))}", usable_hosts=size - 2))
        cursor += size
    return AllocateOutput(status=Status.ALLOCATED, allocations=sorted(made, key=lambda item: item.id))
