"""Regression tests for SQLite PRAGMA statements (issue #199)."""

from cs50 import SQL


def test_pragma_returns_rows_and_updates_settings(tmp_path):
    db_path = tmp_path / "pragma.db"
    db_path.touch()
    db = SQL(f"sqlite:///{db_path}")

    db.execute("CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)")

    mode_rows = db.execute("PRAGMA journal_mode")
    assert isinstance(mode_rows, list)
    assert len(mode_rows) == 1
    assert "journal_mode" in mode_rows[0]

    info_rows = db.execute("PRAGMA table_info(items)")
    assert [row["name"] for row in info_rows] == ["id", "name"]

    wal_rows = db.execute("PRAGMA journal_mode=WAL")
    assert wal_rows == [{"journal_mode": "wal"}]

    # Non-row-returning PRAGMA returns True and takes effect outside a transaction
    assert db.execute("PRAGMA foreign_keys = OFF") is True
    assert db.execute("PRAGMA foreign_keys") == [{"foreign_keys": 0}]
    assert db.execute("PRAGMA foreign_keys = ON") is True
    assert db.execute("PRAGMA foreign_keys") == [{"foreign_keys": 1}]


def test_pragma_inside_explicit_transaction_does_not_clobber_autocommit(tmp_path):
    db_path = tmp_path / "tx.db"
    db_path.touch()
    db = SQL(f"sqlite:///{db_path}")

    db.execute("CREATE TABLE t (x INTEGER)")
    db.execute("BEGIN")
    rows = db.execute("PRAGMA table_info(t)")
    assert [row["name"] for row in rows] == ["x"]
    db.execute("INSERT INTO t (x) VALUES (?)", 42)
    db.execute("ROLLBACK")
    assert db.execute("SELECT * FROM t") == []
