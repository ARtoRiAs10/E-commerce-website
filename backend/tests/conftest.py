import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient

import app as shop


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("ADMIN_TOKEN", "adm-test")
    shop.ADMIN_TOKEN = "adm-test"
    application = shop.create_app(str(tmp_path / "shop.db"))
    with TestClient(application) as c:
        yield c
