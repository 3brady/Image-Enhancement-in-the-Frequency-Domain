import numpy as np
from ..core import frequency


def ideal_lowpass_mask(shape, cutoff):
    distance = frequency.distance_grid(shape)

    mask = np.zeros(shape, dtype=np.float32)
    mask[distance <= cutoff] = 1

    return mask


def lowpass(gray, cutoff=30):
    mask = ideal_lowpass_mask(gray.shape, cutoff)
    return frequency.apply_mask(gray, mask)
