from flask import Blueprint, jsonify, request
from http import HTTPStatus
import numpy as np
from .vector_store import vector_store

bp = Blueprint("main", __name__)


@bp.get("/health")
def health():
    return jsonify(status="ok"), 200


@bp.post("/vectors/generate")
def generate_vectors():
    payload = request.get_json(silent=True) or {}
    try:
        num_vectors = int(payload.get("num_vectors", 10000))
        dim = int(payload.get("dim", 512))
        seed = payload.get("seed")
        if seed is not None:
            seed = int(seed)
        shape = vector_store.generate(num_vectors=num_vectors, dim=dim, seed=seed)
        return jsonify(status="ok", shape=list(shape)), HTTPStatus.CREATED
    except (ValueError, TypeError) as e:
        return jsonify(error=str(e)), HTTPStatus.BAD_REQUEST


@bp.post("/vectors/load")
def load_vectors():
    payload = request.get_json(silent=True) or {}
    vectors_path = payload.get("vectors_path")
    if not vectors_path:
        return jsonify(error="vectors_path is required"), HTTPStatus.BAD_REQUEST
    try:
        shape = vector_store.load_from_npy(vectors_path)
        return jsonify(status="ok", shape=list(shape)), HTTPStatus.CREATED
    except (FileNotFoundError, ValueError) as e:
        return jsonify(error=str(e)), HTTPStatus.BAD_REQUEST


@bp.post("/search")
def search_vectors():
    payload = request.get_json(silent=True) or {}
    query = payload.get("query")
    k = payload.get("k", 5)
    if query is None:
        return jsonify(error="query is required"), HTTPStatus.BAD_REQUEST
    try:
        query_vec = np.asarray(query, dtype=np.float32)
        k = int(k)
        # Placeholder behavior: return 501 until implemented
        return jsonify(error="search not implemented"), HTTPStatus.NOT_IMPLEMENTED
    except (ValueError, TypeError):
        return jsonify(error="invalid query or k"), HTTPStatus.BAD_REQUEST


