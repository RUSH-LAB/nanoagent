"""The five cases' downloads, with the file split between four connections the way the downloader does it."""

import random


def segments(size, count=4):
    """How the downloader splits a file between its connections: (start, end inclusive) per connection."""
    bounds = [size * k // count for k in range(count + 1)]
    return [(bounds[k], bounds[k + 1] - 1) for k in range(count)]


def full(start, end, version="a", suffix=""):
    return (start, end, end - start + 1, version, suffix)


def cases(orders, sensors, inventory, survey, access, changed):
    """{case: (file name, url, versions, parts)}, parts [(start, requested end inclusive, bytes held, version, retry suffix)]
    where version "a" is the server's copy and "b" the same file after it changed mid-download (or a corrupted response)."""
    built = {}

    text = orders(random.Random(1), 520)
    (s1, e1), (s2, e2), (s3, e3), (s4, e4) = segments(len(text))
    resume = (s2 + 3300) // 1024 * 1024
    built["001"] = (
        "orders_2025.csv",
        "https://exports.example-shop.eu/reports/orders_2025.csv",
        {"a": text},
        [full(s1, e1), (s2, e2, 3300, "a", ""), full(resume, e2), full(s3, e3), full(s4, e4)],
    )

    text = sensors(random.Random(2), 900)
    (s1, e1), (s2, e2), (s3, e3), (s4, e4) = segments(len(text))
    built["002"] = (
        "sensor_log_march.csv",
        "https://data.example-meteo.org/stations/export/sensor_log_march.csv",
        {"a": text},
        [full(s1, e1), (s2, e2, 5000, "a", ""), full(s3, e3)],
    )

    text = inventory(random.Random(3), 700)
    (s1, e1), (s2, e2), (s3, e3), (s4, e4) = segments(len(text))
    cut = s2 + 4100
    resume = cut // 1024 * 1024
    newer = changed(text, random.Random(33), 3, (resume, cut))
    built["003"] = (
        "inventory_export.csv",
        "https://erp.example-logistics.com/export/inventory_export.csv",
        {"a": text, "b": newer},
        [full(s1, e1), (s2, e2, 4100, "a", ""), full(resume, e2, "b"), full(s3, e3, "b"), (s4, e4, 2600, "b", "")],
    )

    text = survey(random.Random(4), 1100)
    (s1, e1), (s2, e2), (s3, e3), (s4, e4) = segments(len(text))
    corrupted = changed(text, random.Random(44), 2, (s2 + 3000, s2 + 3600))
    built["004"] = (
        "survey_responses.csv",
        "https://forms.example-research.net/download/survey_responses.csv",
        {"a": text, "b": corrupted},
        [full(s1, e1), full(s2, e2), full(s2, e2, "b", ".retry1"), (s2, e2, 6000, "a", ".retry2"), full(s3, e3), full(s4, e4)],
    )

    text = access(random.Random(5), 260)
    (s1, e1), (s2, e2), (s3, e3), (s4, e4) = segments(len(text))
    built["005"] = (
        "access_2025-11-30.log",
        "https://logs.example-hosting.io/archive/access_2025-11-30.log",
        {"a": text},
        [full(s1, e1), full(s2, e2), (s3, e3, 0, "a", ""), full(s3, e3, "a", ".retry1"), (s4, e4, e4 - s4 + 1 - 40, "a", "")],
    )
    return built
