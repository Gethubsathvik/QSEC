"""Quantum Secure Email - FastAPI application.

Flow: sign up / log in -> compose (BB84 key generated per mail, subject/body/
attachment encrypted with AES-256-GCM) -> recipient views inbox -> clicks
'Decrypt Message' / 'Download file' to decrypt on demand.
"""
import json
import re
import secrets
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import crypto, db, qkd

MAX_ATTACHMENT = 5 * 1024 * 1024
SESSION_HOURS = 12
USERNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{3,32}$")
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

_master_key: Optional[bytes] = None


def master_key() -> bytes:
    global _master_key
    if _master_key is None:
        _master_key = db.load_master_key()
    return _master_key


@asynccontextmanager
async def lifespan(_app):
    db.init_db()
    master_key()
    yield


app = FastAPI(title="Quantum Secure Email", version="1.0.0", lifespan=lifespan)


# ---------------------------------------------------------------- auth ----
class Credentials(BaseModel):
    username: str
    password: str


def _now() -> datetime:
    return datetime.now(timezone.utc)


def current_user(authorization: Optional[str] = Header(None)) -> dict:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "Not authenticated")
    token_hash = crypto.hash_token(authorization[7:].strip())
    with db.connect() as conn:
        row = conn.execute(
            "SELECT u.id, u.username, s.expires_at FROM sessions s "
            "JOIN users u ON u.id = s.user_id WHERE s.token_hash = ?", (token_hash,)
        ).fetchone()
        if not row or datetime.fromisoformat(row["expires_at"]) < _now():
            raise HTTPException(401, "Session expired - please log in again")
        return {"id": row["id"], "username": row["username"]}


@app.post("/api/signup", status_code=201)
def signup(c: Credentials):
    if not USERNAME_RE.match(c.username):
        raise HTTPException(422, "Username must be 3-32 chars: letters, digits, _ . -")
    if len(c.password) < 8:
        raise HTTPException(422, "Password must be at least 8 characters")
    with db.connect() as conn:
        if conn.execute("SELECT 1 FROM users WHERE username = ?", (c.username,)).fetchone():
            raise HTTPException(409, "Username already taken")
        conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                     (c.username, crypto.hash_password(c.password)))
    return {"message": "Account created"}


@app.post("/api/login")
def login(c: Credentials):
    with db.connect() as conn:
        row = conn.execute("SELECT id, username, password_hash FROM users WHERE username = ?",
                           (c.username,)).fetchone()
        # Verify against a dummy hash when user is unknown to keep timing similar.
        stored = row["password_hash"] if row else crypto.hash_password("dummy-password")
        if not crypto.verify_password(c.password, stored) or not row:
            raise HTTPException(401, "Invalid username or password")
        token = secrets.token_urlsafe(32)
        expires = (_now() + timedelta(hours=SESSION_HOURS)).isoformat()
        conn.execute("INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
                     (crypto.hash_token(token), row["id"], expires))
    return {"token": token, "username": row["username"]}


@app.post("/api/logout")
def logout(authorization: Optional[str] = Header(None), user: dict = Depends(current_user)):
    with db.connect() as conn:
        conn.execute("DELETE FROM sessions WHERE token_hash = ?",
                     (crypto.hash_token(authorization[7:].strip()),))
    return {"message": "Logged out"}


@app.get("/api/users")
def list_users(user: dict = Depends(current_user)):
    with db.connect() as conn:
        rows = conn.execute("SELECT username FROM users WHERE id != ? ORDER BY username",
                            (user["id"],)).fetchall()
    return [r["username"] for r in rows]


# ----------------------------------------------------------------- QKD ----
@app.get("/api/qkd/demo")
def qkd_demo(eavesdropper: bool = False, user: dict = Depends(current_user)):
    """Run BB84 and report statistics (never returns key material)."""
    try:
        res = qkd.run_bb84(eavesdropper=eavesdropper)
    except qkd.EavesdropperDetected as exc:
        return {"status": "aborted", "reason": str(exc), "qber": round(exc.qber, 4)}
    return {"status": "key_established", **res.summary()}


# --------------------------------------------------------------- mail ----
def _store_key(conn, res: qkd.QKDResult) -> int:
    wrapped = crypto.encrypt(master_key(), res.key, aad=b"qkd-key")
    cur = conn.execute(
        "INSERT INTO qkd_keys (wrapped_key, qubits_sent, sifted_bits, qber) VALUES (?,?,?,?)",
        (wrapped, res.qubits_sent, res.sifted_len, res.qber))
    return cur.lastrowid


def _load_key(conn, key_id: int) -> bytes:
    row = conn.execute("SELECT wrapped_key FROM qkd_keys WHERE id = ?", (key_id,)).fetchone()
    if not row:
        raise HTTPException(500, "Key missing")
    return crypto.decrypt(master_key(), row["wrapped_key"], aad=b"qkd-key")


@app.post("/api/mails", status_code=201)
async def compose(
    to: str = Form(...),
    subject: str = Form(""),
    body: str = Form(""),
    simulate_eavesdropper: bool = Form(False),
    file: Optional[UploadFile] = File(None),
    user: dict = Depends(current_user),
):
    if not body.strip() and not (file and file.filename):
        raise HTTPException(422, "Message body or attachment required")
    with db.connect() as conn:
        rcpt = conn.execute("SELECT id FROM users WHERE username = ?", (to,)).fetchone()
    if not rcpt:
        raise HTTPException(404, f"Recipient '{to}' not found")

    file_bytes = None
    if file and file.filename:
        file_bytes = await file.read()
        if len(file_bytes) > MAX_ATTACHMENT:
            raise HTTPException(413, "Attachment exceeds 5 MB limit")

    # 1. Quantum key generation (BB84). Abort + discard if an eavesdropper is detected.
    try:
        res = qkd.run_bb84(eavesdropper=simulate_eavesdropper)
    except qkd.EavesdropperDetected as exc:
        raise HTTPException(409, {"error": "eavesdropper_detected", "qber": round(exc.qber, 4),
                                  "message": "Quantum channel compromised - key discarded, "
                                             "message NOT sent."})

    # 2. Encrypt and store.
    with db.connect() as conn:
        key_id = _store_key(conn, res)
        payload = crypto.encrypt(res.key, json.dumps({"subject": subject, "body": body}).encode())
        cur = conn.execute(
            "INSERT INTO mails (sender_id, recipient_id, key_id, payload) VALUES (?,?,?,?)",
            (user["id"], rcpt["id"], key_id, payload))
        mail_id = cur.lastrowid
        if file_bytes is not None:
            conn.execute(
                "INSERT INTO attachments (mail_id, filename_enc, data, size) VALUES (?,?,?,?)",
                (mail_id, crypto.encrypt(res.key, file.filename.encode()),
                 crypto.encrypt(res.key, file_bytes), len(file_bytes)))
    return {"id": mail_id, "message": "Encrypted with quantum-generated key and sent",
            "qkd": res.summary()}


def _list(conn, where: str, uid: int, other_col: str):
    rows = conn.execute(
        f"SELECT m.id, m.created_at, u.username AS other, "
        f"(SELECT COUNT(*) FROM attachments a WHERE a.mail_id = m.id) AS attachments, "
        f"length(m.payload) AS size FROM mails m JOIN users u ON u.id = m.{other_col} "
        f"WHERE {where} = ? ORDER BY m.id DESC", (uid,)).fetchall()
    return [dict(r, encrypted=True) for r in rows]


@app.get("/api/mails/inbox")
def inbox(user: dict = Depends(current_user)):
    with db.connect() as conn:
        return _list(conn, "m.recipient_id", user["id"], "sender_id")


@app.get("/api/mails/sent")
def sent(user: dict = Depends(current_user)):
    with db.connect() as conn:
        return _list(conn, "m.sender_id", user["id"], "recipient_id")


def _get_mail_for(conn, mail_id: int, user_id: int):
    """Only sender or recipient may touch a mail (404 otherwise, no leak)."""
    row = conn.execute("SELECT * FROM mails WHERE id = ? AND (sender_id = ? OR recipient_id = ?)",
                       (mail_id, user_id, user_id)).fetchone()
    if not row:
        raise HTTPException(404, "Mail not found")
    return row


@app.post("/api/mails/{mail_id}/decrypt")
def decrypt_mail(mail_id: int, user: dict = Depends(current_user)):
    with db.connect() as conn:
        mail = _get_mail_for(conn, mail_id, user["id"])
        key = _load_key(conn, mail["key_id"])
        try:
            content = json.loads(crypto.decrypt(key, mail["payload"]))
        except crypto.DecryptionError as exc:
            raise HTTPException(422, str(exc))
        att = conn.execute("SELECT id, filename_enc, size FROM attachments WHERE mail_id = ?",
                           (mail_id,)).fetchone()
        attachment = None
        if att:
            attachment = {"filename": crypto.decrypt(key, att["filename_enc"]).decode(),
                          "size": att["size"]}
    return {"id": mail_id, **content, "attachment": attachment}


@app.get("/api/mails/{mail_id}/attachment")
def download_attachment(mail_id: int, user: dict = Depends(current_user)):
    with db.connect() as conn:
        mail = _get_mail_for(conn, mail_id, user["id"])
        att = conn.execute("SELECT * FROM attachments WHERE mail_id = ?", (mail_id,)).fetchone()
        if not att:
            raise HTTPException(404, "No attachment")
        key = _load_key(conn, mail["key_id"])
        try:
            name = crypto.decrypt(key, att["filename_enc"]).decode()
            data = crypto.decrypt(key, att["data"])
        except crypto.DecryptionError as exc:
            raise HTTPException(422, str(exc))
    safe = re.sub(r'[^A-Za-z0-9._ -]', "_", name)
    return Response(data, media_type="application/octet-stream",
                    headers={"Content-Disposition": f'attachment; filename="{safe}"'})


# ------------------------------------------------------------- frontend ----
@app.get("/")
def index():
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
