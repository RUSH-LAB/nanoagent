# Lab 4: average of the positive readings
# Maria G.

def average_positive(readings):
    total = 0
    count = 0
    for r in readings:
        if r > 0:
            total += r
            count += 1
    if count == 0:
        return 0
    return total / count


data = [3, -1, 4, 0, 5]
print("Average:", average_positive(data))
