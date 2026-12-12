def available(units, reserved):
    return max(units - reserved, 0)
