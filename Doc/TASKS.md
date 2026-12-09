# 📋 TASKS.md — Development Roadmap

> **Project:** Quantum Secure Email  
> **Methodology:** Feature-based, test-driven, documentation-first

---

## ✅ Phase 0: Foundation (Complete)

| Task | Status | Notes |
|------|--------|-------|
| Project scaffolding | ✅ Done | FastAPI + SQLite + static/ |
| BB84 simulation (`qkd.py`) | ✅ Done | Clean + eavesdropper, privacy amp |
| Crypto primitives (`crypto.py`) | ✅ Done | AES-GCM, scrypt, token hash |
| Database schema (`db.py`) | ✅ Done | Users, sessions, qkd_keys, mails, attachments |
| Master key management | ✅ Done | Env var or file (0600) |

---

## ✅ Phase 1: Core API (Complete)

| Task | Status | Endpoints |
|------|--------|-----------|
| Auth: signup/login/logout | ✅ Done | `POST /api/signup`, `/login`, `/logout` |
| Session validation | ✅ Done | `Depends(current_user)` |
| User listing | ✅ Done | `GET /api/users` |
| Compose mail (BB84 + encrypt) | ✅ Done | `POST /api/mails` |
| Inbox / Sent listing | ✅ Done | `GET /api/mails/inbox`, `/sent` |
| Decrypt mail | ✅ Done | `POST /api/mails/{id}/decrypt` |
| Download attachment | ✅ Done | `GET /api/mails/{id}/attachment` |
| QKD Lab demo | ✅ Done | `GET /api/qkd/demo` |

---

## ✅ Phase 2: Frontend (Complete)

| Task | Status | Details |
|------|--------|---------|
| Sign in page | ✅ Done | Hero + form, beam animation |
| App shell (sidebar + tabs) | ✅ Done | Responsive, sticky nav |
| Inbox / Sent views | ✅ Done | Encrypted badges, decrypt buttons |
| Compose form | ✅ Done | To dropdown, subject, body, file, eavesdropper checkbox |
| QKD Lab UI | ✅ Done | Gauge, verdict, stats |
| Decrypt viewer | ✅ Done | Scramble reveal animation |
| Flash notifications | ✅ Done | Auto-dismiss, success/error |

---

## ✅ Phase 3: Testing (Complete)

| Test | Status | Coverage |
|------|--------|----------|
| BB84 clean channel | ✅ Done | QBER=0, sift ratio ~50% |
| BB84 unique keys | ✅ Done | Cryptographic uniqueness |
| BB84 eavesdropper detection | ✅ Done | 5 runs, QBER 15-40% |
| AES roundtrip + tamper | ✅ Done | Wrong key / bit flip rejected |
| Auth rules | ✅ Done | Validation, dup, timing-safe |
| Full mail flow + attachment | ✅ Done | End-to-end encrypt/decrypt |
| DB holds no plaintext | ✅ Done | Raw SQLite scan for markers |
| Third-party cannot read | ✅ Done | 404 for unauthorized |
| Eavesdropper blocks send | ✅ Done | 409, inbox empty |
| Tampered ciphertext rejected | ✅ Done | DB bit flip → 422 |
| Validation edge cases | ✅ Done | 404 ghost, 422 empty, 413 big |
| Logout invalidates token | ✅ Done | 401 after logout |

---

## 🔄 Phase 4: Documentation (In Progress)

| Doc | Status | Target |
|-----|--------|--------|
| PRD.md | ✅ Done | Product requirements |
| DESIGN.md | ✅ Done | UI/UX guidelines |
| TECH_STACK.md | ✅ Done | Technology decisions |
| TASKS.md | 🔄 This file | Roadmap |
| ARCHITECTURE.md | ⏳ Pending | System architecture |
| DATABASE_SCHEMA.md | ⏳ Pending | Schema + ERD |
| API_DOCUMENTATION.md | ⏳ Pending | OpenAPI + examples |
| USER_FLOWS.md | ⏳ Pending | Journey maps |
| ACCEPTANCE_CRITERIA.md | ⏳ Pending | Definition of done |
| README.md | ⏳ Pending | Updated overview |
| .env.example | ⏳ Pending | Environment template |

---

## 🚀 Phase 5: Hardening (Planned)

| Task | Priority | Effort |
|------|----------|--------|
| Rate limiting (slowapi) | 🟡 High | Low |
| Structured logging (structlog) | 🟡 High | Low |
| Health/readiness endpoints | 🟡 High | Low |
| OpenAPI spec export | 🟡 High | Low |
| Dockerfile + docker-compose | 🟢 Medium | Low |
| GitHub Actions CI | 🟢 Medium | Low |
| Pre-commit hooks (ruff, black, mypy) | 🟢 Medium | Low |
| Property-based QKD tests (Hypothesis) | 🔵 Low | Medium |

---

## 🌟 Phase 6: Extensions (Future)

| Feature | Description | Complexity |
|---------|-------------|------------|
| **Real QKD device driver** | Swap `run_bb84()` for hardware API | Medium |
| **PostgreSQL migration** | Asyncpg, connection pool, migrations | Medium |
| **Per-user key pairs (hybrid)** | Kyber/Dilithium + QKD for true E2EE | High |
| **SMTP/IMAP bridge** | Send/receive real email | High |
| **Multi-recipient** | Key wrapping per recipient | Medium |
| **WebSocket live updates** | Push inbox changes | Low |
| **PWA / offline support** | Service worker, IndexedDB | Medium |
| **Admin dashboard** | User mgmt, audit logs, QKD stats | Medium |

---

## 📅 Sprint Cadence (Suggested)

| Sprint | Focus | Duration |
|--------|-------|----------|
| Sprint 0 | Foundation + Core API | 1 week |
| Sprint 1 | Frontend + Testing | 1 week |
| Sprint 2 | Documentation + Hardening | 1 week |
| Sprint 3 | CI/CD + Docker | 1 week |
| Sprint 4+ | Extensions (per roadmap) | 2-week cycles |

---

## 🎯 Definition of Ready (DoR)

- [ ] Task has clear acceptance criteria
- [ ] Dependencies identified
- [ ] Test approach defined
- [ ] Documentation impact assessed

## ✅ Definition of Done (DoD)

- [ ] Code passes all tests (`pytest -q`)
- [ ] Type hints + mypy clean (if enabled)
- [ ] Lint clean (ruff/black)
- [ ] Documentation updated
- [ ] No plaintext in DB (verified)
- [ ] Security review (crypto changes)

---

*Roadmap v1.0 • Updated 2026-12-09 • [Back to README](../README.md)*