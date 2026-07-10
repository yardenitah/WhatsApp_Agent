# tests/test_db.py
import db


def test_save_and_get_phone_numbers_by_date(monkeypatch, tmp_path):
    test_db_path = tmp_path / "test_assistant.db"
    monkeypatch.setattr(db, "DB_PATH", str(test_db_path))
    db.init_db()

    db.add_phone_numbers(["0501234567", "0507654321"], "2026-07-08")

    saved_numbers = db.get_phone_numbers_by_date("2026-07-08")

    assert saved_numbers == ["0501234567", "0507654321"]
