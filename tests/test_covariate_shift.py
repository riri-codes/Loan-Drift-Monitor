# AI-assisted: generated with Claude
import numpy as np
import pandas as pd
import pytest
from src.covariate_shift import shift_score, status

def sample(mean, seed):
    return pd.DataFrame({"x": np.random.default_rng(seed).normal(mean, 1, 1000)})

def test_similar_data_scores_near_half():
    assert shift_score(sample(0, 1), sample(0, 2)) == pytest.approx(0.5, abs=0.06)

def test_shifted_data_scores_high():
    assert shift_score(sample(0, 1), sample(3, 2)) > 0.9

@pytest.mark.parametrize("auc, colour", [(0.51, "Green"), (0.6, "Amber"), (0.8, "Red")])
def test_status(auc, colour):
    assert status(auc) == colour
