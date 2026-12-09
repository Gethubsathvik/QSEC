# 🗄️ DATABASE_SCHEMA.md — Database Structure

> **Project:** Quantum Secure Email  
> **Engine:** SQLite 3 (WAL mode, foreign keys ON)  
> **Path:** `QSEC_DB` env or `data/qmail.db`

---

## 📊 Entity Relationship Diagram

```
┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│   users     │       │  sessions   │       │  qkd_keys   │
├─────────────┤       ├─────────────┤       ├─────────────┤
│ id        PK│◄──────│ user_id   FK│       │ id        PK│
│ username  UK│       │ token_hash PK       │ wrapped_key │
│ password_hash     │ expires_at  │       │ qubits_sent │
│ created_at        └─────────────┘       │ sifted_bits │
└─────────────┘                             │ qber        │
       ▲                                    │ created_at  │
       │                                    └──────┬──────┘
       │                                           │
       │                    ┌──────────────────────┘
       │                    ▼
┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│   mails     │       │attachments  │       │             │
├─────────────┤       ├─────────────┤       │             │
│ id        PK│◄──────│ mail_id   FK│       │             │
│ sender_id FK│       │ filename_enc│       │             │
│ recipient_idFK      │ data        │       │             │
│ key_id    FK│       │ size        │       │             │
│ payload       │       └─────────────┘       │             │
│ created_at    │                             │             │
└─────────────┘                             │             │
       ▲                                    │             │
       │                                    │             │
       └────────────────────────────────────┘             │
                                                          │
```

---

## 📋 Table Definitions

### `users`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Surrogate key |
| `username` | `TEXT` | `UNIQUE NOT NULL COLLATE NOCASE` | Case-insensitive unique |
| `password_hash` | `TEXT` | `NOT NULL` | `salt$dk` hex (scrypt) |
| `created_at` | `TEXT` | `NOT NULL DEFAULT (datetime('now'))` | ISO8601 UTC |

**Indexes:** Implicit on `id` (PK), `username` (UNIQUE)

---

### `sessions`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `token_hash` | `TEXT` | `PRIMARY KEY` | SHA-256 hex of bearer token |
| `user_id` | `INTEGER` | `NOT NULL REFERENCES users(id)` | Owner |
| `expires_at` | `TEXT` | `NOT NULL` | ISO8601 UTC (12h from login) |

**Indexes:** Implicit on `token_hash` (PK), `user_id` (FK)

---

### `qkd_keys`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Surrogate key |
| `wrapped_key` | `BLOB` | `NOT NULL` | AES-GCM(master_key, qkd_key, AAD=`"qkd-key"`) |
| `qubits_sent` | `INTEGER` | `NOT NULL` | BB84 parameter |
| `sifted_bits` | `INTEGER` | `NOT NULL` | After basis matching |
| `qber` | `REAL` | `NOT NULL` | Quantum Bit Error Rate (0.0–1.0) |
| `created_at` | `TEXT` | `NOT NULL DEFAULT (datetime('now'))` | ISO8601 UTC |

**Indexes:** Implicit on `id` (PK)

---

### `mails`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Surrogate key |
| `sender_id` | `INTEGER` | `NOT NULL REFERENCES users(id)` | Author |
| `recipient_id` | `INTEGER` | `NOT NULL REFERENCES users(id)` | Recipient |
| `key_id` | `INTEGER` | `NOT NULL REFERENCES qkd_keys(id)` | QKD key used |
| `payload` | `BLOB` | `NOT NULL` | AES-GCM(key, JSON{subject,body}) |
| `created_at` | `TEXT` | `NOT NULL DEFAULT (datetime('now'))` | ISO8601 UTC |

**Indexes:**
- `idx_mails_recipient` ON `mails(recipient_id)`
- `idx_mails_sender` ON `mails(sender_id)`

---

### `attachments`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Surrogate key |
| `mail_id` | `INTEGER` | `NOT NULL REFERENCES mails(id)` | Parent mail |
| `filename_enc` | `BLOB` | `NOT NULL` | AES-GCM(key, filename) |
| `data` | `BLOB` | `NOT NULL` | AES-GCM(key, file_bytes) |
| `size` | `INTEGER` | `NOT NULL` | Original byte count |

**Indexes:** Implicit on `id` (PK), `mail_id` (FK)

---

## 🔐 Encryption at Rest

| Data | Encryption | Key | AAD |
|------|------------|-----|-----|
| `qkd_keys.wrapped_key` | AES-256-GCM | Master key | `"qkd-key"` |
| `mails.payload` | AES-256-GCM | QKD key | (none) |
| `attachments.filename_enc` | AES-256-GCM | QKD key | (none) |
| `attachments.data` | AES-256-GCM | QKD key | (none) |

**Master key:** 256-bit from `QSEC_MASTER_KEY` (hex) or `data/master.key` (mode 0600)

---

## 📈 Schema Evolution

| Version | Change | Migration |
|---------|--------|-----------|
| 1 | Initial schema | `init_db()` creates all |

**Future migrations:** Use `ALTER TABLE` + version table, or tools like `sqlite-utils` / `alembic` (if PostgreSQL).

---

## 🧪 Test Verification

```python
# tests/test_app.py::test_database_holds_no_plaintext
# Verifies raw DB contains no plaintext markers
raw = open(db_path, "rb").read()
for marker in (b"SUBJ-MARKER", b"BODY-MARKER", b"NAME-MARKER", b"FILE-MARKER"):
    assert marker not in raw
```

---

## 💾 Backup & Recovery

| Artifact | Backup Strategy |
|----------|-----------------|
| `qmail.db` | SQLite `.backup` command or file copy (WAL safe) |
| `master.key` | **Critical** — lose it = lose all wrapped keys. Store in KMS/HSM. |
| `.env` | Version-controlled template (`.env.example`), secrets in vault |

---

## 🔍 Useful Queries

```sql
-- All mails for user (inbox)
SELECT m.id, m.created_at, u.username AS sender,
       (SELECT COUNT(*) FROM attachments a WHERE a.mail_id = m.id) AS attachments,
       length(m.payload) AS size
FROM mails m JOIN users u ON u.id = m.sender_id
WHERE m.recipient_id = ? ORDER BY m.id DESC;

-- Sent mails
SELECT m.id, m.created_at, u.username AS recipient, ...
FROM mails m JOIN users u ON u.id = m.recipient_id
WHERE m.sender_id = ? ORDER BY m.id DESC;

-- Decrypt mail (app logic)
SELECT m.*, q.wrapped_key FROM mails m
JOIN qkd_keys q ON q.id = m.key_id
WHERE m.id = ? AND (m.sender_id = ? OR m.recipient_id = ?);

-- Session cleanup (run periodically)
DELETE FROM sessions WHERE expires_at < datetime('now');
```

---

*Schema v1.0 • Matches `app/db.py:SCHEMA` • [Back to README](../README.md)*