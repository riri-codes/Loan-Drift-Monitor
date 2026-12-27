# AI-assisted: generated with Claude
import pytest
from src.scenarios import build, settings

@pytest.mark.parametrize("name, month, expected", [
    ("no_drift", 12, (0, 0)), ("sudden", 7, (1, 0)), ("seasonal", 12, (0, 0)),
    ("behaviour_only", 8, (0, 1))])
def test_settings(name, month, expected):
    assert settings(name, month) == expected

def test_mobile_failure_only_changes_mobile_outcomes():
    normal, failing = build("no_drift"), build("mobile_failure")
    different = normal["default"] != failing["default"]
    assert different.any()
    assert set(failing.loc[different, "channel"]) == {"Mobile"}
