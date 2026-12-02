import cv2
import numpy as np
from ..core import frequency


def homomorphic(gray, cutoff=30, gamma_low=0.5, gamma_high=2.0):
    img = np.log1p(np.float32(gray))

    F = frequency.to_frequency(img)

    D = frequency.distance_grid(img.shape)
    mask = np.where(D <= cutoff, gamma_low, gamma_high).astype(np.float32)
    F = F * mask[:, :, np.newaxis]

    F = np.fft.ifftshift(F, axes=(0, 1))
    result = cv2.idft(F, flags=cv2.DFT_SCALE | cv2.DFT_REAL_OUTPUT)

    result = np.expm1(result)

    lo, hi = np.percentile(result, (0.5, 99.5))
    if hi <= lo:
        return gray
    result = np.clip((result - lo) * 255.0 / (hi - lo), 0, 255)
    return result.astype(np.uint8)