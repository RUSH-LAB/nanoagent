from contract import ComputeOutput


def input_problem(v):
    return None


def expected(v):
    tokens = v.packet_hex.split()
    clean = "".join(tokens)
    error = ""
    if (
        any(c.isspace() and c not in " \t\n\r\v\f" for c in v.packet_hex)
        or any(len(t) % 2 for t in tokens)
        or any(c not in "0123456789abcdefABCDEF" for c in clean)
    ):
        error = "hex"
        b = []
    else:
        b = [int(clean[i : i + 2], 16) for i in range(0, len(clean), 2)]
        if len(b) < 20:
            error = "truncated"
        elif b[0] // 16 != 4:
            error = "version"
        elif b[0] % 16 < 5:
            error = "ihl"
        elif len(b) < 4 * (b[0] % 16):
            error = "truncated"
        elif 256 * b[2] + b[3] < 4 * (b[0] % 16) or 256 * b[2] + b[3] != len(b):
            error = "length"
        elif b[6] >= 128:
            error = "reserved_flag"
    if error:
        return ComputeOutput(error, *([0] * 8), "", "", False)
    # End-around carry is equivalent to residue modulo 65535, excluding zero sum.
    checksum_sum = sum(256 * b[i] + b[i + 1] for i in range(0, 4 * (b[0] % 16), 2))
    fragment = b[6] * 256 + b[7]
    return ComputeOutput(
        "",
        4,
        b[0] % 16,
        b[2] * 256 + b[3],
        b[4] * 256 + b[5],
        fragment // 8192,
        fragment % 8192,
        b[8],
        b[9],
        ".".join(str(x) for x in b[12:16]),
        ".".join(str(x) for x in b[16:20]),
        checksum_sum > 0 and checksum_sum % 65535 == 0,
    )
