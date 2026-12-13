import cv2
import numpy as np


def to_frequency(gray):
    freq = cv2.dft(np.float32(gray), flags=cv2.DFT_COMPLEX_OUTPUT)
    return np.fft.fftshift(freq, axes=(0, 1))


def to_spatial(F_shifted):
    freq = np.fft.ifftshift(F_shifted, axes=(0, 1))
    result = cv2.idft(freq, flags=cv2.DFT_SCALE | cv2.DFT_REAL_OUTPUT)
    return np.clip(np.rint(result), 0, 255).astype(np.uint8)


def distance_grid(shape):
    h, w = shape[:2]
    u = np.arange(h) - h // 2
    v = np.arange(w) - w // 2
    V, U = np.meshgrid(v, u)
    return np.sqrt(U ** 2 + V ** 2).astype(np.float32)


def apply_mask(gray, mask):
    F = to_frequency(gray)
    F = F * np.float32(mask)[:, :, np.newaxis]
    return to_spatial(F)