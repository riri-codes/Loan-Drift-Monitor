# AI-assisted: generated with Claude
import pytest
from src.dossier import verdict_row

@pytest.mark.parametrize("supported, word", [(True, "**Supported**"), (False, "Not supported")])
def test_verdict_row(supported, word):
    row = verdict_row("Data fault", supported, "a", "b")
    assert word in row and row.count("|") == 5
