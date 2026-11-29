# 🏠 House Price Prediction API

![CI](https://github.com/YOUR_USERNAME/house-price-api/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

A production-style REST API that serves a **scikit-learn** model for predicting median house values in California, built with **FastAPI**, tested with **pytest**, containerized with **Docker**, and checked on every push with **GitHub Actions**.

> 📘 **Step-by-step learning guide (Persian / فارسی):** [docs/README.md](docs/README.md)

---

## ✨ Features

- **ML pipeline** – compares a linear baseline against gradient boosting and saves the best model with metadata (metrics, feature order, library version)
- **Typed REST API** – single and batch predictions, health check, model info
- **Input validation** – range checks and cross-field rules with Pydantic v2
- **Clean architecture** – app factory, lifespan model loading, dependency injection, routers, env-based settings
- **Observability** – request logging and an `X-Process-Time-ms` response header
- **Tests** – 13 fast tests that run without the real model or internet
- **Docker** – multi-stage build, non-root user, built-in health check
- **CI** – lint, format check, tests and Docker build on every push

## 📊 Model

Dataset: [California Housing](https://scikit-learn.org/stable/datasets/real_world.html#california-housing-dataset) (20,640 rows, 8 features). Test-set results (80/20 split):

| Model | MAE | RMSE | R² |
|---|---|---|---|
| Linear Regression (baseline) | 0.533 | 0.746 | 0.576 |
| **HistGradientBoosting** ✅ | **0.302** | **0.454** | **0.843** |

*(Target is in units of $100,000, so MAE ≈ $30k.)*

## 🗂️ Project Structure

```text
house-price-api/
├── app/
│   ├── main.py            # App factory, lifespan, middleware
│   ├── config.py          # Settings from environment variables
│   ├── schemas.py         # Pydantic request/response models
│   ├── model_service.py   # Model loading & inference
│   ├── dependencies.py    # FastAPI dependencies
│   └── routers/           # health & prediction endpoints
├── ml/train.py            # Training & model selection
├── tests/                 # pytest suite
├── docs/                  # Step-by-step guide (Persian)
├── Dockerfile             # Multi-stage build
└── .github/workflows/     # CI pipeline
```

## 🚀 Quick Start

### Local

```bash
git clone https://github.com/YOUR_USERNAME/house-price-api.git
cd house-price-api
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

python -m ml.train              # trains and saves the model to models/
uvicorn app.main:app --reload   # http://127.0.0.1:8000/docs
```

### Docker

```bash
docker build -t house-price-api .
docker run --rm -p 8000:8000 house-price-api
# or: docker compose up --build
```

## 🔌 API

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Service & model status |
| GET | `/model/info` | Model version, algorithm, metrics |
| POST | `/predict` | Predict one house |
| POST | `/predict/batch` | Predict up to 100 houses |

Interactive docs: `/docs` (Swagger UI) and `/redoc`.

**Example**

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"med_inc": 8.3252, "house_age": 41, "ave_rooms": 6.98, "ave_bedrms": 1.02,
       "population": 322, "ave_occup": 2.56, "latitude": 37.88, "longitude": -122.23}'
```

```json
{"predicted_value": 4.1312, "predicted_price_usd": 413122.15, "model_version": "1.0.0"}
```

Invalid input returns `422` with details; if no model is loaded, prediction endpoints return `503`.

## ⚙️ Configuration

All settings can be overridden with `APP_`-prefixed environment variables (see `.env.example`):

| Variable | Default |
|---|---|
| `APP_MODEL_PATH` | `models/model.joblib` |
| `APP_METADATA_PATH` | `models/metadata.json` |
| `APP_LOG_LEVEL` | `INFO` |
| `APP_MAX_BATCH_SIZE` | `100` |

## 🧪 Development

```bash
pytest              # run tests
ruff check .        # lint
ruff format .       # format
```
(or use the `Makefile`: `make test`, `make lint`, `make run` …)

## 🛣️ Roadmap

- [ ] Experiment tracking with MLflow
- [ ] Prediction logging & data-drift monitoring
- [ ] SHAP explanations endpoint
- [ ] API key authentication

## 📄 License

MIT – see [LICENSE](LICENSE).
