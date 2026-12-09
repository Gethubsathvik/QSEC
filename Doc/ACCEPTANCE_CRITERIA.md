# ✅ ACCEPTANCE_CRITERIA.md — Definition of Done

> **Project:** Quantum Secure Email  
> **Scope:** MVP (all 12 tests passing + docs complete)

---

## 🎯 Acceptance Criteria by Feature

### 🔐 Authentication

| ID | Criterion | Test | Status |
|----|-----------|------|--------|
| AC-AUTH-01 | Signup rejects username < 3 or > 32 chars | `test_auth_rules` | ✅ |
| AC-AUTH-02 | Signup rejects username with invalid chars | `test_auth_rules` | ✅ |
| AC-AUTH-03 | Signup rejects password < 8 chars | `test_auth_rules` | ✅ |
| AC-AUTH-04 | Signup rejects duplicate username (case-insensitive) | `test_auth_rules` | ✅ |
| AC-AUTH-05 | Login rejects wrong password | `test_auth_rules` | ✅ |
| AC-AUTH-06 | Login returns URL-safe token + username | `test_auth_rules` | ✅ |
| AC-AUTH-07 | Token stored as SHA-256 hash in DB | Code review | ✅ |
| AC-AUTH-08 | Token expires after 12 hours | Code review | ✅ |
| AC-AUTH-09 | Logout deletes session from DB | `test_logout_invalidates_token` | ✅ |
| AC-AUTH-10 | Expired token returns 401 | `test_logout_invalidates_token` | ✅ |
| AC-AUTH-11 | Password verified with timing-safe compare | Code review | ✅ |
| AC-AUTH-12 | scrypt params: N=16384, r=8, p=1, dkLen=32 | `crypto.py` | ✅ |

---

### 📨 Mail Composition & Encryption

| ID | Criterion | Test | Status |
|----|-----------|------|--------|
| AC-MAIL-01 | Compose requires recipient to exist | `test_validation` | ✅ |
| AC-MAIL-02 | Compose requires body or attachment | `test_validation` | ✅ |
| AC-MAIL-03 | Attachment limited to 5 MB | `test_validation` | ✅ |
| AC-MAIL-04 | BB84 runs per message (fresh key) | `test_full_mail_flow_with_attachment` | ✅ |
| AC-MAIL-05 | Key is 256-bit (32 bytes) | `test_bb84_clean_channel` | ✅ |
| AC-MAIL-06 | Subject + body encrypted as JSON | `test_full_mail_flow_with_attachment` | ✅ |
| AC-MAIL-07 | Attachment filename encrypted | `test_full_mail_flow_with_attachment` | ✅ |
| AC-MAIL-08 | Attachment data encrypted | `test_full_mail_flow_with_attachment` | ✅ |
| AC-MAIL-09 | QKD key wrapped with master key at rest | Code review | ✅ |
| AC-MAIL-10 | Eavesdropper simulation → QBER ~25% → 409 | `test_eavesdropper_blocks_send` | ✅ |
| AC-MAIL-11 | Eavesdropper detected → mail NOT sent | `test_eavesdropper_blocks_send` | ✅ |
| AC-MAIL-12 | Response includes QKD summary stats | `test_full_mail_flow_with_attachment` | ✅ |

---

### 📥 Mail Retrieval & Decryption

| ID | Criterion | Test | Status |
|----|-----------|------|--------|
| AC-READ-01 | Inbox lists only recipient's mails | `test_full_mail_flow_with_attachment` | ✅ |
| AC-READ-02 | Sent lists only sender's mails | `test_full_mail_flow_with_attachment` | ✅ |
| AC-READ-03 | List shows: id, created_at, other, attachments, size, encrypted=true | `test_full_mail_flow_with_attachment` | ✅ |
| AC-READ-04 | List NEVER exposes subject/body/filename | `test_database_holds_no_plaintext` | ✅ |
| AC-READ-05 | Decrypt requires sender OR recipient | `test_third_party_cannot_read` | ✅ |
| AC-READ-06 | Unauthorized decrypt returns 404 (no leak) | `test_third_party_cannot_read` | ✅ |
| AC-READ-07 | Decrypt unwraps key with master key | Code review | ✅ |
| AC-READ-08 | Decrypt uses AES-GCM with auth tag verification | `test_tampered_ciphertext_rejected` | ✅ |
| AC-READ-09 | Tampered ciphertext → 422 DecryptionError | `test_tampered_ciphertext_rejected` | ✅ |
| AC-READ-10 | Attachment download decrypts + returns blob | `test_full_mail_flow_with_attachment` | ✅ |
| AC-READ-11 | Wrong user attachment download → 404 | `test_third_party_cannot_read` | ✅ |

---

### 🧪 QKD Lab

| ID | Criterion | Test | Status |
|----|-----------|------|--------|
| AC-QKD-01 | Clean run: QBER = 0.0, key accepted | `test_bb84_clean_channel` | ✅ |
| AC-QKD-02 | Sifted ratio ~50% (basis match) | `test_bb84_clean_channel` | ✅ |
| AC-QKD-03 | Keys are cryptographically unique | `test_bb84_keys_are_unique` | ✅ |
| AC-QKD-04 | Eavesdropper run: QBER 15-40% | `test_bb84_detects_eavesdropper` | ✅ |
| AC-QKD-05 | Eavesdropper → exception → key discarded | `test_bb84_detects_eavesdropper` | ✅ |
| AC-QKD-06 | API returns stats (qubits, sifted, QBER, key_bits) | `test_bb84_clean_channel` | ✅ |
| AC-QKD-07 | Privacy amplification uses SHA3-256 | `qkd.py` | ✅ |

---

### 🔐 Cryptographic Correctness

| ID | Criterion | Test | Status |
|----|-----------|------|--------|
| AC-CRYPTO-01 | AES-256-GCM encrypt/decrypt roundtrip | `test_aes_roundtrip_and_tamper` | ✅ |
| AC-CRYPTO-02 | Tampered ciphertext → DecryptionError | `test_aes_roundtrip_and_tamper` | ✅ |
| AC-CRYPTO-03 | Wrong key → DecryptionError | `test_aes_roundtrip_and_tamper` | ✅ |
| AC-CRYPTO-04 | Nonce is 12 bytes random per encryption | `crypto.py` | ✅ |
| AC-CRYPTO-05 | AAD supported for key wrapping | `crypto.py` | ✅ |
| AC-CRYPTO-06 | Master key from env or file (0600) | `db.py` | ✅ |
| AC-CRYPTO-07 | No plaintext in DB at rest | `test_database_holds_no_plaintext` | ✅ |

---

### 🌐 API Contract

| ID | Criterion | Test | Status |
|----|-----------|------|--------|
| AC-API-01 | All endpoints require Bearer token (except signup/login) | `test_auth_rules` | ✅ |
| AC-API-02 | 401 for missing/invalid/expired token | `test_auth_rules` | ✅ |
| AC-API-03 | 404 for ghost recipient | `test_validation` | ✅ |
| AC-API-04 | 413 for >5MB attachment | `test_validation` | ✅ |
| AC-API-05 | 422 for empty body + no attachment | `test_validation` | ✅ |
| AC-API-06 | 409 structured error for eavesdropper | `test_eavesdropper_blocks_send` | ✅ |
| AC-API-07 | JSON responses for all endpoints | Code review | ✅ |

---

### 🎨 Frontend Behavior

| ID | Criterion | Verification | Status |
|----|-----------|--------------|--------|
| AC-FE-01 | Sign in page shows hero + form | Manual | ✅ |
| AC-FE-02 | App shell: sidebar + tabs (Inbox, Sent, Compose, QKD) | Manual | ✅ |
| AC-FE-03 | Mail rows show seal, from/to, encrypted badge, decrypt btn | Manual | ✅ |
| AC-FE-04 | Decrypt reveals subject/body via scramble animation | Manual | ✅ |
| AC-FE-05 | Download button appears only if attachment exists | Manual | ✅ |
| AC-FE-06 | QKD Lab shows gauge, verdict, stats | Manual | ✅ |
| AC-FE-07 | Flash toasts auto-dismiss (6s) | Manual | ✅ |
| AC-FE-08 | Responsive: stacks on ≤760px | Manual | ✅ |
| AC-FE-09 | Reduced motion respected | Manual | ✅ |
| AC-FE-10 | Token persisted in sessionStorage | Manual | ✅ |

---

### 🧪 Test Suite

| ID | Criterion | Status |
|----|-----------|--------|
| AC-TEST-01 | All 12 tests pass (`pytest -q`) | ✅ |
| AC-TEST-02 | Tests isolated (tmp DB + master key per test) | ✅ |
| AC-TEST-03 | Unit tests for QKD + crypto | ✅ |
| AC-TEST-04 | Integration tests for full API flows | ✅ |
| AC-TEST-05 | No flaky tests (deterministic) | ✅ |

---

### 📚 Documentation

| ID | Criterion | Status |
|----|-----------|--------|
| AC-DOC-01 | PRD.md exists with vision, features, stories | ✅ |
| AC-DOC-02 | DESIGN.md documents colors, typography, components | ✅ |
| AC-DOC-03 | TECH_STACK.md lists all deps + versions | ✅ |
| AC-DOC-04 | TASKS.md tracks roadmap + DoD | ✅ |
| AC-DOC-05 | ARCHITECTURE.md shows modules, data flow, security | ✅ |
| AC-DOC-06 | DATABASE_SCHEMA.md has ERD + table defs | ✅ |
| AC-DOC-07 | API_DOCUMENTATION.md has all endpoints + examples | ✅ |
| AC-DOC-08 | USER_FLOWS.md has mermaid flows for all journeys | ✅ |
| AC-DOC-09 | ACCEPTANCE_CRITERIA.md (this file) complete | ✅ |
| AC-DOC-10 | README.md updated with project overview | ✅ |
| AC-DOC-11 | .env.example with all required vars | ✅ |

---

## 🏁 Release Gate Checklist

Before tagging `v1.0.0`:

- [ ] All ✅ criteria verified
- [ ] `pytest -q` passes (12 tests)
- [ ] `python -m uvicorn app.main:app` starts cleanly
- [ ] Frontend loads at `http://localhost:8000`
- [ ] Two users can exchange encrypted mail + attachment
- [ ] Eavesdropper detection works in UI
- [ ] QKD Lab shows both clean/eavesdropper runs
- [ ] No plaintext in `data/qmail.db` (verified by test)
- [ ] All `.md` files in `Doc/` render correctly
- [ ] `.env.example` copied to `.env` works

---

*Acceptance Criteria v1.0 • [Back to README](../README.md)*