import numpy as np

from src.filters.bandpass import bandpass, ideal_bandpass_mask


def _stripes(period, size=100):
    x = np.arange(size)
    row = 127 + 100 * np.sin(2 * np.pi * x / period)
    return np.tile(row, (size, 1)).astype(np.uint8)


def test_mask_ring():
    mask = ideal_bandpass_mask((100, 100), 10, 30)
    assert mask[50, 50] == 0
    assert mask[50, 70] == 1
    assert mask[50, 90] == 0


def test_constant_image_removes_dc():
    gray = np.full((100, 100), 128, dtype=np.uint8)
    result = bandpass(gray, 10, 30)
    assert result.shape == gray.shape
    assert result.dtype == np.uint8
    assert np.all(result == 0)


def test_keeps_frequency_inside_band():
    gray = _stripes(5)
    result = bandpass(gray, 10, 30)
    assert result.std() > 10


def test_blocks_frequency_outside_band():
    gray = _stripes(100)
    result = bandpass(gray, 10, 30)
    assert np.all(result == 0)


def test_rejects_invalid_range():
    for r_low, r_high in [(60, 20), (-5, 30)]:
        try:
            ideal_bandpass_mask((100, 100), r_low, r_high)
        except ValueError:
            continue
        raise AssertionError(f"Invalid range accepted: {r_low}, {r_high}")
