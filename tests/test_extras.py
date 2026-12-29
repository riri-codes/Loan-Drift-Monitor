# AI-assisted: generated with Claude
import pandas as pd
from src.extras import score

LOG = pd.DataFrame({"month": [6, 7, 8], "confirmed_alert": [True, False, True],
                    "held_back": [False, True, False], "decision": ["x", "y", "z"]})

def test_delay_and_false_alarm():
    result = score(LOG, (7, 8))
    assert result["first_confirmed"] == 8 and result["delay_months"] == 1
    assert result["false_confirmed"] == 1

def test_no_change_counts_every_alarm_as_false():
    result = score(LOG, None)
    assert result["false_confirmed"] == 2 and result["delay_months"] is None
