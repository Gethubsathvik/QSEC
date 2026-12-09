# 🛠️ TECH_STACK.md — Technology Stack

> **Project:** Quantum Secure Email  
> **Runtime:** Python 3.9+ (3.7 EOL, code uses no 3.7-specific features)

---

## 🐍 Backend

| Layer | Technology | Version | Purpose |
|-------|------------|---------|---------|
| **Web Framework** | FastAPI | ≥ 0.110 | Async REST API, auto OpenAPI docs |
| **ASGI Server** | Uvicorn | ≥ 0.29 | Production-grade async server |
| **Database** | SQLite | Built-in | Zero-config, file-based, WAL mode |
| **ORM/DB Layer** | Raw `sqlite3` | Stdlib | Explicit SQL, no ORM overhead |
| **Cryptography** | `cryptography` | ≥ 42 | AES-256-GCM, scrypt, SHA3-256 |
| **Validation** | Pydantic | Built into FastAPI | Request/response models |
| **Testing** | pytest + httpx | ≥ 8 / ≥ 0.27 | Unit + integration tests |

### Key Libraries Detail

```python
# requirements.txt
fastapi>=0.110        # Web framework with OpenAPI
uvicorn>=0.29         # ASGI server
cryptography>=42      # AES-GCM, scrypt, SHA3, HKDF
python-multipart>=0.0.9  # FormData parsing for file uploads
pytest>=8             # Test runner
httpx>=0.27           # Async test client
```

---

## 🌐 Frontend (Vanilla, Zero Build)

| Technology | Version | Delivery |
|------------|---------|----------|
| **HTML/CSS/JS** | ES2020+ | Single `static/index.html` |
| **Fonts** | Google Fonts | Preconnect + `display=swap` |
| **Icons** | Inline SVG Symbols | Zero external deps |
| **Fetch API** | Native | `Authorization: Bearer <token>` |

**No:** bundlers, transpilers, frameworks, npm, package-lock.

---

## 🔐 Cryptographic Primitives

| Primitive | Algorithm | Parameters | Library |
|-----------|-----------|------------|---------|
| **Symmetric Encryption** | AES-256-GCM | 12-byte nonce, AAD support | `cryptography.hazmat.primitives.ciphers.aead.AESGCM` |
| **Password Hashing** | scrypt | N=16384, r=8, p=1, dkLen=32, 16B salt | `hashlib.scrypt` |
| **Token Hashing** | SHA-256 | Hex digest | `hashlib.sha256` |
| **Privacy Amplification** | SHA3-256 | Prefix `"qsec-bb84-pa"` + raw key | `hashlib.sha3_256` |
| **Key Wrapping (at rest)** | AES-256-GCM | Master key, AAD=`"qkd-key"` | Same as message encryption |
| **Randomness** | OS CSPRNG | `secrets`, `os.urandom` | Stdlib |

---

## 📦 Infrastructure & DevOps

| Concern | Solution |
|---------|----------|
| **Process Manager** | `uvicorn app.main:app --workers 4` (behind nginx) |
| **Reverse Proxy** | nginx (TLS termination, rate limiting, static files) |
| **Environment Config** | `.env` file → `os.environ` (12-factor) |
| **Secrets** | `QSEC_MASTER_KEY` (hex) or auto-generated `data/master.key` (mode 0600) |
| **Database** | `QSEC_DB` path (default `data/qmail.db`), WAL mode, FK enabled |
| **Logging** | Stdout (structured JSON in prod) |
| **Health Check** | `GET /healthz` (add if needed) |

---

## 🧪 Testing Stack

| Type | Tool | Coverage |
|------|------|----------|
| **Unit** | pytest | Crypto, QKD logic |
| **Integration** | pytest + `TestClient` | Full API flows |
| **Property** | Hypothesis (optional) | QKD statistical properties |
| **E2E** | Playwright (future) | Browser automation |

**Run:** `python -m pytest -q` (12 tests, ~2s)

---

## 📁 Project Structure

```
quantum-secure-email/
├── app/                    # Backend package
│   ├── __init__.py
│   ├── main.py            # FastAPI app, routes
│   ├── crypto.py          # AES-GCM, scrypt, token hashing
│   ├── db.py              # SQLite schema, connection, master key
│   └── qkd.py             # BB84 simulation, QKDResult
├── static/
│   └── index.html         # SPA (HTML + CSS + JS)
├── data/                  # SQLite DB + master.key (gitignored)
├── tests/
│   └── test_app.py        # 12 integration/unit tests
├── requirements.txt       # Python deps
├── README.md              # Project overview
├── .env.example           # Env template
└── Doc/                   # Documentation
    ├── PRD.md
    ├── DESIGN.md
    ├── TECH_STACK.md
    ├── TASKS.md
    ├── ARCHITECTURE.md
    ├── DATABASE_SCHEMA.md
    ├── API_DOCUMENTATION.md
    ├── USER_FLOWS.md
    └── ACCEPTANCE_CRITERIA.md
```

---

## 🔄 Dependency Graph

```
main.py
  ├─ crypto.py (stdlib + cryptography)
  ├─ db.py   (stdlib sqlite3)
  └─ qkd.py  (stdlib: hashlib, secrets, dataclasses)
        └─ crypto.py (for key wrapping in main.py)
```

**No circular deps.** Clean layering: routes → services → primitives.

---

## 🚀 Future Migration Paths

| Current | Target | Effort |
|---------|--------|--------|
| SQLite | PostgreSQL | Medium (asyncpg, connection pool) |
| In-process QKD | External QKD appliance | Low (swap `run_bb84()` impl) |
| Symmetric master key | HSM / KMS | Medium (plug `master_key()` provider) |
| Vanilla JS | React/Svelte | High (component rewrite) |
| Single server | Kubernetes | Medium (stateless, DB external) |

---

*Tech stack v1.0 • [Back to README](../README.md)*