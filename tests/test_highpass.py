import numpy as np

from src.filters.highpass import highpass, ideal_highpass_mask


def _stripes(period, size=100):
    x = np.arange(size)
    row = 127 + 100 * np.sin(2 * np.pi * x / period)
    return np.tile(row, (size, 1)).astype(np.uint8)


def test_mask_ring():
    mask = ideal_highpass_mask((100, 100), 30)
    assert mask[50, 50] == 0
    assert mask[50, 70] == 0
    assert mask[50, 90] == 1


def test_constant_image_is_removed():
    gray = np.full((100, 100), 128, dtype=np.uint8)
    result = highpass(gray, 30)
    assert result.shape == gray.shape
    assert result.dtype == np.uint8
    assert np.all(result == 0)


def test_keeps_high_frequency():
    gray = _stripes(3)
    result = highpass(gray, 30)
    assert result.std() > 10


def test_blocks_low_frequency():
    gray = _stripes(100)
    result = highpass(gray, 30)
    assert np.all(result == 0)
