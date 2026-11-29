"""Train and save the house price model.

Usage:
    python -m ml.train
    python -m ml.train --output-dir models --test-size 0.2
"""

from __future__ import annotations

import argparse
import json
import logging
from datetime import UTC, datetime
from pathlib import Path

import joblib
import numpy as np
import sklearn
from sklearn.datasets import fetch_california_housing
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("train")

RANDOM_STATE = 42
MODEL_VERSION = "1.0.0"


def build_candidates() -> dict[str, Pipeline]:
    """Models we want to compare. The simple one is our baseline."""
    return {
        "linear_regression": Pipeline(
            [("scaler", StandardScaler()), ("model", LinearRegression())]
        ),
        "hist_gradient_boosting": Pipeline(
            [
                (
                    "model",
                    HistGradientBoostingRegressor(
                        max_iter=300, learning_rate=0.1, random_state=RANDOM_STATE
                    ),
                )
            ]
        ),
    }


def evaluate(model: Pipeline, X, y) -> dict[str, float]:
    preds = model.predict(X)
    return {
        "mae": round(float(mean_absolute_error(y, preds)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(y, preds))), 4),
        "r2": round(float(r2_score(y, preds)), 4),
    }


def main(output_dir: Path, test_size: float) -> None:
    logger.info("Loading California Housing dataset...")
    data = fetch_california_housing(as_frame=True)
    X, y = data.data, data.target
    feature_names = list(X.columns)
    logger.info("Dataset shape: %s", X.shape)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=RANDOM_STATE
    )

    results: dict[str, dict[str, float]] = {}
    trained: dict[str, Pipeline] = {}
    for name, pipeline in build_candidates().items():
        logger.info("Training %s ...", name)
        pipeline.fit(X_train, y_train)
        results[name] = evaluate(pipeline, X_test, y_test)
        trained[name] = pipeline
        logger.info("%s -> %s", name, results[name])

    best_name = min(results, key=lambda n: results[n]["mae"])
    logger.info("Best model: %s", best_name)

    output_dir.mkdir(parents=True, exist_ok=True)
    model_path = output_dir / "model.joblib"
    joblib.dump(trained[best_name], model_path)

    metadata = {
        "model_version": MODEL_VERSION,
        "algorithm": best_name,
        "trained_at": datetime.now(UTC).isoformat(),
        "sklearn_version": sklearn.__version__,
        "features": feature_names,
        "target": "MedHouseVal (in units of $100,000)",
        "metrics": results[best_name],
        "all_candidates": results,
        "n_train": len(X_train),
        "n_test": len(X_test),
    }
    (output_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    logger.info("Saved model to %s", model_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train the house price model")
    parser.add_argument("--output-dir", type=Path, default=Path("models"))
    parser.add_argument("--test-size", type=float, default=0.2)
    args = parser.parse_args()
    main(args.output_dir, args.test_size)
