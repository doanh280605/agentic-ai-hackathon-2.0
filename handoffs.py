"""Local handoff and save state for the Shopkeeper demo."""

import hashlib
import hmac
import json
import os
import secrets
import sqlite3
import tempfile
import time
import uuid
from contextlib import closing, contextmanager
from pathlib import Path


STATE_DIR = Path(__file__).resolve().parent / ".cognee_data" / "shopkeeper"
AGENT_HOURS = 24


@contextmanager
def database():
    STATE_DIR.mkdir(parents=True, exist_ok=True, mode=0o700)
    with closing(sqlite3.connect(STATE_DIR / "handoffs.sqlite3")) as connection, connection:
        connection.row_factory = sqlite3.Row
        connection.execute("""
            CREATE TABLE IF NOT EXISTS handoffs (
                id TEXT PRIMARY KEY, owner_hash TEXT NOT NULL, agent_hash TEXT NOT NULL,
                expires INTEGER NOT NULL, context TEXT NOT NULL, draft TEXT,
                revision INTEGER NOT NULL DEFAULT 0, saved INTEGER NOT NULL DEFAULT 0
            )
        """)
        connection.execute("CREATE TABLE IF NOT EXISTS saved_lessons (commit_sha TEXT PRIMARY KEY, checkpoint TEXT NOT NULL)")
        yield connection


def access_path(incident_id):
    return STATE_DIR / f"agent-{uuid.UUID(incident_id).hex}.json"


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def create_handoff(context, port):
    incident_id = uuid.uuid4().hex
    owner_token = secrets.token_urlsafe(32)
    agent_token = secrets.token_urlsafe(32)
    expires = int(time.time()) + AGENT_HOURS * 3600
    with database() as connection:
        with tempfile.NamedTemporaryFile(mode="w", dir=STATE_DIR, delete=False) as file:
            json.dump({"token": agent_token, "port": port}, file)
        try:
            os.replace(file.name, access_path(incident_id))
            connection.execute(
                "INSERT INTO handoffs (id, owner_hash, agent_hash, expires, context) VALUES (?, ?, ?, ?, ?)",
                (incident_id, token_hash(owner_token), token_hash(agent_token), expires, json.dumps(context)),
            )
        finally:
            Path(file.name).unlink(missing_ok=True)
    return incident_id, owner_token


def get_handoff(incident_id, token, *, agent=False):
    with database() as connection:
        row = connection.execute("SELECT * FROM handoffs WHERE id = ?", (incident_id,)).fetchone()
    if row is None or not hmac.compare_digest(row["agent_hash" if agent else "owner_hash"], token_hash(token)):
        return None
    if agent and (row["saved"] or row["expires"] <= time.time()):
        return None
    return {
        "context": json.loads(row["context"]),
        "draft": json.loads(row["draft"]) if row["draft"] else None,
        "revision": row["revision"],
        "saved": bool(row["saved"]),
        "expired": row["expires"] <= time.time(),
    }


def set_draft(incident_id, draft):
    with database() as connection:
        connection.execute(
            "UPDATE handoffs SET draft = ?, revision = revision + 1 WHERE id = ?",
            (json.dumps(draft), incident_id),
        )


def finish_handoff(incident_id):
    with database() as connection:
        connection.execute("UPDATE handoffs SET saved = 1 WHERE id = ?", (incident_id,))
    access_path(incident_id).unlink(missing_ok=True)


def saved_checkpoint(commit):
    with database() as connection:
        row = connection.execute("SELECT checkpoint FROM saved_lessons WHERE commit_sha = ?", (commit,)).fetchone()
    return row["checkpoint"] if row else None


def finish_lesson(commit, checkpoint):
    with database() as connection:
        connection.execute("INSERT OR IGNORE INTO saved_lessons (commit_sha, checkpoint) VALUES (?, ?)", (commit, checkpoint))
