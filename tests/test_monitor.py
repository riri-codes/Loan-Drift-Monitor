# AI-assisted: generated with Claude
import numpy as np
import pytest
from src.monitor import ece, level, psi

def test_psi_same_and_shifted():
    values = np.arange(1000)
    assert psi(values, values) == pytest.approx(0)
    assert psi(values, values + 500) > 0.25

@pytest.mark.parametrize("actual, predicted, expected", [
    ([0, 1], [0.0, 1.0], 0), ([1, 1], [0.0, 0.0], 1), ([0, 1, 0, 1], [0.5] * 4, 0)])
def test_ece(actual, predicted, expected):
    assert ece(actual, predicted) == pytest.approx(expected)

@pytest.mark.parametrize("value, colour", [(0.05, "Green"), (0.2, "Amber"), (0.3, "Red")])
def test_level(value, colour):
    assert level(value, 0.10, 0.25) == colour
