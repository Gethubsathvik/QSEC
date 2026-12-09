# 👤 USER_FLOWS.md — User Journeys

> **Project:** Quantum Secure Email  
> **Format:** Mermaid flowcharts + step-by-step narratives

---

## 🎬 Flow 1: First-Time User Onboarding

```mermaid
flowchart TD
    A[Landing Page] --> B{Has Account?}
    B -- No --> C[Click Sign Up]
    C --> D[Enter Username + Password]
    D --> E{Valid?}
    E -- No --> F[Show Inline Error]
    F --> D
    E -- Yes --> G[POST /api/signup]
    G --> H{201 Created?}
    H -- No --> I[Show Error Toast]
    I --> D
    H -- Yes --> J[Show Success Toast]
    J --> K[Auto-focus Login Form]
    K --> L[Enter Credentials]
    L --> M[POST /api/login]
    M --> N{200 OK?}
    N -- No --> O[Show Error Toast]
    O --> L
    N -- Yes --> P[Store Token in sessionStorage]
    P --> Q[Redirect to App Shell]
    Q --> R[Load Inbox Tab]
```

### Steps
1. **Landing** — Hero with beam animation, "Mail with its own key every time"
2. **Sign Up** — Username (3-32, alnum + `._-`), Password (≥8)
3. **Validation** — Client-side + server 422/409
4. **Login** — Same form, `POST /api/login` → token
5. **Session** — Token in `sessionStorage`, `Authorization: Bearer` header
6. **App Shell** — Sidebar (Inbox, Sent, Compose, QKD Lab), username badge

---

## 📬 Flow 2: Send Encrypted Mail

```mermaid
flowchart TD
    A[Compose Tab] --> B[Load Users Dropdown]
    B --> C[Fill To, Subject, Body]
    C --> D{Attach File?}
    D -- Yes --> E[Select File ≤5MB]
    D -- No --> F[Optional: Check Eavesdropper]
    E --> F
    F --> G[Click Generate Key and Send]
    G --> H[POST /api/mails multipart]
    H --> I{BB84 Run}
    I --> J{Eavesdropper?}
    J -- Yes --> K[QBER ~25%]
    K --> L[Raise EavesdropperDetected]
    L --> M[Return 409 + Discard Key]
    M --> N[Show Error Toast]
    J -- No --> O[QBER 0%]
    O --> P[AES-GCM Encrypt Payload]
    P --> Q[Wrap Key with Master Key]
    Q --> R[INSERT mails, qkd_keys, attachments]
    R --> S[Return 201 + QKD Summary]
    S --> T[Show Success Toast]
    T --> U[Clear Form]
```

### Steps
1. **Compose** — Dropdown loads `GET /api/users`
2. **Form** — To (required), Subject, Body, File (≤5MB), Eavesdropper checkbox
3. **Send** — `POST /api/mails` with `FormData`
4. **BB84** — Server runs `qkd.run_bb84(eavesdropper=checkbox)`
   - Clean: 1536 qubits → ~768 sifted → 256-bit key
   - Eavesdropper: QBER ≈ 25% → exception → 409, key discarded
5. **Encrypt** — `AES-GCM(key, JSON{subject,body})` + attachments
6. **Store** — Payload + wrapped key + encrypted attachment
7. **Response** — Mail ID + QKD stats toast

---

## 📥 Flow 3: Read Encrypted Mail

```mermaid
flowchart TD
    A[Inbox/Sent Tab] --> B[GET /api/mails/inbox or /sent]
    B --> C[Render Mail Rows]
    C --> D[Each Row: Seal + From/To + Encrypted Badge + Decrypt Btn]
    D --> E[User Clicks Decrypt]
    E --> F[POST /api/mails/{id}/decrypt]
    F --> G{Authorized?}
    G -- No --> H[404 Mail Not Found]
    H --> I[Show Error Toast]
    G -- Yes --> J[Load Wrapped Key]
    J --> K[Unwrap with Master Key]
    K --> L[AES-GCM Decrypt Payload]
    L --> M{Auth Tag Valid?}
    M -- No --> N[422 DecryptionError]
    N --> I
    M -- Yes --> O[Parse JSON subject/body]
    O --> P[Load Attachment Metadata]
    P --> Q[Render Viewer Panel]
    Q --> R[Scramble Reveal Animation]
    R --> S[Show Download Button if Attachment]
```

### Steps
1. **List** — Opaque rows: sender/recipient, timestamp, size, "Encrypted" badge
2. **Decrypt** — Click → `POST /api/mails/{id}/decrypt`
3. **AuthZ** — Server checks `sender_id = user OR recipient_id = user` → 404 if not
4. **Key Unwrap** — `master_key` decrypts `qkd_keys.wrapped_key` (AAD=`"qkd-key"`)
5. **Decrypt** — QKD key decrypts `mails.payload` → `{subject, body}`
6. **Attachment** — If exists, decrypt `filename_enc` + show download button
7. **Reveal** — Scramble animation (respects `prefers-reduced-motion`)

---

## 📎 Flow 4: Download Attachment

```mermaid
flowchart TD
    A[Viewer Panel] --> B[Click Download Button]
    B --> C[GET /api/mails/{id}/attachment]
    C --> D{Authorized + Has Attachment?}
    D -- No --> E[404]
    E --> F[Show Error Toast]
    D -- Yes --> G[Load Key + Decrypt filename_enc + data]
    G --> H{AES-GCM Valid?}
    H -- No --> I[422 DecryptionError]
    I --> F
    H -- Yes --> J[Return Blob + Content-Disposition]
    J --> K[Browser Save As Dialog]
```

---

## 🧪 Flow 5: QKD Lab Experiment

```mermaid
flowchart TD
    A[QKD Lab Tab] --> B[Click Run without Eavesdropper]
    B --> C[GET /api/qkd/demo?eavesdropper=false]
    C --> D[Render Gauge + Verdict + Stats]
    D --> E{User Clicks Run with Eavesdropper}
    E --> F[GET /api/qkd/demo?eavesdropper=true]
    F --> G[Render: Red Gauge, Bad Verdict, ~25% QBER]
    G --> H[Explain: Intercept-Resend → 25% Error Rate]
```

### Stats Shown
| Clean Channel | Eavesdropper |
|---------------|--------------|
| Qubits sent: 1536 | Qubits sent: 1536 |
| Sifted bits: ~768 | Sifted bits: ~768 |
| Bits sampled: ~192 | Bits sampled: ~192 |
| QBER: 0.0% | QBER: ~25% |
| Key length: 256 bits | Key discarded |
| Attempts: 1 | Attempts: 1 |
| Verdict: ✅ Channel clean | Verdict: ❌ Eavesdropper detected |

---

## 🚪 Flow 6: Logout

```mermaid
flowchart TD
    A[Click Logout in Sidebar] --> B[POST /api/logout]
    B --> C[Server DELETE sessions WHERE token_hash]
    C --> D[Client Clear sessionStorage]
    D --> E[Show Auth Page]
```

---

## 🔄 State Transitions

| From | Trigger | To |
|------|---------|----|
| `Unauthenticated` | Successful login | `Authenticated (Inbox)` |
| `Authenticated` | Click tab | `Authenticated (Tab)` |
| `Authenticated (Inbox)` | Click Decrypt | `Authenticated (Viewer Open)` |
| `Authenticated (Viewer)` | Click Download | `Authenticated (Viewer + Download)` |
| `Authenticated` | Click Logout | `Unauthenticated` |
| `Authenticated` | Token expires (12h) | `Unauthenticated` (401 on next request) |

---

## 📱 Responsive Behavior

| Breakpoint | Inbox/Sent | Compose | QKD Lab | Viewer |
|------------|------------|---------|---------|--------|
| **Desktop (>760px)** | Sidebar + Main | Two-col grid | Full gauge | Slide-in panel |
| **Mobile (≤760px)** | Stacked, no sidebar | Single col | Compact gauge | Full-screen modal |

---

*User Flows v1.0 • [Back to README](../README.md)*