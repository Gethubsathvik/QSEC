# 📋 Product Requirements Document (PRD)

> **Project:** Quantum Secure Email (QSEC)  
> **Version:** 1.0.0  
> **Status:** MVP Complete  
> **Last Updated:** 2026-12-09

---

## 🎯 Product Vision

Build a **quantum-resistant email client** where every message and attachment is encrypted with a unique key generated via **BB84 Quantum Key Distribution (QKD)**. The system demonstrates post-quantum cryptography principles using simulated quantum channels, providing a foundation for future hardware QKD integration.

---

## 👥 Target Users

| Persona | Description | Primary Needs |
|---------|-------------|---------------|
| **Security Researchers** | Cryptography enthusiasts, academics | Verify QKD protocol implementation, test eavesdropper detection |
| **Developers** | Backend/frontend engineers learning quantum crypto | Understand BB84 + AES-GCM integration patterns |
| **Privacy Advocates** | Users seeking quantum-safe communication | Per-message encryption, forward secrecy demonstration |

---

## 🏆 Core Features (MVP)

### 1. 🔐 User Authentication
- **Signup/Login** with scrypt password hashing (N=2¹⁴, r=8, p=1)
- **Bearer token sessions** (12-hour expiry, SHA-256 hashed storage)
- **Timing-safe** credential verification

### 2. 📨 Encrypted Mail Composition
- **Per-message BB84 key generation** (256-bit AES key via SHA3-256 privacy amplification)
- **AES-256-GCM encryption** for subject, body, and attachments
- **Eavesdropper simulation** (intercept-resend attack → ~25% QBER → key discarded)
- **5 MB attachment limit** with encrypted filename storage

### 3. 📥 Encrypted Mail Retrieval
- **Opaque inbox/sent lists** (no plaintext metadata leakage)
- **On-demand decryption** via `POST /api/mails/{id}/decrypt`
- **Attachment download** with integrity verification
- **Sender/recipient access control** (404 for unauthorized users)

### 4. 🧪 QKD Lab (Educational)
- **Clean channel run** (QBER = 0%, key accepted)
- **Eavesdropper run** (QBER ≈ 25%, key rejected > 11% threshold)
- **Real-time statistics**: qubits sent, sifted bits, sample size, QBER, attempts

---

## 🚫 Out of Scope (MVP)

| Feature | Reason |
|---------|--------|
| Real SMTP/IMAP delivery | Protocol complexity; focus on crypto core |
| Email verification / password reset | Auth simplicity for demo |
| Rate limiting / DDoS protection | Single-user demo scope |
| HTTPS/TLS termination | Deploy behind reverse proxy |
| Multiple recipients | Per-mail key design complexity |
| Per-user asymmetric key pairs | Symmetric QKD key model |
| Channel noise/error correction | Clean simulation baseline |

---

## 📊 Success Metrics

| Metric | Target |
|--------|--------|
| **Test coverage** | 100% of crypto/QKD logic + API contracts |
| **Eavesdropper detection rate** | > 99% (QBER > 11% threshold) |
| **Key uniqueness** | Cryptographically distinct per message |
| **Plaintext leakage** | Zero (verified by integration test) |
| **Response time** | < 200ms for crypto operations |

---

## 🔄 User Stories

| ID | Story | Priority |
|----|-------|----------|
| US-01 | As a user, I want to sign up with a username/password so I can access the mail system | 🔴 Critical |
| US-02 | As a user, I want to compose and send an encrypted email that gets a fresh quantum key | 🔴 Critical |
| US-03 | As a recipient, I want to see an encrypted mail in my inbox without seeing its content | 🔴 Critical |
| US-04 | As a recipient, I want to click "Decrypt" to read the message using the quantum key | 🔴 Critical |
| US-05 | As a user, I want to simulate an eavesdropper and see the key rejected | 🟡 High |
| US-06 | As a researcher, I want to run BB84 in the QKD Lab and view statistics | 🟡 High |
| US-07 | As a sender, I want to attach a file (≤5 MB) that gets encrypted with the same quantum key | 🟡 High |

---

## 🛡️ Security Requirements

| Requirement | Implementation |
|-------------|----------------|
| **Password storage** | scrypt (N=16384, r=8, p=1, dkLen=32) + 16-byte salt |
| **Session tokens** | URL-safe 32-byte random, SHA-256 hashed in DB |
| **Message encryption** | AES-256-GCM (12-byte nonce, AAD support) |
| **Key wrapping at rest** | Master key (env/file) encrypts QKD keys with AAD `"qkd-key"` |
| **Eavesdropper detection** | QBER > 11% → abort, discard key, reject send |
| **Forward secrecy** | Per-message keys; compromise of one ≠ others |
| **Integrity** | GCM auth tag validates ciphertext + AAD |

---

## 📦 Deliverables

- [x] FastAPI backend with all API endpoints
- [x] BB84 simulation with eavesdropper detection
- [x] AES-256-GCM encryption layer
- [x] SQLite schema with indexes
- [x] Single-page vanilla JS frontend
- [x] 12 integration tests covering all flows
- [x] This documentation suite

---

## 🗓️ Timeline

| Phase | Duration | Status |
|-------|----------|--------|
| Core crypto + QKD | Week 1 | ✅ Done |
| API + Database | Week 1 | ✅ Done |
| Frontend | Week 1 | ✅ Done |
| Testing | Week 1 | ✅ Done |
| Documentation | **Now** | 🔄 In Progress |

---

*Generated for Quantum Secure Email MVP • [Back to README](../README.md)*