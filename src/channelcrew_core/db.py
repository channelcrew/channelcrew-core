"""Local SQLite database shared by the ChannelCrew projects.

Core owns `posts`, `post_stats`, `events` and `state`. A project adds its own tables with add_schema().
"""

from __future__ import annotations

import json
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

from .safety import make_private

SCHEMA = """
CREATE TABLE IF NOT EXISTS posts (
  id INTEGER PRIMARY KEY AUTOINCREMENT, project TEXT NOT NULL, item_id TEXT NOT NULL,
  channel TEXT NOT NULL, platform TEXT NOT NULL, remote_id TEXT, url TEXT, posted_at REAL NOT NULL,
  views INTEGER DEFAULT 0, likes INTEGER DEFAULT 0, comments INTEGER DEFAULT 0, metrics_at REAL,
  UNIQUE (project, item_id, channel, platform)
);
CREATE TABLE IF NOT EXISTS post_stats (
  post_id INTEGER, ts REAL, views INTEGER, likes INTEGER, comments INTEGER
);
CREATE INDEX IF NOT EXISTS post_stats_post ON post_stats(post_id, ts);
CREATE TABLE IF NOT EXISTS events (ts REAL, agent TEXT, kind TEXT, ref TEXT, detail TEXT);
CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT);
"""


class DB:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.conn = sqlite3.connect(str(self.path), timeout=30)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.executescript(SCHEMA)
        make_private(self.path)

    def __enter__(self) -> "DB":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def close(self) -> None:
        self.conn.close()

    def add_schema(self, sql: str) -> None:
        """Create a project's own tables (use CREATE TABLE IF NOT EXISTS)."""
        self.conn.executescript(sql)

    @contextmanager
    def tx(self):
        try:
            yield self.conn
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

    def q(self, sql: str, args: tuple = ()) -> list[sqlite3.Row]:
        return list(self.conn.execute(sql, args))

    def one(self, sql: str, args: tuple = ()):
        return self.conn.execute(sql, args).fetchone()

    def x(self, sql: str, args: tuple = ()) -> int:
        with self.tx() as conn:
            return conn.execute(sql, args).lastrowid

    def log(self, agent: str, kind: str, ref: str = "", detail=None) -> None:
        text = detail if isinstance(detail, str) else json.dumps(detail or {}, ensure_ascii=False)
        self.x("INSERT INTO events VALUES (?,?,?,?,?)", (time.time(), agent, kind, str(ref), text[:4000]))

    def add_post(self, project: str, item_id, channel: str, platform: str, remote_id: str = "",
                 url: str = "", posted_at: float | None = None) -> int:
        """Record a post. The same item on the same channel and platform twice is an error."""
        return self.x("INSERT INTO posts (project,item_id,channel,platform,remote_id,url,posted_at) "
                      "VALUES (?,?,?,?,?,?,?)",
                      (project, str(item_id), channel, platform, remote_id, url,
                       time.time() if posted_at is None else posted_at))

    def get_state(self, key: str, default=None):
        row = self.one("SELECT value FROM state WHERE key=?", (key,))
        return json.loads(row["value"]) if row else default

    def set_state(self, key: str, value) -> None:
        self.x("INSERT INTO state VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
               (key, json.dumps(value)))
