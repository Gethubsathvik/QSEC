# 🔐 Quantum Secure Email (QSEC)

> ** Complete** — Email-style web app where every message and attachment is encrypted with a unique key generated via **BB84 Quantum Key Distribution** (simulated).

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688.svg)](https://fastapi.tiangolo.com)
[![Tests](https://img.shields.io/badge/Tests-12%20passing-brightgreen.svg)](#-testing)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Demo : 
<img width="2704" height="1744" alt="WhatsApp Image 2026-12-09 at 6 11 33 PM" src="https://github.com/user-attachments/assets/c9c251d5-ea44-4754-8890-5962ce85c71d" />

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔐 **Quantum Key Per Message** | Fresh 256-bit AES key via BB84 + privacy amplification |
| 📨 **Encrypted Mail** | Subject, body, attachments → AES-256-GCM |
| 👁️ **Opaque Inbox** | List shows only metadata; content hidden until decrypt |
| 🧪 **Eavesdropper Detection** | Intercept-resend attack → QBER ~25% → key discarded |
| 🔬 **QKD Lab** | Visualize clean vs compromised channel runs |
| 🛡️ **Secure by Default** | scrypt passwords, hashed tokens, master-key-wrapped keys at rest |
| 🧪 **Fully Tested** | 12 integration/unit tests, zero plaintext in DB |

---

## 🚀 Quick Start

```bash
# 1. Clone & enter
cd quantum-secure-email

# 2. Create virtual env & install deps
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. (Optional) Configure environment
cp .env.example .env
# Edit .env if needed (QSEC_DB, QSEC_MASTER_KEY)

# 4. Run server
python -m uvcicorn app.main:app --port 8000 --reload

# 5. Open browser
# http://127.0.0.1:8000
# → Sign up two users (alice, bob) to exchange mail
```

---

## 🧪 Testing

```bash
# Run all tests (12 tests, ~2s)
python -m pytest -q

# Verbose
python -m pytest -v

# With coverage
pip install pytest-cov
python -m pytest --cov=app --cov-report=term-missing
```

**Test Coverage:**
- ✅ BB84 clean channel, unique keys, eavesdropper detection
- ✅ AES-GCM roundtrip + tamper detection
- ✅ Auth rules (validation, timing-safe, duplicates)
- ✅ Full mail flow with attachment
- ✅ DB holds no plaintext (verified)
- ✅ Third-party cannot read (404)
- ✅ Eavesdropper blocks send (409)
- ✅ Tampered ciphertext rejected (422)
- ✅ Validation edge cases
- ✅ Logout invalidates token

---

## 📁 Project Structure

```
quantum-secure-email/
├── app/                    # Backend package
│   ├── __init__.py
│   ├── main.py            # FastAPI routes (auth, mail, QKD)
│   ├── crypto.py          # AES-GCM, scrypt, token hashing
│   ├── db.py              # SQLite schema, connections, master key
│   └── qkd.py             # BB84 simulation, QKDResult
├── static/
│   └── index.html         # SPA (vanilla HTML/CSS/JS)
├── data/                  # SQLite DB + master.key (gitignored)
├── tests/
│   └── test_app.py        # 12 tests
├── Doc/                   # 📚 Documentation
│   ├── PRD.md             # Product requirements
│   ├── DESIGN.md          # UI/UX guidelines
│   ├── TECH_STACK.md      # Technology decisions
│   ├── TASKS.md           # Development roadmap
│   ├── ARCHITECTURE.md    # System architecture
│   ├── DATABASE_SCHEMA.md # Schema + ERD
│   ├── API_DOCUMENTATION.md # API specs + examples
│   ├── USER_FLOWS.md      # User journey maps
│   └── ACCEPTANCE_CRITERIA.md # Definition of done
├── requirements.txt       # Python dependencies
├── .env.example           # Environment template
└── README.md              # This file
```

---

## 🏗️ Architecture Overview

```
┌─────────────┐     HTTPS      ┌──────────────────┐
│  Browser    │ ◄─────────────► │  nginx (TLS)     │
│ (static/    │                 └────────┬─────────┘
│  index.html)│                          │
└─────────────┘                          ▼
                              ┌──────────────────────┐
                              │  Uvicorn Workers     │
                              │  FastAPI (app.main)  │
                              ├──────────────────────┤
                              │  crypto.py  qkd.py   │
                              │  db.py               │
                              └──────────┬───────────┘
                                         │
                    ┌────────────────────┼────────────────────┐
                    ▼                    ▼                    ▼
             ┌───────────┐        ┌───────────┐        ┌───────────┐
             │ SQLite    │        │ master.key│        │  QKD      │
             │ (WAL)     │        │  (0600)   │        │  (sim)    │
             └───────────┘        └───────────┘        └───────────┘
```

**Key Design Decisions:**
- **Modular monolith** — Clean layering: routes → services → primitives
- **Raw SQL** — No ORM, explicit control, easy to migrate
- **Per-message keys** — Forward secrecy by design
- **Master key wraps QKD keys** — Server trusted; swap for HSM/KMS later
- **Vanilla frontend** — Zero build, zero deps, works anywhere

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [PRD.md](Doc/PRD.md) | Product vision, features, user stories, success metrics |
| [DESIGN.md](Doc/DESIGN.md) | Color palette, typography, components, responsive rules |
| [TECH_STACK.md](Doc/TECH_STACK.md) | All dependencies, versions, crypto primitives, migration paths |
| [TASKS.md](Doc/TASKS.md) | Phase-based roadmap, DoR/DoD, future extensions |
| [ARCHITECTURE.md](Doc/ARCHITECTURE.md) | Module responsibilities, data flows, security model, deployment |
| [DATABASE_SCHEMA.md](Doc/DATABASE_SCHEMA.md) | ERD, table definitions, encryption at rest, useful queries |
| [API_DOCUMENTATION.md](Doc/API_DOCUMENTATION.md) | All endpoints, request/response examples, error codes |
| [USER_FLOWS.md](Doc/USER_FLOWS.md) | Mermaid flowcharts for all user journeys |
| [ACCEPTANCE_CRITERIA.md](Doc/ACCEPTANCE_CRITERIA.md) | 100+ acceptance criteria mapped to tests |

---

## 🔧 Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `QSEC_DB` | `data/qmail.db` | SQLite database path |
| `QSEC_MASTER_KEY` | Auto-generated | 64-char hex, wraps QKD keys at rest **BACK UP** |
| `SESSION_HOURS` | `12` | Token expiry |
| `ENVIRONMENT` | `development` | `development\|staging\|production` |

See [.env.example](.env.example) for template.

---

## 🔐 Security Model

| Threat | Mitigation |
|--------|------------|
| DB theft | All payloads encrypted; master key not in DB |
| Ciphertext tampering | AES-GCM auth tag → `DecryptionError` |
| Quantum eavesdropper | QBER > 11% → abort, key discarded |
| Session hijack | Tokens SHA-256 hashed, 12h expiry, logout revokes |
| Password breach | scrypt (N=16384) + 16B salt, timing-safe verify |
| Unauthorized access | Sender/recipient check → 404 (no existence leak) |

**Not in MVP (see [PRD.md](Doc/PRD.md)):** Real SMTP/IMAP, email verification, rate limiting, HTTPS termination, multiple recipients, per-user key pairs.

---

## 🔬 Algorithms & Formulas

### 1. BB84 Quantum Key Distribution (Simulated)

**Protocol Steps:**
1. **Qubit Encoding** — Alice generates random bits $a_i \in \{0,1\}$ and random bases $b_i \in \{+, \times\}$
2. **Measurement** — Bob measures in random bases $b'_i \in \{+, \times\}$
3. **Sifting** — Keep positions where $b_i = b'_i$ (announced publicly)
4. **QBER Estimation** — Sample fraction $f$ of sifted bits to compute error rate
5. **Abort/Continue** — If $QBER > 11\%$, discard key (eavesdropper detected)
6. **Privacy Amplification** — Hash remaining bits to 256-bit key via SHA3-256

**Key Formulas:**

| Step | Formula | Description |
|------|---------|-------------|
| **State Preparation** | $\ket{\psi_i} = \begin{cases} \ket{0}/\ket{1} & b_i=+ \\ \ket{+}/\ket{-} & b_i=\times \end{cases}$ | Rectilinear (+) or Diagonal (×) basis |
| **Eve's Intercept-Resend** | $m_i = \begin{cases} a_i & e_i = b_i \\ \text{random} & e_i \neq b_i \end{cases}$ | Eve measures in random basis $e_i$ |
| **Bob's Measurement** | $b'_i = \begin{cases} m_i & b'_i = \text{state basis} \\ \text{random} & \text{otherwise} \end{cases}$ | Mismatched basis → random outcome |
| **Sifted Key Length** | $L_{sifted} \approx \frac{N}{2}$ | ~50% basis match probability |
| **QBER** | $QBER = \frac{\text{errors in sample}}{\text{sample size}}$ | Quantum Bit Error Rate |
| **Abort Threshold** | $QBER > 11\% \Rightarrow \text{abort}$ | BB84 security proof bound |
| **Privacy Amplification** | $K = \text{SHA3-256}(\text{"qsec-bb84-pa"} \| \text{raw\_key})$ | 256-bit final key |
| **Expected Eve QBER** | $QBER_{eve} = 25\%$ | Intercept-resend introduces 25% errors |

**Parameters (configurable in `qkd.py`):**
```python
QBER_THRESHOLD = 0.11      # 11% abort threshold
KEY_BITS = 256             # Final key length
MAX_ATTEMPTS = 3           # Retry on insufficient sifted bits
DEFAULT_N_QUBITS = 1536    # Initial qubits sent
SAMPLE_FRACTION = 0.25     # 25% of sifted bits for QBER test
```

---

### 2. AES-256-GCM (Authenticated Encryption)

**Used for:** Message payload, attachments, QKD key wrapping

| Component | Specification |
|-----------|---------------|
| **Algorithm** | AES-256 in Galois/Counter Mode |
| **Key Size** | 256 bits (32 bytes) |
| **Nonce/IV** | 96 bits (12 bytes), random per encryption |
| **Tag Size** | 128 bits (16 bytes) |
| **AAD Support** | Yes (used for key wrapping: `"qkd-key"`) |

**Encryption Formula:**
$$C = \text{AES-GCM}_K(N, P, A) = N \| \text{CT} \| T$$

Where:
- $K$ = 256-bit key
- $N$ = 96-bit nonce (random)
- $P$ = Plaintext
- $A$ = Additional Authenticated Data (optional)
- $\text{CT}$ = Ciphertext (same length as $P$)
- $T$ = 128-bit authentication tag

**Decryption:**
$$P = \text{AES-GCM}^{-1}_K(N, C, A) \quad \text{verify } T \text{ matches}$$
Raises `DecryptionError` if tag verification fails (tampering detected).

**Implementation** (`crypto.py:18-28`):
```python
def encrypt(key: bytes, plaintext: bytes, aad: bytes = b"") -> bytes:
    nonce = os.urandom(12)
    return nonce + AESGCM(key).encrypt(nonce, plaintext, aad)

def decrypt(key: bytes, blob: bytes, aad: bytes = b"") -> bytes:
    return AESGCM(key).decrypt(blob[:12], blob[12:], aad)
```

---

### 3. scrypt (Password-Based Key Derivation)

**Used for:** Password hashing at signup/login

| Parameter | Value | Description |
|-----------|-------|-------------|
| **Algorithm** | scrypt (sequential memory-hard) |
| **N (CPU/memory cost)** | $2^{14} = 16384$ |
| **r (block size)** | 8 |
| **p (parallelization)** | 1 |
| **dkLen (output length)** | 32 bytes (256 bits) |
| **Salt** | 16 bytes random per password |

**Formula:**
$$\text{dk} = \text{scrypt}(P, S, N=16384, r=8, p=1, dkLen=32)$$

**Storage Format:** `salt_hex$dk_hex` (colon-free for easy parsing)

**Verification (timing-safe):**
$$\text{valid} = \text{hmac.compare\_digest}(\text{dk}_{computed}, \text{dk}_{stored})$$

**Implementation** (`crypto.py:35-47`):
```python
_SCRYPT = dict(n=2**14, r=8, p=1, dklen=32)

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    dk = hashlib.scrypt(password.encode(), salt=salt, **_SCRYPT)
    return salt.hex() + "$" + dk.hex()

def verify_password(password: str, stored: str) -> bool:
    salt_hex, dk_hex = stored.split("$")
    dk = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), **_SCRYPT)
    return hmac.compare_digest(dk, bytes.fromhex(dk_hex))
```

---

### 4. SHA-256 (Session Token Hashing)

**Used for:** Storing session tokens in database (never plaintext)

$$\text{token\_hash} = \text{SHA-256}(\text{token})$$

**Properties:** Preimage resistance, 256-bit output, fast verification.

**Implementation** (`crypto.py:50-51`):
```python
def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
```

---

### 5. SHA3-256 (Privacy Amplification)

**Used for:** Compressing raw BB84 sifted key to uniform 256-bit key

$$K_{final} = \text{SHA3-256}(\text{"qsec-bb84-pa"} \| K_{raw})$$

**Why SHA3-256:** Different construction from SHA-2 (Keccak sponge), no length-extension attacks, standardized for post-quantum contexts.

**Implementation** (`qkd.py:106`):
```python
key = hashlib.sha3_256(b"qsec-bb84-pa" + pack(raw_key)).digest()
```

---

### 6. Master Key Wrapping (Key Hierarchy)

```
Master Key (256-bit, from env/file)
    │
    └─► Wraps QKD Keys (per message)
            │
            ├─► Encrypts: Mail payload (subject + body JSON)
            ├─► Encrypts: Attachment filename
            └─► Encrypts: Attachment data
```

**Wrapping:** AES-256-GCM with AAD = `"qkd-key"`

$$\text{wrapped\_key} = \text{AES-GCM}_{K_{master}}(N, K_{qkd}, \text{"qkd-key"})$$

**Security:** Master key never in DB; QKD keys encrypted at rest. Compromise of DB ≠ compromise of past messages without master key.

---

### Summary Table

| Algorithm | Purpose | Key Size | Mode/Params |
|-----------|---------|----------|-------------|
| **BB84** | Quantum key agreement | 256-bit output | QBER threshold 11%, SHA3-256 PA |
| **AES-256-GCM** | Symmetric encryption | 256-bit | 96-bit nonce, 128-bit tag, AAD |
| **scrypt** | Password hashing | 256-bit output | N=16384, r=8, p=1, 16B salt |
| **SHA-256** | Token hashing | 256-bit | Hex digest |
| **SHA3-256** | Privacy amplification | 256-bit | Domain-separated prefix |

---

## 🛣️ Roadmap

| Phase | Focus | Status |
|-------|-------|--------|
| 0 | Foundation (crypto, QKD, DB) | ✅ Done |
| 1 | Core API (auth, mail, QKD) | ✅ Done |
| 2 | Frontend (SPA, all tabs) | ✅ Done |
| 3 | Testing (12 tests) | ✅ Done |
| 4 | Documentation (9 docs) | ✅ Done |
| 5 | Hardening (rate limit, logging, CI/CD) | 🔄 Planned |
| 6+ | Extensions (PostgreSQL, real QKD, PWA, etc.) | 📋 Future |

See [TASKS.md](Doc/TASKS.md) for details.

---

## 🤝 Contributing

1. Fork & branch
2. Add tests for new behavior
3. Ensure `pytest -q` passes
4. Update relevant docs in `Doc/`
5. Open PR

---

## 📄 License

MIT — See [LICENSE](LICENSE) (add if needed).

---

## 🙏 Acknowledgments

- BB84 protocol: Bennett & Brassard (1984)
- `cryptography` library team
- FastAPI / Uvicorn / Pydantic teams
- IBM Plex & Bricolage Grotesque fonts

---

**Built for learning quantum-safe cryptography principles.**  
Swap `qkd.run_bb84()` for a real QKD device API to go production.

[📖 View All Documentation](Doc/) • [🐛 Report Issue](https://github.com/your-repo/issues)
