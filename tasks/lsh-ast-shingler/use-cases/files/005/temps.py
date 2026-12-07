import sys

readings = [float(x) for x in sys.argv[1:]]
mean = sum(readings) / len(readings) if readings else 0.0
label = "warm" if mean > 20 else "cold"
print(f"{len(readings)} readings, mean {mean:.1f}: {label}")
