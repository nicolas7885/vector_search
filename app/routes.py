from flask import Blueprint, jsonify

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    return jsonify(message="Hello, World!"), 200


@bp.get("/health")
def health():
    return jsonify(status="ok"), 200


