def missing_fields(record, required):
    return sorted(required.difference(record))
