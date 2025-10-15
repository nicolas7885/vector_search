import json
import time
import numpy as np


def test_generate_vectors_success(client):
    resp = client.post(
        "/vectors/generate",
        data=json.dumps({"num_vectors": 100, "dim": 8, "seed": 42}),
        content_type="application/json",
    )
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["status"] == "ok"
    assert data["shape"] == [100, 8]


def test_generate_vectors_validation(client):
    resp = client.post(
        "/vectors/generate",
        data=json.dumps({"num_vectors": 0, "dim": 8}),
        content_type="application/json",
    )
    assert resp.status_code == 400
    assert "must be positive" in resp.get_json()["error"]


def test_load_vectors_missing_path(client):
    resp = client.post("/vectors/load", data=json.dumps({}), content_type="application/json")
    assert resp.status_code == 400
    assert "vectors_path is required" in resp.get_json()["error"]


def test_search_requires_vectors_loaded(client):
    # Before any vectors are generated/loaded, search should fail
    query = np.zeros(8, dtype=np.float32).tolist()
    resp = client.post(
        "/search",
        data=json.dumps({"query": query, "k": 5}),
        content_type="application/json",
    )
    assert resp.status_code in (400, 500)


def test_search_validation_errors(client):
    resp = client.post(
        "/search",
        data=json.dumps({"k": 5}),  # missing query
        content_type="application/json",
    )
    assert resp.status_code == 400
    resp = client.post(
        "/search",
        data=json.dumps({"query": "not-a-vector", "k": "x"}),
        content_type="application/json",
    )
    assert resp.status_code == 400


def test_generate_large_shape_ok(client):
    # Smaller than 10k to keep CI fast but validates large allocation
    resp = client.post(
        "/vectors/generate",
        data=json.dumps({"num_vectors": 2048, "dim": 256, "seed": 1}),
        content_type="application/json",
    )
    assert resp.status_code == 201
    assert resp.get_json()["shape"] == [2048, 256]
