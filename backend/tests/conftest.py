import os
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from fastapi.testclient import TestClient

_database = TemporaryDirectory(prefix="schemesathi-test-")
os.environ["DATABASE_URL"] = f"sqlite:///{Path(_database.name) / 'test.sqlite3'}"
os.environ["APP_ENV"] = "development"

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client
