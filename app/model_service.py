import json
import logging
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
import sklearn

logger = logging.getLogger(__name__)

PRICE_UNIT_USD = 100_000  # target is expressed in $100k units


class ModelNotLoadedError(RuntimeError):
    pass


class ModelService:
    """Loads the trained model once and serves predictions."""

    def __init__(self, model_path: Path, metadata_path: Path) -> None:
        self.model_path = Path(model_path)
        self.metadata_path = Path(metadata_path)
        self._model: Any = None
        self.metadata: dict[str, Any] = {}

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    @property
    def version(self) -> str:
        return self.metadata.get("model_version", "unknown")

    def load(self) -> None:
        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Model file not found at {self.model_path}. Run `python -m ml.train` first."
            )
        self._model = joblib.load(self.model_path)
        if self.metadata_path.exists():
            self.metadata = json.loads(self.metadata_path.read_text())

        trained_with = self.metadata.get("sklearn_version")
        if trained_with and trained_with != sklearn.__version__:
            logger.warning(
                "Model trained with scikit-learn %s but running %s",
                trained_with,
                sklearn.__version__,
            )
        logger.info("Model loaded (version=%s)", self.version)

    def predict(self, rows: list[dict[str, float]]) -> list[float]:
        if not self.is_loaded:
            raise ModelNotLoadedError("Model is not loaded")
        features = self.metadata.get("features") or list(rows[0].keys())
        frame = pd.DataFrame(rows, columns=features)
        return [float(p) for p in self._model.predict(frame)]

    @staticmethod
    def to_usd(value: float) -> float:
        return round(value * PRICE_UNIT_USD, 2)
