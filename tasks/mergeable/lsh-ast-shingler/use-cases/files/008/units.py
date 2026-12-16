from typing import Literal

Unit = Literal["c", "f", "k"]


def to_kelvin(value: float, unit: Unit = "c") -> float:
    if unit == "c":
        return value + 273.15
    if unit == "f":
        return (value - 32) * 5 / 9 + 273.15
    return value


def convert(value: float, src: Unit, dst: Unit = "c", *, digits: int = 2) -> float:
    kelvin = to_kelvin(value, src)
    if dst == "k":
        result = kelvin
    elif dst == "c":
        result = kelvin - 273.15
    else:
        result = (kelvin - 273.15) * 9 / 5 + 32
    return round(result, digits)
