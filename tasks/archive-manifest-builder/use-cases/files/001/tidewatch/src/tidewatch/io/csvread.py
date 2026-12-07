import csv


def read_levels(path):
    with open(path, newline='') as handle:
        return [float(row['level_m']) for row in csv.DictReader(handle)]
