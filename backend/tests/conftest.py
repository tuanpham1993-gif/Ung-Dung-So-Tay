import pytest
from fastapi.testclient import TestClient

from app.api.deps import get_auth_repository
from app.main import app
from tests.fakes import FakeAuthRepository


@pytest.fixture
def repo() -> FakeAuthRepository:
    return FakeAuthRepository()


@pytest.fixture
def client(repo) -> TestClient:
    app.dependency_overrides[get_auth_repository] = lambda: repo
    yield TestClient(app)
    app.dependency_overrides.clear()
