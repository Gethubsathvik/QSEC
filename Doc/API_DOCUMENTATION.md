# 📡 API_DOCUMENTATION.md — API Specifications

> **Project:** Quantum Secure Email  
> **Base URL:** `http://localhost:8000/api` (dev)  
> **Format:** JSON request/response  
> **Auth:** `Authorization: Bearer <token>` header

---

## 🔐 Authentication

### `POST /api/signup`
Create a new account.

**Request:**
```json
{
  "username": "alice",
  "password": "password123"
}
```

**Constraints:**
- Username: 3–32 chars, `[A-Za-z0-9_.-]`
- Password: ≥ 8 chars

**Responses:**
| Code | Body |
|------|------|
| `201` | `{"message": "Account created"}` |
| `422` | `{"detail": "Username must be 3-32 chars..."}` |
| `409` | `{"detail": "Username already taken"}` |

---

### `POST /api/login`
Obtain a session token.

**Request:**
```json
{
  "username": "alice",
  "password": "password123"
}
```

**Responses:**
| Code | Body |
|------|------|
| `200` | `{"token": "urlsafe-token-32bytes", "username": "alice"}` |
| `401` | `{"detail": "Invalid username or password"}` |

**Token:** 32-byte URL-safe, 12-hour expiry, stored as SHA-256 hash.

---

### `POST /api/logout`
Revoke current session.

**Headers:** `Authorization: Bearer <token>`

**Responses:**
| Code | Body |
|------|------|
| `200` | `{"message": "Logged out"}` |
| `401` | `{"detail": "Not authenticated"}` |

---

### `GET /api/users`
List other users (for compose dropdown).

**Headers:** `Authorization: Bearer <token>`

**Responses:**
| Code | Body |
|------|------|
| `200` | `["bob", "carol", ...]` |
| `401` | `{"detail": "Not authenticated"}` |

---

## 🧪 QKD Lab

### `GET /api/qkd/demo`
Run BB84 simulation, return statistics (never returns key material).

**Headers:** `Authorization: Bearer <token>`

**Query Params:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `eavesdropper` | `boolean` | `false` | Simulate intercept-resend attack |

**Responses:**
| Code | Body |
|------|------|
| `200` (clean) | `{"status": "key_established", "qubits_sent": 1536, "sifted_bits": 768, "qber_sample": 192, "qber": 0.0, "key_bits": 256, "attempts": 1, "eavesdropper_simulated": false}` |
| `200` (eavesdropper) | `{"status": "aborted", "reason": "Eavesdropper suspected (QBER 25.0% > 11%)", "qber": 0.25}` |

**QBER Threshold:** 11% (standard BB84 abort)

---

## 📨 Mail Operations

### `POST /api/mails`
Compose and send an encrypted mail.

**Headers:** `Authorization: Bearer <token>`  
**Content-Type:** `multipart/form-data`

**Form Fields:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `to` | `string` | Yes | Recipient username |
| `subject` | `string` | No | Default: `""` |
| `body` | `string` | No* | Default: `""` |
| `simulate_eavesdropper` | `boolean` | No | Default: `false` |
| `file` | `file` | No* | Attachment (≤ 5 MB) |

*Either `body` or `file` required.

**Responses:**
| Code | Body |
|------|------|
| `201` | `{"id": 123, "message": "Encrypted with quantum-generated key and sent", "qkd": {...}}` |
| `404` | `{"detail": "Recipient 'ghost' not found"}` |
| `409` (eavesdropper) | `{"detail": {"error": "eavesdropper_detected", "qber": 0.25, "message": "Quantum channel compromised..."}}` |
| `413` | `{"detail": "Attachment exceeds 5 MB limit"}` |
| `422` | `{"detail": "Message body or attachment required"}` |
| `401` | `{"detail": "Not authenticated"}` |

**QKD Summary Fields:**
```json
{
  "qubits_sent": 1536,
  "sifted_bits": 768,
  "qber_sample": 192,
  "qber": 0.0,
  "key_bits": 256,
  "attempts": 1,
  "eavesdropper_simulated": false
}
```

---

### `GET /api/mails/inbox`
List received mails (opaque, encrypted only).

**Headers:** `Authorization: Bearer <token>`

**Responses:**
| Code | Body |
|------|------|
| `200` | `[{"id": 1, "created_at": "2026-12-09T10:30:00+00:00", "other": "alice", "attachments": 1, "size": 2048, "encrypted": true}, ...]` |
| `401` | `{"detail": "Not authenticated"}` |

**Fields:**
- `other`: Sender username
- `attachments`: Count
- `size`: Payload byte length
- `encrypted`: Always `true` (list never exposes plaintext)

---

### `GET /api/mails/sent`
List sent mails (same shape as inbox).

**Headers:** `Authorization: Bearer <token>`

**Responses:** Same as inbox, `other` = recipient username.

---

### `POST /api/mails/{mail_id}/decrypt`
Decrypt a mail (sender or recipient only).

**Headers:** `Authorization: Bearer <token>`

**Path Params:**
| Param | Type | Description |
|-------|------|-------------|
| `mail_id` | `integer` | Mail ID |

**Responses:**
| Code | Body |
|------|------|
| `200` | `{"id": 1, "subject": "Hello", "body": "World", "attachment": {"filename": "doc.pdf", "size": 1024}}` |
| `404` | `{"detail": "Mail not found"}` (also for unauthorized) |
| `422` | `{"detail": "Authentication failed - data tampered or wrong key"}` |
| `401` | `{"detail": "Not authenticated"}` |

**Attachment:** `null` if none.

---

### `GET /api/mails/{mail_id}/attachment`
Download decrypted attachment.

**Headers:** `Authorization: Bearer <token>`

**Path Params:**
| Param | Type | Description |
|-------|------|-------------|
| `mail_id` | `integer` | Mail ID |

**Responses:**
| Code | Body |
|------|------|
| `200` | Binary file, `Content-Disposition: attachment; filename="..."` |
| `404` | `{"detail": "No attachment"}` or `{"detail": "Mail not found"}` |
| `422` | `{"detail": "Authentication failed..."}` |
| `401` | `{"detail": "Not authenticated"}` |

---

## ❌ Error Response Format

All errors follow FastAPI standard:

```json
{
  "detail": "Human-readable message"
}
```

Or structured (e.g., eavesdropper):

```json
{
  "detail": {
    "error": "eavesdropper_detected",
    "qber": 0.2512,
    "message": "Quantum channel compromised - key discarded, message NOT sent."
  }
}
```

**HTTP Status Codes:**
| Code | Meaning |
|------|---------|
| `200` | Success |
| `201` | Created |
| `400` | Bad request (validation) |
| `401` | Unauthorized (missing/invalid/expired token) |
| `404` | Not found (or unauthorized access) |
| `409` | Conflict (eavesdropper detected, duplicate username) |
| `413` | Payload too large |
| `422` | Unprocessable (validation, decryption failure) |
| `500` | Internal server error |

---

## 🔒 Security Headers (Recommended for Production)

Add via nginx:
```
Strict-Transport-Security: max-age=31536000; includeSubDomains
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com;
Referrer-Policy: strict-origin-when-cross-origin
```

---

## 📖 OpenAPI / Swagger UI

**Dev:** `http://localhost:8000/docs` (auto-generated from FastAPI)  
**ReDoc:** `http://localhost:8000/redoc`

Export spec:
```bash
curl http://localhost:8000/openapi.json > openapi.json
```

---

*API v1.0 • [Back to README](../README.md)*