import os
import sqlite3
import stat

import pytest


def test_same_item_cannot_be_posted_twice(db):
    db.add_post("clips", 1, "main", "youtube")
    db.add_post("clips", 1, "main", "instagram")
    db.add_post("lessons", 1, "main", "youtube")
    with pytest.raises(sqlite3.IntegrityError):
        db.add_post("clips", 1, "main", "youtube")
    assert db.one("SELECT COUNT(*) n FROM posts")["n"] == 3


def test_state_log_and_project_tables(db):
    assert db.get_state("x", 5) == 5
    db.set_state("x", [1])
    db.set_state("x", {"a": 2})
    assert db.get_state("x") == {"a": 2}
    db.log("test", "note", 7, {"ok": True})
    assert db.one("SELECT ref, detail FROM events")["detail"] == '{"ok": true}'
    db.add_schema("CREATE TABLE IF NOT EXISTS extra (id INTEGER)")
    assert db.q("SELECT * FROM extra") == []


@pytest.mark.skipif(os.name != "posix", reason="file modes are a Linux/macOS feature")
def test_database_is_private(db):
    assert stat.S_IMODE(db.path.stat().st_mode) == 0o600
