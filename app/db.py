"""SQLite storage layer. DB path comes from QSEC_DB (default data/qmail.db)."""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    expires_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS qkd_keys (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    wrapped_key BLOB NOT NULL,          -- AES-GCM(master_key, qkd_key)
    qubits_sent INTEGER NOT NULL,
    sifted_bits INTEGER NOT NULL,
    qber REAL NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS mails (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_id INTEGER NOT NULL REFERENCES users(id),
    recipient_id INTEGER NOT NULL REFERENCES users(id),
    key_id INTEGER NOT NULL REFERENCES qkd_keys(id),
    payload BLOB NOT NULL,              -- AES-GCM({subject, body})
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS attachments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mail_id INTEGER NOT NULL REFERENCES mails(id),
    filename_enc BLOB NOT NULL,
    data BLOB NOT NULL,
    size INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_mails_recipient ON mails(recipient_id);
CREATE INDEX IF NOT EXISTS idx_mails_sender ON mails(sender_id);
"""


def db_path() -> str:
    return os.environ.get("QSEC_DB", str(BASE_DIR / "data" / "qmail.db"))


@contextmanager
def connect():
    Path(db_path()).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path())
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with connect() as conn:
        conn.executescript(SCHEMA)


def load_master_key() -> bytes:
    """Master key wraps QKD keys at rest. From QSEC_MASTER_KEY (hex) or a
    generated file next to the database."""
    env = os.environ.get("QSEC_MASTER_KEY")
    if env:
        return bytes.fromhex(env)
    path = Path(db_path()).parent / "master.key"
    if path.exists():
        return bytes.fromhex(path.read_text().strip())
    path.parent.mkdir(parents=True, exist_ok=True)
    key = os.urandom(32)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(key.hex())
    return key
