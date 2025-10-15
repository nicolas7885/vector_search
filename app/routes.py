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
        # Prepare Annoy index (stubbed build; actual algorithm to be implemented later)
        vector_store.build_index(
            n_trees=payload.get("n_trees"), metric=payload.get("metric")
        )
        return jsonify(status="ok", shape=list(shape)), HTTPStatus.CREATED
    except (ValueError, TypeError) as e:
        return jsonify(error=str(e)), HTTPStatus.BAD_REQUEST


@bp.post("/vectors/load")
def load_vectors():
    payload = request.get_json(silent=True) or {}
    vectors_path = payload.get("vectors_path")
    ids_path = payload.get("ids_path")
    if not vectors_path:
        return jsonify(error="vectors_path is required"), HTTPStatus.BAD_REQUEST
    try:
        shape = vector_store.load_from_npy(vectors_path, ids_path)
        # Rebuild Annoy index with optional params
        vector_store.build_index(
            n_trees=payload.get("n_trees"), metric=payload.get("metric")
        )
        return jsonify(status="ok", shape=list(shape)), HTTPStatus.CREATED
    except (FileNotFoundError, ValueError) as e:
        return jsonify(error=str(e)), HTTPStatus.BAD_REQUEST


@bp.post("/search")
def search_vectors():
    payload = request.get_json(silent=True) or {}
    query = payload.get("query")
    k_value = payload.get("k", 5)
    if query is None:
        return jsonify(error="query is required"), HTTPStatus.BAD_REQUEST
    try:
        query_vec = np.asarray(query, dtype=np.float32)
        if query_vec.ndim != 1:
            return jsonify(error="query must be a 1D vector"), HTTPStatus.BAD_REQUEST
        # Strictly require integer k
        if not isinstance(k_value, int):
            return jsonify(error="k must be an integer > 0"), HTTPStatus.BAD_REQUEST
        k = int(k_value)
        if k <= 0:
            return jsonify(error="k must be a positive integer"), HTTPStatus.BAD_REQUEST
        ids, distances = vector_store.search(query_vec, k)
        return jsonify(ids=ids, distances=distances), HTTPStatus.OK
    except (ValueError, TypeError):
        return jsonify(error="invalid query or k"), HTTPStatus.BAD_REQUEST


