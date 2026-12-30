import pytest

from server.app import create_app


@pytest.fixture
def client(tmp_path):
    database = tmp_path / "test.db"
    app = create_app(
        {"TESTING": True, "DATABASE": str(database), "ADMIN_TOKEN": "test-token"}
    )
    return app.test_client()


@pytest.fixture
def admin_headers():
    return {"X-Admin-Token": "test-token"}
