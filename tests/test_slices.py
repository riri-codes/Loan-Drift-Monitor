# AI-assisted: generated with Claude
import pytest
from src.slices import flag

@pytest.mark.parametrize("change, noise, size, expected", [
    (0.10, 0.01, 1000, "Red"), (0.03, 0.01, 1000, "Amber"), (0.01, 0.01, 1000, "Green"),
    (0.06, 0.05, 1000, "Green"), (0.20, 0.01, 50, "Too small")])
def test_flag(change, noise, size, expected):
    assert flag(change, noise, size) == expected
