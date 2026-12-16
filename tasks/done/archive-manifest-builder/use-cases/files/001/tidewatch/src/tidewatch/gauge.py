import numpy as np


def outside_band(levels, low, high):
    levels = np.asarray(levels)
    return np.flatnonzero((levels < low) | (levels > high))
