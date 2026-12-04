# kevin's lab 4 submission
def mean_of_positives(values):
    s = 0
    n = 0
    for v in values:
        if v > 0:
            s += v   # add it
            n += 1
    if n == 0:
        return 0
    return s / n

nums = [3, -1, 4, 0, 5]
print('Average:', mean_of_positives(nums))
