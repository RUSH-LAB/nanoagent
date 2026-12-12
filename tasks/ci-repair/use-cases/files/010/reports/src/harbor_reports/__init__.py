def cargo_total(manifest):
    return sum(entry["tonnes"] for entry in manifest)
