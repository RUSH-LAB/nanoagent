def export_line(rows):
    return "\n".join(f"{sku},{units}" for sku, units in rows)
