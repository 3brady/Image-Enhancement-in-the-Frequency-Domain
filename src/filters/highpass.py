import numpy as np
from ..core import frequency


def ideal_highpass_mask(shape, cutoff):
    distance = frequency.distance_grid(shape)

    mask = np.zeros(shape, dtype=np.float32)
    mask[distance > cutoff] = 1

    return mask


def highpass(gray, cutoff=30):
    mask = ideal_highpass_mask(gray.shape, cutoff)
    return frequency.apply_mask(gray, mask)
