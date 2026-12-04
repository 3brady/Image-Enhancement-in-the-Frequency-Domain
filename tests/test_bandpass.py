import numpy as np
from src.filters.bandpass import bandpass, ideal_bandpass_mask


def test_mask():
    mask = ideal_bandpass_mask((100, 100), 10, 30)

    assert mask[50, 50] == 0
    assert mask[50, 70] == 1
    assert mask[50, 90] == 0


def test_output():
    gray = np.full((100, 100), 128, dtype=np.uint8)

    result = bandpass(gray, 10, 30)

    assert result.shape == gray.shape
    assert result.dtype == np.uint8
    assert np.all(result == 0)

def test_invalid_range():
    try:
        ideal_bandpass_mask((100, 100), 60, 20)
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid range accepted")


test_mask()
test_output()
test_invalid_range()

print("All tests passed!")