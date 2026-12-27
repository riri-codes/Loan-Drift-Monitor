# AI-assisted: generated with Claude
import pytest
from src.gate import decide, sustained

@pytest.mark.parametrize("flags, expected", [
    ([True], False), ([True, False, True], True), ([True, True, False, False], False)])
def test_sustained(flags, expected):
    assert sustained(flags) == expected

@pytest.mark.parametrize("ok, inputs, out_sustained, out_flag, start", [
    (False, [True, True], True, True, "HOLD: data"),
    (True, [False], False, False, "NORMAL"),
    (True, [True], False, False, "WATCH"),
    (True, [True, True], False, False, "INVESTIGATE"),
    (True, [False], True, True, "CHECK")])
def test_decide(ok, inputs, out_sustained, out_flag, start):
    assert decide(ok, inputs, out_sustained, out_flag).startswith(start)
