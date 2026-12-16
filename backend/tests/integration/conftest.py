"""Fixture chạy trên Postgres thật. Bỏ qua nếu không đặt TEST_DATABASE_URL.

CHỈ trỏ TEST_DATABASE_URL vào DB thử: mỗi test dọn sạch mọi bảng sau khi chạy.
"""

import os
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.database import get_db
from app.main import app
from app.models import Base

URL = os.environ.get("TEST_DATABASE_URL")
PWD = "matkhau-dai-8"


def pytest_collection_modifyitems(config, items):
    if URL:
        return
    skip = pytest.mark.skip(reason="Chưa đặt TEST_DATABASE_URL")
    for item in items:
        if "integration" in str(item.fspath):
            item.add_marker(skip)


@pytest.fixture
def engine():
    eng = create_engine(URL)
    yield eng
    names = ", ".join(t.name for t in Base.metadata.sorted_tables)
    with eng.begin() as conn:
        conn.execute(text(f"TRUNCATE {names} RESTART IDENTITY CASCADE"))
    eng.dispose()


@pytest.fixture
def session_factory(engine):
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


@pytest.fixture
def pg_client(session_factory):
    def override():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    app.dependency_overrides.clear()


def bearer(token: str, household_id: int | None = None) -> dict:
    headers = {"Authorization": f"Bearer {token}"}
    if household_id is not None:
        headers["X-Household-Id"] = str(household_id)
    return headers


@pytest.fixture
def new_owner(pg_client):
    """Tạo một hộ mới và trả về headers của chủ nhà: new_owner('Tên nhà') -> (headers, household_id)."""

    def make(name: str = "Nha thu"):
        phone = "09" + uuid.uuid4().hex[:8]
        tokens = pg_client.post(
            "/api/v1/auth/register",
            json={"household_name": name, "display_name": "Chu", "phone": phone, "password": PWD},
        ).json()
        me = pg_client.get("/api/v1/auth/me", headers=bearer(tokens["access_token"])).json()
        hid = me["memberships"][0]["household_id"]
        return bearer(tokens["access_token"], hid), hid

    return make
