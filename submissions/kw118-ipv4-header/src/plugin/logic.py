from contract import ComputeOutput


def compute(v, workspace):
    try:
        packet = bytes.fromhex(v.packet_hex)
    except ValueError:
        return ComputeOutput("hex", *([0] * 8), "", "", False)
    error = ""
    if len(packet) < 20:
        error = "truncated"
    elif packet[0] >> 4 != 4:
        error = "version"
    elif packet[0] & 15 < 5:
        error = "ihl"
    elif len(packet) < (packet[0] & 15) * 4:
        error = "truncated"
    elif int.from_bytes(packet[2:4], "big") < (packet[0] & 15) * 4 or int.from_bytes(packet[2:4], "big") != len(packet):
        error = "length"
    elif packet[6] & 128:
        error = "reserved_flag"
    if error:
        return ComputeOutput(error, *([0] * 8), "", "", False)
    header = packet[: (packet[0] & 15) * 4]
    total = sum(int.from_bytes(header[i : i + 2], "big") for i in range(0, len(header), 2))
    while total > 65535:
        total = (total & 65535) + (total >> 16)
    fragment = int.from_bytes(packet[6:8], "big")
    return ComputeOutput(
        "",
        4,
        packet[0] & 15,
        int.from_bytes(packet[2:4], "big"),
        int.from_bytes(packet[4:6], "big"),
        fragment >> 13,
        fragment & 8191,
        packet[8],
        packet[9],
        ".".join(map(str, packet[12:16])),
        ".".join(map(str, packet[16:20])),
        total == 65535,
    )
