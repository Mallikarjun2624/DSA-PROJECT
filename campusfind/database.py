"""SQLite persistence layer backing CampusFind's custom DSA structures."""

from __future__ import annotations

import sqlite3
from typing import List

from dsa.models import ClaimRequest, ItemRecord


class Database:
    """Thin SQLite wrapper used purely for durable storage across restarts."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS items (
                    item_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    location TEXT NOT NULL,
                    date TEXT NOT NULL,
                    report_type TEXT NOT NULL CHECK(report_type IN ('lost', 'found')),
                    status TEXT NOT NULL DEFAULT 'active' CHECK(status IN ('active', 'claimed', 'returned')),
                    reporter_alias TEXT DEFAULT 'Campus User',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS claims (
                    claim_id TEXT PRIMARY KEY,
                    item_id TEXT NOT NULL,
                    item_name TEXT NOT NULL,
                    claimant_alias TEXT NOT NULL,
                    proof_note TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending', 'approved', 'rejected')),
                    submitted_at TEXT NOT NULL,
                    reviewed_at TEXT DEFAULT '',
                    reviewer_note TEXT DEFAULT ''
                );

                CREATE TABLE IF NOT EXISTS deleted_stack (
                    seq_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL,
                    description TEXT DEFAULT '',
                    location TEXT NOT NULL,
                    date TEXT NOT NULL,
                    report_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    reporter_alias TEXT DEFAULT 'Campus User',
                    created_at TEXT NOT NULL
                );
                """
            )

    def count_items(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM items").fetchone()
            return int(row["cnt"]) if row else 0

    # ---- Items CRUD ----
    def insert_item(self, record: ItemRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO items
                (item_id, name, category, description, location, date, report_type, status, reporter_alias, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.item_id,
                    record.name,
                    record.category,
                    record.description,
                    record.location,
                    record.date,
                    record.report_type,
                    record.status,
                    record.reporter_alias,
                    record.created_at,
                ),
            )

    def update_item(self, record: ItemRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE items
                SET name=?, category=?, description=?, location=?, date=?,
                    report_type=?, status=?, reporter_alias=?
                WHERE item_id=?
                """,
                (
                    record.name,
                    record.category,
                    record.description,
                    record.location,
                    record.date,
                    record.report_type,
                    record.status,
                    record.reporter_alias,
                    record.item_id,
                ),
            )

    def delete_item(self, item_id: str) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM items WHERE item_id=?", (item_id,))

    def fetch_all_items(self) -> List[ItemRecord]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM items ORDER BY created_at ASC, item_id ASC").fetchall()
            return [ItemRecord.from_dict(dict(r)) for r in rows]

    # ---- Claims ----
    def insert_claim(self, claim: ClaimRequest) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO claims
                (claim_id, item_id, item_name, claimant_alias, proof_note, status, submitted_at, reviewed_at, reviewer_note)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    claim.claim_id,
                    claim.item_id,
                    claim.item_name,
                    claim.claimant_alias,
                    claim.proof_note,
                    claim.status,
                    claim.submitted_at,
                    claim.reviewed_at,
                    claim.reviewer_note,
                ),
            )

    def update_claim(self, claim: ClaimRequest) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE claims
                SET status=?, reviewed_at=?, reviewer_note=?
                WHERE claim_id=?
                """,
                (claim.status, claim.reviewed_at, claim.reviewer_note, claim.claim_id),
            )

    def fetch_all_claims(self) -> List[ClaimRequest]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM claims ORDER BY submitted_at ASC, claim_id ASC").fetchall()
            return [ClaimRequest.from_dict(dict(r)) for r in rows]

    # ---- Deleted Stack (LIFO persistence) ----
    def push_deleted_stack(self, record: ItemRecord) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO deleted_stack
                (item_id, name, category, description, location, date, report_type, status, reporter_alias, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.item_id,
                    record.name,
                    record.category,
                    record.description,
                    record.location,
                    record.date,
                    record.report_type,
                    record.status,
                    record.reporter_alias,
                    record.created_at,
                ),
            )

    def pop_deleted_stack(self, item_id: str) -> None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT seq_id FROM deleted_stack WHERE item_id=? ORDER BY seq_id DESC LIMIT 1",
                (item_id,),
            ).fetchone()
            if row:
                conn.execute("DELETE FROM deleted_stack WHERE seq_id=?", (row["seq_id"],))

    def fetch_deleted_stack(self) -> List[ItemRecord]:
        """Return deleted items oldest->newest so engine.undo_stack.push restores LIFO order."""
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM deleted_stack ORDER BY seq_id ASC").fetchall()
            return [ItemRecord.from_dict(dict(r)) for r in rows]
