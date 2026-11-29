"""Shared test fixtures.

We train a tiny model on random data so tests are fast and need no internet.
"""

import json

import joblib
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from sklearn.linear_model import LinearRegression

from app.config import Settings
from app.main import create_app
from app.schemas import EXAMPLE_HOUSE, FEATURE_MAP


@pytest.fixture(scope="session")
def model_dir(tmp_path_factory):
    path = tmp_path_factory.mktemp("models")
    features = list(FEATURE_MAP.values())
    rng = np.random.default_rng(0)
    X = pd.DataFrame(rng.random((50, len(features))), columns=features)
    y = rng.random(50) * 5
    joblib.dump(LinearRegression().fit(X, y), path / "model.joblib")
    metadata = {
        "model_version": "test",
        "algorithm": "linear_regression",
        "trained_at": "2026-01-01T00:00:00",
        "features": features,
        "metrics": {"mae": 0.5, "rmse": 0.7, "r2": 0.6},
    }
    (path / "metadata.json").write_text(json.dumps(metadata))
    return path


@pytest.fixture()
def client(model_dir):
    settings = Settings(
        model_path=model_dir / "model.joblib",
        metadata_path=model_dir / "metadata.json",
    )
    with TestClient(create_app(settings)) as c:  # `with` runs lifespan (loads model)
        yield c


@pytest.fixture()
def client_without_model(tmp_path):
    settings = Settings(
        model_path=tmp_path / "missing.joblib", metadata_path=tmp_path / "missing.json"
    )
    with TestClient(create_app(settings)) as c:
        yield c


@pytest.fixture()
def house():
    return dict(EXAMPLE_HOUSE)
