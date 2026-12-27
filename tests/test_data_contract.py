# AI-assisted: generated with Claude
import numpy as np
import pandas as pd
import pytest
from src.data_contract import check
from src.generate_applications import make_month

CLEAN = make_month(np.random.default_rng(1), 1, n=500)

def break_units(d):
    d.loc[d.index[:300], "annual_income"] /= 1000

def break_join(d):
    d.loc[d.index[:100], "credit_score"] = np.nan

def duplicate_id(d):
    d.loc[d.index[1], "application_id"] = d["application_id"].iloc[0]

def rename_column(d):
    d.rename(columns={"channel": "source"}, inplace=True)

def old_account(d):
    d.loc[d.index[0], ["age", "account_age_days"]] = [19, 5000]

def wrong_type(d):
    d["credit_score"] = d["credit_score"].astype(str)

def test_clean_data_passes():
    assert check(CLEAN, CLEAN) == []

@pytest.mark.parametrize("fault, message", [
    (break_units, "out of range: annual_income"), (break_join, "broken join"),
    (duplicate_id, "duplicate"), (rename_column, "missing column"),
    (old_account, "account older"), (wrong_type, "wrong type")])
def test_faults_are_caught(fault, message):
    bad = CLEAN.copy()
    fault(bad)
    assert message in "; ".join(check(bad, CLEAN))
