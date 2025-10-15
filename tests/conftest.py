import pytest
from app import create_app
from app.vector_store import vector_store


@pytest.fixture()
def app():
    app = create_app()
    app.config.update(TESTING=True)
    # Reset global vector store between tests to avoid cross-test state
    vector_store.clear()
    return app


@pytest.fixture()
def client(app):
    return app.test_client()

