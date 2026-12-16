from pathlib import Path

import pytest
from backend.app import app
from backend import database

@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    test_db = tmp_path / "test_tasks.db"
    monkeypatch.setattr(database, "DB_PATH", test_db)

    database.create_table()
    app.config['TESTING'] = True

    with app.test_client() as client:
        yield client

@pytest.fixture
def valid_task_payload():
    return {
        "name": "Buy groceries",
        "description": "Milk, eggs, bread",
        "date": "2026-12-25",
        "urgencies": ["soon"],
        "done": False
    }