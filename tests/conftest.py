
import pytest

from fastapi.testclient import TestClient

import app.database as database
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    """
    Create a separate temporary database for every test.
    The development database nestack.db remains untouched.
    """

    test_database = tmp_path / "test_nestack.db"

    # Redirect database operations to the temporary database.
    monkeypatch.setattr(database, "DB_PATH", test_database)

    # Create the tables in the temporary database.
    database.init_db()

    # Provide a test client for API requests.
    with TestClient(app) as test_client:
        yield test_client
