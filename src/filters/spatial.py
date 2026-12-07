import cv2
import numpy as np


def histogram_equalization(gray):
    return cv2.equalizeHist(gray)


def averaging(gray, k=5):
    return cv2.blur(gray, (k, k))


def laplacian(gray):
    lap = cv2.Laplacian(gray, cv2.CV_64F)
    sharp = gray.astype(np.float64) - lap
    return np.clip(np.rint(sharp), 0, 255).astype(np.uint8)


def dog(gray, sigma1=1.0, sigma2=2.0):
    g1 = cv2.GaussianBlur(np.float32(gray), (0, 0), sigma1)
    g2 = cv2.GaussianBlur(np.float32(gray), (0, 0), sigma2)
    diff = g1 - g2
    low, high = float(diff.min()), float(diff.max())
    if high - low < 1e-6:
        return np.zeros_like(gray)
    diff = (diff - low) * (255.0 / (high - low))
    return np.clip(np.rint(diff), 0, 255).astype(np.uint8)
