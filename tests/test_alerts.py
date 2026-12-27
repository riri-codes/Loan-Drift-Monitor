# AI-assisted: generated with Claude
import pytest
from src.alerts import decide

@pytest.mark.parametrize("inputs, performance, start", [
    (["Green"], None, "OK"),
    (["Green", "Amber"], None, "WATCH"),
    (["Green", "Red"], None, "WATCH"),
    (["Red", "Red"], "Green", "INVESTIGATE"),
    (["Green"], "Red", "RETRAIN"),
])
def test_decide(inputs, performance, start):
    assert decide(inputs, performance).startswith(start)
