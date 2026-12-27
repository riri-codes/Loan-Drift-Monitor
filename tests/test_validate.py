# AI-assisted: generated with Claude
import numpy as np
import pandas as pd
from src.validate import make_month, summarise

def test_month_size():
    assert len(make_month(np.random.default_rng(1), 0, 0, n=200)) == 200

def test_stress_lowers_income():
    calm = make_month(np.random.default_rng(1), 0, 0)
    stressed = make_month(np.random.default_rng(1), 1, 0)
    assert stressed["annual_income"].mean() < calm["annual_income"].mean()

def test_summary_counts_false_alarms():
    rows = pd.DataFrame({"scenario": ["a", "a"], "seed": [1, 1], "month": [4, 7],
                         "changed": [False, True], "input_alarm": [True, True],
                         "performance_alarm": [False, False]})
    result = summarise(rows).iloc[0]
    assert result["false_alarms"] == 1
    assert result["input_first_known"] == 7
