import os

os.environ["POSTGRES_DB"] = "crewsync_test"
os.environ["COOKIE_SECURE"] = "false"

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from app.core.config import settings
from app.core.database import engine
from app.main import app
from app.services import auth


@pytest.fixture(scope="session", autouse=True)
def test_database():
    admin = create_engine(
        settings.database_url.set(database="postgres"), isolation_level="AUTOCOMMIT"
    )
    with admin.connect() as connection:
        connection.execute(text("DROP DATABASE IF EXISTS crewsync_test WITH (FORCE)"))
        connection.execute(text("CREATE DATABASE crewsync_test"))
    admin.dispose()
    command.upgrade(Config("alembic.ini"), "head")


@pytest.fixture(autouse=True)
def empty_tables(test_database):
    with engine.begin() as connection:
        connection.execute(text("TRUNCATE users CASCADE"))


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def codes(monkeypatch):
    sent = {}
    monkeypatch.setattr(auth, "send_code", sent.__setitem__)
    monkeypatch.setattr(auth, "validate_email", lambda email, **options: None)
    return sent