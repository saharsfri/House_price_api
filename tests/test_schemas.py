import pytest
from pydantic import ValidationError

from app.schemas import FEATURE_MAP, HouseFeatures


def test_to_model_row_uses_training_column_names(house):
    row = HouseFeatures(**house).to_model_row()
    assert set(row) == set(FEATURE_MAP.values())
    assert row["MedInc"] == house["med_inc"]


def test_negative_income_is_invalid(house):
    house["med_inc"] = -1
    with pytest.raises(ValidationError):
        HouseFeatures(**house)
