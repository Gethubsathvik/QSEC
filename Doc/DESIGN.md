# 🎨 DESIGN.md — UI/UX Guidelines

> **Project:** Quantum Secure Email  
> **Design System:** "Optics Bench" — cool greys, white sheets, single photon-indigo beam

---

## 🌈 Color Palette

| Role | Token | Hex | Usage |
|------|-------|-----|-------|
| **Bench (bg)** | `--bench` | `#E7ECEF` | Page background |
| **Sheet (cards)** | `--sheet` | `#FFFFFF` | Panels, modals, forms |
| **Ink (text)** | `--ink` | `#0F1720` | Primary text, dark sidebar |
| **Mute (secondary)** | `--mute` | `#5B6773` | Labels, timestamps, hints |
| **Rule (borders)** | `--rule` | `#CCD5DB` | Dividers, input borders |
| **Beam (primary)** | `--beam` | `#4B3BFF` | CTAs, active nav, focus ring |
| **Beam Soft** | `--beam-soft` | `#ECEAFF` | Badge backgrounds, hover states |
| **Safe (success)** | `--safe` | `#0E8A6B` | Decrypted state, clean QBER |
| **Safe Soft** | `--safe-soft` | `#DDF3EC` | Success toasts, gauge fill |
| **Breach (danger)** | `--breach` | `#D6284A` | Errors, eavesdropper detected |
| **Breach Soft** | `--breach-soft` | `#FBE3E8` | Error toasts, bad gauge fill |

---

## 🔤 Typography

| Scale | Font Family | Weight | Size/Line-height |
|-------|-------------|--------|------------------|
| **Display** | `"Bricolage Grotesque", "IBM Plex Sans", system-ui` | 700 | `clamp(34px, 4.4vw, 58px) / 1.02` |
| **Heading (h3)** | `"Bricolage Grotesque", "IBM Plex Sans", system-ui` | 700 | `28px / 1.1` |
| **Body** | `"IBM Plex Sans", system-ui, "Segoe UI", sans-serif` | 400/500 | `16px / 1.55` |
| **Mono** | `"IBM Plex Mono", ui-monospace, Consolas, monospace` | 400 | `16px / 1.65` (decrypted body) |
| **UI/Small** | `"IBM Plex Sans", system-ui` | 400/500 | `13-14px` |

**Loading:** Google Fonts preconnect + `display=swap` for zero CLS.

---

## 🧩 Component Library

### Buttons
```css
/* Primary */
button { background: var(--beam); border: 1.5px solid var(--beam); color: #fff; }

/* Ghost */
button.ghost { background: transparent; color: var(--ink); border-color: var(--rule); }

/* States */
:hover  → background: #3A2BE6 (primary) / var(--bench) (ghost)
:active → transform: translateY(1px)
:disabled → opacity: 0.55; cursor: wait
```

### Inputs
- **Border:** `1.5px solid var(--rule)` → focus: `var(--beam)` + `box-shadow: 0 0 0 3px var(--beam-soft)`
- **Radius:** `6px`
- **Padding:** `11px 12px`
- **Textarea:** `resize: vertical; min-height: 150px`

### Cards (`.sheet`)
- **Background:** `var(--sheet)`
- **Border:** `1px solid var(--rule)`
- **Radius:** `10px`
- **Padding:** `24px`

### Navigation (Sidebar)
- **Dark theme:** `background: var(--ink); color: #fff`
- **Item hover:** `background: #1B2633`
- **Active:** `background: var(--beam); color: #fff`
- **Icons:** Inline SVG symbols (24×24 viewBox)

### Flash Messages (`#flash`)
- **Position:** Fixed top-right, z-index 5
- **Success:** `.msg.ok` → `var(--safe-soft)` bg, `var(--safe)` left border
- **Error:** `.msg.err` → `var(--breach-soft)` bg, `var(--breach)` left border
- **Auto-dismiss:** 6 seconds

### Mail Row (`.mail`)
- **Grid:** `auto 1fr auto` (seal · info · action)
- **Seal:** 40px circle, `var(--beam-soft)` bg, lock icon
- **Meta:** `var(--mute)` text, `.lock` in `var(--safe)` for "Encrypted"
- **Hover:** Subtle row highlight via `var(--bench)`

### QKD Gauge (`.gauge`)
- **Track:** `var(--bench)`, 18px height, rounded
- **Fill:** `var(--safe)` (clean) / `var(--breach)` (eavesdropper)
- **Threshold marker:** 2px `var(--ink)` line at 44% (11% QBER)
- **Animation:** `cubic-bezier(.2,.8,.2,1)` width transition

---

## 📱 Responsive Breakpoints

| Breakpoint | Layout Changes |
|------------|----------------|
| **> 760px** | Two-column: 232px sidebar + fluid main |
| **≤ 760px** | Stacked: sidebar becomes horizontal bar, hide wordmark/who, mail grid collapses |

---

## ♿ Accessibility

- **Focus visible:** `outline: 3px solid var(--beam); outline-offset: 2px`
- **Reduced motion:** `@media (prefers-reduced-motion: reduce)` disables beam animation + gauge transition + decrypt scramble
- **ARIA:** `role="status" aria-live="polite"` on flash, `aria-label` on nav/gauge
- **Semantic HTML:** `<section>`, `<nav>`, `<main>`, `<button>`, `<label>`
- **Contrast:** All text ≥ 4.5:1 against backgrounds

---

## 🎬 Motion & Interaction

| Interaction | Duration | Easing |
|-------------|----------|--------|
| Beam SVG dash flow | 2.2s | linear (infinite) |
| Gauge fill | 0.7s | `cubic-bezier(.2,.8,.2,1)` |
| Decrypt reveal scramble | 8-24 steps × 30ms | per-frame random glyphs |
| Button hover/active | 0.15s / 0.1s | ease-out |
| Viewer scroll | smooth (respects reduced-motion) | — |

---

## 🧪 Design Tokens (CSS Custom Properties)

```css
:root {
  /* Colors */
  --bench:#E7ECEF; --sheet:#FFFFFF; --ink:#0F1720;
  --mute:#5B6773; --rule:#CCD5DB;
  --beam:#4B3BFF; --beam-soft:#ECEAFF;
  --safe:#0E8A6B; --safe-soft:#DDF3EC;
  --breach:#D6284A; --breach-soft:#FBE3E8;

  /* Fonts */
  --display:"Bricolage Grotesque","IBM Plex Sans",system-ui,sans-serif;
  --body:"IBM Plex Sans",system-ui,"Segoe UI",sans-serif;
  --mono:"IBM Plex Mono",ui-monospace,Consolas,monospace;

  /* Spacing */
  --space-1: 4px; --space-2: 8px; --space-3: 16px; --space-4: 24px; --space-5: 32px;
  --radius-sm: 6px; --radius-md: 10px; --radius-full: 999px;
}
```

---

## 📐 Layout Grid

```
┌─────────────────────────────────────────────────────┐
│  #auth (sign in)          │  min-height: 100vh      │
│  ├─ .auth-hero (1.1fr)    │  dark, beam SVG bg      │
│  └─ .auth-form (1fr)      │  centered panel, max 380px
├─────────────────────────────────────────────────────┤
│  #app (signed in)         │  grid: 232px / 1fr      │
│  ├─ aside (sticky)        │  nav + who              │
│  └─ main (max 920px)      │  tabs + viewer          │
└─────────────────────────────────────────────────────┘
```

---

## 🔄 State-Driven UI

| State | Visual Treatment |
|-------|------------------|
| **Unauthenticated** | `#auth` visible, `#app` hidden |
| **Authenticated** | `#app` visible, sidebar shows username |
| **Mail encrypted** | `.seal` lock icon, "Encrypted" badge in `var(--safe)` |
| **Mail decrypted** | `#viewer` slides in, body reveals via scramble animation |
| **QKD clean** | Green verdict, safe gauge fill |
| **QKD eavesdropper** | Red verdict, breach gauge fill, "Key discarded" |

---

*Design system v1.0 • Matches `static/index.html` implementation • [Back to README](../README.md)*