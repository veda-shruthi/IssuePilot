"""Keep submissions and their routing results in a local SQLite file."""
import json
import sqlite3
from contextlib import closing

SCHEMA = """
CREATE TABLE IF NOT EXISTS issues (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    priority TEXT NOT NULL,
    result TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
)
"""


def initialize(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute(SCHEMA)


def create_issue(path, title, description, priority, predict):
    with closing(sqlite3.connect(path)) as db, db:
        # Serialize the history read and insert so simultaneous duplicates see prior writes.
        db.execute("BEGIN IMMEDIATE")
        db.row_factory = sqlite3.Row
        history = db.execute(
            "SELECT id, title, description FROM issues ORDER BY id DESC LIMIT 100"
        ).fetchall()
        result = predict(history)
        cursor = db.execute(
            "INSERT INTO issues(title, description, priority, result) VALUES (?, ?, ?, ?)",
            (title, description, priority, json.dumps(result)),
        )
        return {"id": cursor.lastrowid, **result}


def recent_issues(path):
    with closing(sqlite3.connect(path)) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute(
            "SELECT id, title, priority, created_at, result FROM issues ORDER BY id DESC LIMIT 25"
        ).fetchall()
        return [{**dict(row), "result": json.loads(row["result"])} for row in rows]
