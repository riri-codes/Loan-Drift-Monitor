# AI-assisted: generated with Claude
import pytest
from src.concept_drift import status

@pytest.mark.parametrize("gap, auc_drop, colour", [
    (0.0, 0.0, "Green"),
    (0.03, 0.0, "Amber"),
    (0.0, 0.05, "Amber"),
    (0.2, 0.0, "Red"),
    (-0.2, 0.0, "Red"),
    (0.0, 0.1, "Red"),
])
def test_status(gap, auc_drop, colour):
    assert status(gap, auc_drop) == colour
