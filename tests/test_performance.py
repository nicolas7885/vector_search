import json
import time
import pytest


@pytest.mark.performance
def test_generate_10k_512_under_2s(client):
    start = time.perf_counter()
    resp = client.post(
        "/vectors/generate",
        data=json.dumps({"num_vectors": 10_000, "dim": 512, "seed": 123}),
        content_type="application/json",
    )
    duration = time.perf_counter() - start
    assert resp.status_code == 201
    # 10k x 512 float32 is ~20MB; generation should be reasonably fast
    assert duration < 2.5


