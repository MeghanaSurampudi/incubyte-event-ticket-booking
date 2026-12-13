import os
import tempfile
import pytest

_fd, _db_path = tempfile.mkstemp(suffix=".db")
os.environ["DATABASE_URL"] = "sqlite:///" + _db_path

from app.db.session import Base, engine
from app.main import app
Base.metadata.create_all(bind=engine)

@pytest.fixture()
def client():
    from fastapi.testclient import TestClient
    with TestClient(app) as test_client:
        yield test_client
