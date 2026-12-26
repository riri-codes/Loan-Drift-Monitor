# AI-assisted: generated with Claude
import numpy as np
import pytest
from src.data_drift import psi, status

def test_same_data_has_no_drift():
    values = np.arange(1000)
    assert psi(values, values) == pytest.approx(0)

def test_shifted_numbers_are_detected():
    values = np.arange(1000)
    assert psi(values, values + 500) > 0.25

def test_changed_categories_are_detected():
    assert psi(["A"] * 50 + ["B"] * 50, ["A"] * 90 + ["B"] * 10) > 0.25

@pytest.mark.parametrize("value, colour", [(0.05, "Green"), (0.15, "Amber"), (0.4, "Red")])
def test_status(value, colour):
    assert status(value) == colour
