import numpy as np

from src.filters.lowpass import ideal_lowpass_mask, lowpass


def _stripes(period, size=100):
    x = np.arange(size)
    row = 127 + 100 * np.sin(2 * np.pi * x / period)
    return np.tile(row, (size, 1)).astype(np.uint8)


def test_mask_ring():
    mask = ideal_lowpass_mask((100, 100), 30)
    assert mask[50, 50] == 1
    assert mask[50, 70] == 1
    assert mask[50, 90] == 0


def test_constant_image_is_preserved():
    gray = np.full((100, 100), 128, dtype=np.uint8)
    result = lowpass(gray, 30)
    assert result.shape == gray.shape
    assert result.dtype == np.uint8
    assert np.all(result == 128)


def test_keeps_low_frequency():
    gray = _stripes(100)
    result = lowpass(gray, 30)
    assert result.std() > 50


def test_blocks_high_frequency():
    gray = _stripes(3)
    result = lowpass(gray, 30)
    assert result.std() < 20