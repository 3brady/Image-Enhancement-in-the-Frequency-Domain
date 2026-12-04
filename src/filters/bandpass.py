"""
Owner: 6 (Band-Pass filter). Keeps only a ring of frequencies between two radii.

What to implement:
- ideal_bandpass_mask(shape, r_low, r_high): mask = 1 where r_low <= D(u,v) <= r_high, else 0. (The lecture slide has the title only, no formula, so we use this ring.)
- bandpass(gray, r_low=20, r_high=60): return frequency.apply_mask(gray, mask).

Done when: the result shows medium details, without the smooth areas and without the finest noise.
Depends on: frequency.py (owner 3). Used by: methods.py, compare.py.
"""

import numpy as np
from ..core import frequency


def ideal_bandpass_mask(shape, r_low, r_high):
    if r_low < 0 or r_high < r_low:
        raise ValueError("Invalid frequency range")

    D = frequency.distance_grid(shape)

    mask = (D >= r_low) & (D <= r_high)

    return mask.astype(np.float32)


def bandpass(gray, r_low=20, r_high=60):
    mask = ideal_bandpass_mask(gray.shape, r_low, r_high)

    return frequency.apply_mask(gray, mask)
