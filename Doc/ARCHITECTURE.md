# 🏗️ ARCHITECTURE.md — System Architecture

> **Project:** Quantum Secure Email  
> **Style:** Modular monolith, feature-based, clean architecture

---

## 🎯 Architectural Principles

| Principle | Application |
|-----------|-------------|
| **Separation of Concerns** | Routes → Services → Primitives |
| **Explicit over Implicit** | Raw SQL, no ORM magic |
| **Security by Default** | Encrypt at rest, verify on read |
| **Testability** | Pure functions, dependency injection via `Depends` |
| **Observability** | Structured logs, clear error codes |
| **Extensibility** | Swap QKD, DB, KMS via interfaces |

---

## 📐 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT (Browser)                         │
│  static/index.html  ──►  Fetch API (Bearer token)              │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTPS (reverse proxy)
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FASTAPI APPLICATION                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │   Auth      │  │    Mail     │  │    QKD      │             │
│  │  Routes     │  │  Routes     │  │  Routes     │             │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘             │
│         │                │                │                    │
│         ▼                ▼                ▼                    │
│  ┌─────────────────────────────────────────────────┐           │
│  │                  SERVICES                       │           │
│  │  crypto.py    db.py         qkd.py              │           │
│  │  ┌────────┐ ┌────────┐ ┌────────────────────┐  │           │
│  │  │AES-GCM │ │SQLite  │ │BB84 Simulation     │  │           │
│  │  │scrypt  │ │Schema  │ │Privacy Amplification│  │           │
│  │  │token   │ │Master K│ │Eavesdropper Detect │  │           │
│  │  └────────┘ └────────┘ └────────────────────┘  │           │
│  └─────────────────────────────────────────────────┘           │
│                              │                                  │
│                              ▼                                  │
│  ┌─────────────────────────────────────────────────┐           │
│  │              DATA LAYER (SQLite)                │           │
│  │  users • sessions • qkd_keys • mails • attach  │           │
│  └─────────────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🧱 Module Responsibilities

### `app/main.py` — **Presentation Layer**
- FastAPI app factory + lifespan
- Route definitions (auth, mail, QKD)
- Request/response models (Pydantic)
- Dependency injection (`current_user`, `master_key`)
- Static file serving

### `app/crypto.py` — **Cryptographic Primitives**
| Function | Purpose |
|----------|---------|
| `encrypt(key, plaintext, aad)` | AES-256-GCM seal (nonce ∥ ct ∥ tag) |
| `decrypt(key, blob, aad)` | AES-256-GCM open, raises `DecryptionError` |
| `hash_password(pw)` | scrypt + salt → `salt$dk` hex |
| `verify_password(pw, stored)` | Timing-safe compare |
| `hash_token(token)` | SHA-256 hex for session storage |

### `app/db.py` — **Data Access Layer**
| Function | Purpose |
|----------|---------|
| `connect()` | Context manager, FK enabled, WAL mode |
| `init_db()` | Executes `SCHEMA` (idempotent) |
| `load_master_key()` | Env `QSEC_MASTER_KEY` or `data/master.key` (0600) |
| `SCHEMA` | DDL for 5 tables + 2 indexes |

### `app/qkd.py` — **Quantum Key Distribution (Simulated)**
| Component | Purpose |
|-----------|---------|
| `run_bb84()` | Public entry: BB84 + retry + privacy amp |
| `_single_run()` | Core protocol: encode → measure → sift → QBER → PA |
| `QKDResult` | Dataclass: key, stats, metadata |
| `EavesdropperDetected` | Exception: QBER > 11% |

---

## 🔄 Data Flow: Compose Mail

```
User (Alice)                    Server                          User (Bob)
   │                              │                               │
   ├─ POST /api/mails ──────────►│                               │
   │  {to: "bob", subject,       │                               │
   │   body, file?, eve?}        │                               │
   │                              ├─ qkd.run_bb84(eve)           │
   │                              │  └─► 256-bit key             │
   │                              ├─ crypto.encrypt(key, payload)│
   │                              ├─ crypto.encrypt(master, key) │
   │                              ├─ INSERT mails, qkd_keys      │
   │                              ├─ INSERT attachments (if any) │
   │                              │                               │
   │◄─ 201 {id, qkd summary} ────┤                               │
   │                              │                               │
   │                              │                    GET /api/mails/inbox
   │                              │────────────────────────────►│
   │                              │◄─ [{id, other, created_at,  │
   │                              │     size, encrypted:true}]  │
   │                              │                               │
   │                              │         POST /api/mails/{id}/decrypt
   │                              │◄────────────────────────────│
   │                              ├─ SELECT mail + key_id        │
   │                              ├─ crypto.decrypt(master,      │
   │                              │     wrapped_key) → key       │
   │                              ├─ crypto.decrypt(key, payload)│
   │                              │                               │
   │                              │─────► {subject, body,        │
   │                              │       attachment?}           │
```

---

## 🔐 Security Architecture

### Threat Model

| Threat | Mitigation |
|--------|------------|
| **Passive DB theft** | All payloads encrypted; master key not in DB |
| **Active ciphertext tampering** | AES-GCM auth tag → `DecryptionError` |
| **Eavesdropper on quantum channel** | QBER > 11% → abort, key discarded |
| **Session hijack** | Tokens hashed (SHA-256), 12h expiry, logout revokes |
| **Password breach** | scrypt (N=16384) + 16B salt, timing-safe verify |
| **Unauthorized mail access** | Sender/recipient check → 404 (no existence leak) |

### Key Hierarchy

```
Master Key (256-bit, env/file, 0600)
    │
    ├─► Wraps: QKD Keys (per message)
    │        └─► Encrypts: Mail payload (subject+body)
    │        └─► Encrypts: Attachment filename + data
    │
    └─► Never encrypts user passwords (scrypt only)
```

---

## 📦 Deployment Architecture

```
                    ┌──────────────┐
                    │   Client     │
                    └──────┬───────┘
                           │ HTTPS
                           ▼
                    ┌──────────────┐
                    │   nginx      │  ← TLS termination, rate limit, static
                    │  (reverse    │
                    │   proxy)     │
                    └──────┬───────┘
                           │ HTTP (localhost)
                           ▼
              ┌────────────────────────┐
              │  Uvicorn Workers (x4)  │  ← FastAPI app
              │  app.main:app          │
              └───────────┬────────────┘
                          │
              ┌───────────┴────────────┐
              ▼                        ▼
        ┌───────────┐            ┌───────────┐
        │  SQLite   │            │ master.key│
        │  (WAL)    │            │  (0600)   │
        └───────────┘            └───────────┘
```

---

## 🔌 Extension Points

| Extension | Interface | Location |
|-----------|-----------|----------|
| **Real QKD Device** | Replace `qkd.run_bb84()` | `app/qkd.py` |
| **PostgreSQL** | Replace `db.connect()` + SQL | `app/db.py` |
| **HSM/KMS** | Replace `master_key()` | `app/main.py` + `app/db.py` |
| **Async DB** | `aiosqlite` / `asyncpg` | `app/db.py` + routes |
| **Message Queue** | Background tasks | `app/main.py` lifespan |

---

## 📊 Observability Hooks

| Hook | Current | Future |
|------|---------|--------|
| **Request logging** | Uvicorn access log | Structured JSON + correlation ID |
| **Error tracking** | FastAPI 500 handler | Sentry / custom |
| **Metrics** | — | Prometheus `/metrics` (latency, QBER, errors) |
| **Health** | — | `GET /healthz` (DB, master key) |
| **Audit** | — | Mail send/decrypt events → log |

---

## 🧪 Test Architecture

```
tests/test_app.py
  ├─ Unit: qkd, crypto (fast, no network)
  ├─ Integration: TestClient → full API
  └─ Fixtures: tmp DB, master key per test
```

**Isolation:** Each test gets fresh DB + master key via `monkeypatch`.

---

*Architecture v1.0 • [Back to README](../README.md)*