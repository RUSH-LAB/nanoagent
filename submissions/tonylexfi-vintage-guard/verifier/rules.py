def expected(data):
    groups = {}
    for row in data.releases:
        if row.series not in data.wanted_series or row.published_at > data.as_of or row.period > data.as_of[:7]:
            continue
        key = (row.series, row.period)
        old = groups.get(key)
        if old is None or (row.published_at, row.revision, row.id) > (old.published_at, old.revision, old.id):
            groups[key] = row
    return {
        "rows": [
            {"series": row.series, "period": row.period, "observation_id": row.id, "value": row.value}
            for _, row in sorted(groups.items())
        ]
    }
