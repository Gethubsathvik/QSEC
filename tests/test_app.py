import os
import sqlite3
import tempfile

import pytest
from fastapi.testclient import TestClient

from app import crypto, qkd


@pytest.fixture()
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("QSEC_DB", str(tmp_path / "t.db"))
    monkeypatch.setenv("QSEC_MASTER_KEY", os.urandom(32).hex())
    import app.main as main
    main._master_key = None
    with TestClient(main.app) as c:
        yield c


def register(c, name, pw="password123"):
    assert c.post("/api/signup", json={"username": name, "password": pw}).status_code == 201
    t = c.post("/api/login", json={"username": name, "password": pw}).json()["token"]
    return {"Authorization": f"Bearer {t}"}


# ---- QKD ----
def test_bb84_clean_channel():
    r = qkd.run_bb84()
    assert len(r.key) == 32 and r.qber == 0.0 and r.keys_agree
    assert 0.4 < r.sifted_len / r.qubits_sent < 0.6   # ~50% basis match


def test_bb84_keys_are_unique():
    assert qkd.run_bb84().key != qkd.run_bb84().key


def test_bb84_detects_eavesdropper():
    for _ in range(5):
        with pytest.raises(qkd.EavesdropperDetected) as e:
            qkd.run_bb84(eavesdropper=True)
        assert 0.15 < e.value.qber < 0.40               # theory: ~25%


# ---- crypto ----
def test_aes_roundtrip_and_tamper():
    k = os.urandom(32)
    blob = crypto.encrypt(k, b"hello")
    assert crypto.decrypt(k, blob) == b"hello"
    bad = bytearray(blob); bad[-1] ^= 1
    with pytest.raises(crypto.DecryptionError):
        crypto.decrypt(k, bytes(bad))
    with pytest.raises(crypto.DecryptionError):
        crypto.decrypt(os.urandom(32), blob)


# ---- API ----
def test_auth_rules(client):
    assert client.post("/api/signup", json={"username": "a", "password": "password123"}).status_code == 422
    assert client.post("/api/signup", json={"username": "alice", "password": "short"}).status_code == 422
    register(client, "alice")
    assert client.post("/api/signup", json={"username": "ALICE", "password": "password123"}).status_code == 409
    assert client.post("/api/login", json={"username": "alice", "password": "wrongpass1"}).status_code == 401
    assert client.get("/api/mails/inbox").status_code == 401


def test_full_mail_flow_with_attachment(client):
    a, b = register(client, "alice"), register(client, "bob")
    payload = os.urandom(5000)
    r = client.post("/api/mails", headers=a,
                    data={"to": "bob", "subject": "Top secret", "body": "Meet at noon"},
                    files={"file": ("plan.bin", payload)})
    assert r.status_code == 201 and r.json()["qkd"]["qber"] == 0.0
    mid = r.json()["id"]

    inbox = client.get("/api/mails/inbox", headers=b).json()
    assert len(inbox) == 1 and inbox[0]["other"] == "alice" and inbox[0]["attachments"] == 1
    assert "subject" not in inbox[0] and "body" not in inbox[0]       # list is opaque

    d = client.post(f"/api/mails/{mid}/decrypt", headers=b).json()
    assert d["subject"] == "Top secret" and d["body"] == "Meet at noon"
    assert d["attachment"] == {"filename": "plan.bin", "size": 5000}
    assert client.get(f"/api/mails/{mid}/attachment", headers=b).content == payload
    assert len(client.get("/api/mails/sent", headers=a).json()) == 1


def test_database_holds_no_plaintext(client, tmp_path):
    a, _ = register(client, "alice"), register(client, "bob")
    client.post("/api/mails", headers=a, data={"to": "bob", "subject": "SUBJ-MARKER", "body": "BODY-MARKER"},
                files={"file": ("NAME-MARKER.txt", b"FILE-MARKER")})
    raw = open(tmp_path / "t.db", "rb").read()
    for marker in (b"SUBJ-MARKER", b"BODY-MARKER", b"NAME-MARKER", b"FILE-MARKER"):
        assert marker not in raw


def test_third_party_cannot_read(client):
    a, _, c = register(client, "alice"), register(client, "bob"), register(client, "carol")
    mid = client.post("/api/mails", headers=a, data={"to": "bob", "body": "x"},
                      files={"file": ("f.txt", b"y")}).json()["id"]
    assert client.post(f"/api/mails/{mid}/decrypt", headers=c).status_code == 404
    assert client.get(f"/api/mails/{mid}/attachment", headers=c).status_code == 404


def test_eavesdropper_blocks_send(client):
    a, b = register(client, "alice"), register(client, "bob")
    r = client.post("/api/mails", headers=a, data={"to": "bob", "body": "x", "simulate_eavesdropper": "true"})
    assert r.status_code == 409 and r.json()["detail"]["error"] == "eavesdropper_detected"
    assert client.get("/api/mails/inbox", headers=b).json() == []


def test_tampered_ciphertext_rejected(client, tmp_path):
    a, b = register(client, "alice"), register(client, "bob")
    mid = client.post("/api/mails", headers=a, data={"to": "bob", "body": "hi"}).json()["id"]
    con = sqlite3.connect(tmp_path / "t.db")
    p = bytearray(con.execute("SELECT payload FROM mails").fetchone()[0]); p[-1] ^= 1
    con.execute("UPDATE mails SET payload=?", (bytes(p),)); con.commit(); con.close()
    assert client.post(f"/api/mails/{mid}/decrypt", headers=b).status_code == 422


def test_validation(client):
    a = register(client, "alice")
    assert client.post("/api/mails", headers=a, data={"to": "ghost", "body": "x"}).status_code == 404
    register(client, "bob")
    assert client.post("/api/mails", headers=a, data={"to": "bob", "body": " "}).status_code == 422
    big = client.post("/api/mails", headers=a, data={"to": "bob", "body": "x"},
                      files={"file": ("big.bin", b"0" * (5 * 1024 * 1024 + 1))})
    assert big.status_code == 413


def test_logout_invalidates_token(client):
    a = register(client, "alice")
    assert client.post("/api/logout", headers=a).status_code == 200
    assert client.get("/api/users", headers=a).status_code == 401
