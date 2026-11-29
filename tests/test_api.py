import pytest


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "docs" in response.json()


def test_health_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "model_loaded": True}


def test_predict_returns_price(client, house):
    response = client.post("/predict", json=house)
    assert response.status_code == 200
    body = response.json()
    assert body["model_version"] == "test"
    assert body["predicted_price_usd"] == pytest.approx(body["predicted_value"] * 100_000, rel=1e-3)
    assert "X-Process-Time-ms" in response.headers


def test_predict_rejects_missing_field(client, house):
    house.pop("med_inc")
    assert client.post("/predict", json=house).status_code == 422


def test_predict_rejects_out_of_range(client, house):
    house["latitude"] = 10  # not in California
    assert client.post("/predict", json=house).status_code == 422


def test_predict_rejects_more_bedrooms_than_rooms(client, house):
    house["ave_bedrms"] = house["ave_rooms"] + 1
    assert client.post("/predict", json=house).status_code == 422


def test_batch_predict(client, house):
    response = client.post("/predict/batch", json={"houses": [house, house, house]})
    assert response.status_code == 200
    assert response.json()["count"] == 3


def test_batch_empty_is_rejected(client):
    assert client.post("/predict/batch", json={"houses": []}).status_code == 422


def test_batch_too_large_is_rejected(client, house):
    response = client.post("/predict/batch", json={"houses": [house] * 101})
    assert response.status_code == 422


def test_model_info(client):
    body = client.get("/model/info").json()
    assert body["algorithm"] == "linear_regression"
    assert len(body["features"]) == 8


def test_without_model_returns_503(client_without_model, house):
    assert client_without_model.get("/health").json()["model_loaded"] is False
    assert client_without_model.post("/predict", json=house).status_code == 503
