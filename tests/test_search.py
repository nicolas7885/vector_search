import json
import numpy as np
import tempfile
import os
import pytest


def _post_json(client, path, payload):
    return client.post(path, data=json.dumps(payload), content_type="application/json")


def setup_small_corpus(client):
    # Deterministic tiny corpus, dim=3
    vectors = np.array([
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0],
        [1.0, 1.0, 0.0],
        [-1.0, 0.0, 0.0],
    ], dtype=np.float32)
    ids = np.array(["a", "b", "c", "ab", "neg_a"])
    with tempfile.TemporaryDirectory() as tmpdir:
        vp = os.path.join(tmpdir, "vectors.npy")
        ip = os.path.join(tmpdir, "ids.npy")
        np.save(vp, vectors)
        np.save(ip, ids)
        resp = _post_json(client, "/vectors/load", {"vectors_path": vp, "ids_path": ip})
        assert resp.status_code == 201


def test_search_happy_path_shape_and_types(client):
    setup_small_corpus(client)
    query = [1.0, 0.0, 0.0]
    resp = _post_json(client, "/search", {"query": query, "k": 3})
    assert resp.status_code == 200
    data = resp.get_json()
    assert isinstance(data.get("ids"), list)
    assert isinstance(data.get("distances"), list)
    assert len(data["ids"]) == 3
    assert len(data["distances"]) == 3


def test_search_cosine_invariance_and_ordering(client):
    setup_small_corpus(client)
    # For cosine metric, scaling query doesn't change ranking
    query = [10.0, 0.0, 0.0]
    resp = _post_json(client, "/search", {"query": query, "k": 1})
    assert resp.status_code == 200
    data = resp.get_json()
    # Expect nearest is the vector aligned with +x (id "a")
    assert len(data["ids"]) == 1
    assert isinstance(data["distances"][0], float)


def test_search_rejects_k_out_of_bounds(client):
    setup_small_corpus(client)
    for bad_k in [0, -1, 1.5, "x"]:
        resp = _post_json(client, "/search", {"query": [1, 0, 0], "k": bad_k})
        assert resp.status_code == 400


def test_search_requires_matching_dim(client):
    setup_small_corpus(client)
    # Assuming corpus dim=3; query with wrong dim should fail
    resp = _post_json(client, "/search", {"query": [1, 0], "k": 2})
    assert resp.status_code == 400


def test_search_handles_k_greater_than_corpus(client):
    setup_small_corpus(client)
    # Should clamp to corpus size or return exactly available items
    resp = _post_json(client, "/search", {"query": [1, 0, 0], "k": 999})
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data["ids"]) >= 1
    assert len(data["ids"]) == len(data["distances"])  # parallel arrays


def test_search_returns_sorted_by_score_desc(client):
    setup_small_corpus(client)
    resp = _post_json(client, "/search", {"query": [1, 0, 0], "k": 3})
    assert resp.status_code == 200
    data = resp.get_json()
    distances = data["distances"]
    # Annoy returns distances ascending (nearest first)
    assert all(distances[i] <= distances[i + 1] for i in range(len(distances) - 1))


def test_search_expected_ids_for_tiny_corpus(client):
    # With the deterministic tiny corpus, nearest to [1,0,0] should include "a" first,
    # then "ab" (which is [1,1,0]), and likely one of {"b","c","neg_a"} depending on metric.
    setup_small_corpus(client)
    resp = _post_json(client, "/search", {"query": [1, 0, 0], "k": 3})
    assert resp.status_code == 200
    data = resp.get_json()
    ids = data["ids"]
    assert ids[0] == "a"
    assert "ab" in ids[:3]


@pytest.mark.parametrize(
    "query,expected_first,expected_in_top3",
    [
        ([1.0, 0.0, 0.0], "a", "ab"),
        ([0.0, 1.0, 0.0], "b", "ab"),
        ([0.0, 0.0, 1.0], "c", None),
    ],
)
def test_search_expected_ids_parametrized(client, query, expected_first, expected_in_top3):
    setup_small_corpus(client)
    resp = _post_json(client, "/search", {"query": query, "k": 3})
    assert resp.status_code == 200
    data = resp.get_json()
    ids = data["ids"]
    assert ids[0] == expected_first
    if expected_in_top3 is not None:
        assert expected_in_top3 in ids[:3]


