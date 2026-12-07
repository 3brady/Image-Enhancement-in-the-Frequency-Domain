import numpy as np

from src.filters.homomorphic import homomorphic


def _gradient(size=100):
    ramp = np.linspace(20, 200, size)
    return np.tile(ramp, (size, 1)).astype(np.uint8)


def test_output_type_and_shape():
    gray = _gradient()
    result = homomorphic(gray, 30)
    assert result.shape == gray.shape
    assert result.dtype == np.uint8


def test_constant_image_is_returned_unchanged():
    gray = np.full((100, 100), 128, dtype=np.uint8)
    result = homomorphic(gray, 30)
    assert np.array_equal(result, gray)


def test_output_keeps_structure():
    gray = _gradient()
    result = homomorphic(gray, 30)
    assert result.std() > 0
    assert result.max() > result.min()


def test_gamma_high_changes_result():
    gray = _gradient()
    low = homomorphic(gray, 30, gamma_low=0.5, gamma_high=1.5)
    high = homomorphic(gray, 30, gamma_low=0.5, gamma_high=2.5)
    assert not np.array_equal(low, high)
