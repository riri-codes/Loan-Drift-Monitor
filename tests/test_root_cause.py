# AI-assisted: generated with Claude
import pytest
from src.root_cause import split_change

@pytest.mark.parametrize("values, data_part, concept_part", [
    ((0.1, 0.1, 0.1, 0.1), 0.0, 0.0),
    ((0.1, 0.1, 0.2, 0.2), 0.1, 0.0),
    ((0.1, 0.1, 0.1, 0.3), 0.0, 0.2),
])
def test_split_change(values, data_part, concept_part):
    d, c = split_change(*values)
    assert d == pytest.approx(data_part)
    assert c == pytest.approx(concept_part)
