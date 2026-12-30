import os
import tempfile
from pathlib import Path

# Must be set before the app is imported, so tests never touch your real database.
# TEST_DATABASE_URL points the tests at an empty, disposable database instead.
os.environ["DATABASE_URL"] = os.getenv(
    "TEST_DATABASE_URL", f"sqlite:///{Path(tempfile.mkdtemp()) / 'test.db'}"
)

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as test_client:
        yield test_client
