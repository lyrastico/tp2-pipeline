import pandas as pd
import pytest

from pipeline.transformer import DataTransformer

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "code": ["001", "002", "001", "003"],
        "name": ["  Test  ", None, "Test", "Other"],
        "value": [10.0, None, 10.0, 100.0],
    })

def test_remove_duplicates(sample_df):
    t = DataTransformer(sample_df)
    out = t.remove_duplicates(["code"]).get_result()
    assert len(out) == 3
    assert out["code"].nunique() == 3

def test_handle_missing_values(sample_df):
    t = DataTransformer(sample_df)
    out = t.handle_missing_values(numeric_strategy="median", text_strategy="unknown").get_result()
    assert out["value"].isna().sum() == 0
    assert out["name"].isna().sum() == 0

def test_normalize_text(sample_df):
    t = DataTransformer(sample_df)
    out = t.normalize_text_columns(["name"]).get_result()
    assert "test" in out["name"].values
