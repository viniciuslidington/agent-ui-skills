---
name: ui-ux-polish
description: >-
  Elevates flat, generic, or visually cluttered Web, PWA, and Mobile (Flutter,
  React Native/Expo, SwiftUI, Jetpack Compose) interfaces into cohesive,
  high-craft UI/UX through a structured 6-pass workflow: visual hierarchy & 20
  cognitive/Gestalt UX laws (Hick, Von Restorff, Doherty, Peak-End, Jakob,
  Miller, Gestalt grouping, Recognition, Goal-Gradient, Serial Position,
  Tesler, Postel, Occam, Feedback Loops), 8-point spatial grid & Fitts's Law
  ergonomics, 4-level type scale, full-bleed edge-to-edge composition,
  layered glass, and ambient light with tactile surface volume.
  Use when asked to polish, redesign, modernize, audit, or elevate a screen,
  dashboard, landing view, component, or design-token system instead of
  applying vague styling tweaks. Don't use for motion physics, springs, or
  interactive micro-interactions (use companion skill ui-motion-craft), backend
  APIs, database schemas, CI/CD pipelines, infrastructure scripts, non-UI
  business logic, or unit-test scaffolding.
---

# UI/UX Polish — 6-Pass Cross-Platform Visual Elevation

Replace vague prompts like *"make it modern"* with six deliberate, ordered passes.
Execute **Structural Foundation (Passes 1–3)** first to establish clarity, cognitive
ergonomics, rhythm, and hierarchy; only then apply **Depth & Atmosphere (Passes 4–6)**
to eliminate flatness without sacrificing legibility or mobile performance.

When working inside an existing design system (Tailwind, shadcn/ui, Material 3,
Cupertino, or custom tokens), **map these 6 passes onto existing semantic tokens**
rather than replacing the underlying component library.

> **Companion Skill (`ui-motion-craft`):** `ui-ux-polish` governs visual hierarchy,
> cognitive UX structure, spatial ergonomics, glass, and tactile surface volume.
> Whenever a task requires animation physics, `< 300ms` timing budgets, or interactive
> micro-interactions (button press, sliding tab indicator, rolling counter, FLIP
> sorting, interruptible springs, drag-and-drop, animated undo), pair with **`ui-motion-craft`**.

---

## Quick Platform Routing (Progressive Disclosure)

Read **only** the companion files required for the active task and stack:

| Target / Need | Reference & Tokens to Read | Reference Example |
| :--- | :--- | :--- |
| **Passes 1–3 Deep Spec** (hierarchy, 8pt math, type) | [references/01-structure-foundation.md](references/01-structure-foundation.md) | — |
| **Passes 4–6 Deep Spec** (hero, glass, ambient light) | [references/02-depth-atmosphere.md](references/02-depth-atmosphere.md) | — |
| **20 UX Laws & Cognitive Ergonomics Playbook** | [references/05-ux-laws-playbook.md](references/05-ux-laws-playbook.md) | — |
| **Web (Vanilla HTML / CSS)** | [references/03-platform-adapters.md](references/03-platform-adapters.md) · [assets/design-tokens.css](assets/design-tokens.css) | [examples/web-pwa-flight-tracker.html](examples/web-pwa-flight-tracker.html) |
| **Web (Tailwind CSS / React / Next.js)** | [references/03-platform-adapters.md](references/03-platform-adapters.md) · [assets/design-tokens.json](assets/design-tokens.json) | [examples/react-tailwind-patterns.tsx](examples/react-tailwind-patterns.tsx) |
| **PWA (Standalone Mobile Web)** | [references/03-platform-adapters.md](references/03-platform-adapters.md) · [assets/design-tokens.css](assets/design-tokens.css) | [examples/web-pwa-flight-tracker.html](examples/web-pwa-flight-tracker.html) |
| **Flutter / React Native (Expo)** | [references/03-platform-adapters.md](references/03-platform-adapters.md) · [assets/design-tokens.json](assets/design-tokens.json) | [examples/mobile-flutter-rn.md](examples/mobile-flutter-rn.md) |
| **Native iOS (SwiftUI) / Android (Compose)** | [references/03-platform-adapters.md](references/03-platform-adapters.md) · [assets/design-tokens.json](assets/design-tokens.json) | — |
| **UI Audit, Anti-Patterns & 100pt Rubric** | [references/04-anti-patterns-and-audit.md](references/04-anti-patterns-and-audit.md) | [scripts/audit_ui_tokens.py](scripts/audit_ui_tokens.py) |

---

## Screen Archetype Decision Matrix

Choose the right surface strategy during Step 1 so depth never fights utility:

| Archetype | Pass 4 (Hero / Header) | Pass 5 (Glass Usage) | Pass 6 (Ambient Light) |
| :--- | :--- | :--- | :--- |
| **Immersive / Consumer** *(travel, media, maps, retail)* | Edge-to-edge full-bleed hero behind floating nav + multi-stop scrims | Floating top controls, status pills, and primary bottom/detail sheet (`<= 3` blur regions) | Palette-derived `8%–15%` horizon/radial glow harmonizing with hero tone |
| **Utility / Data-Dense** *(SaaS, fintech, forms, admin)* | Full-bleed tonal architectural header band (no forced stock photography) | Floating command bars, sticky headers, or compact KPI pills only—never behind dense forms or tables | Restrained `6%–10%` overhead tonal wash + `1px` top-edge specular highlight |
| **Mobile / PWA Standalone** *(iOS, Android, installable web)* | `viewport-fit=cover`, dynamic `theme-color`, `dvh`/`svh`, `SafeArea` / `useSafeAreaInsets` | Prefer `1–2` live blur layers; opaque elevated fallback on low-end Android & reduced transparency | Soft radial atmospheric backdrop; zero heavy blur inside scrolling lists |

---

## Step 1: Pre-Edit Audit Protocol

Before editing any UI code, perform a focused 60-second structural audit:

1. **Identify the primary anchor & conventions (Jakob's Law):** Name the **one** value, status, or action the user must grasp in under 3 seconds, and verify navigation/controls match familiar domain conventions.
2. **Inventory visual & cognitive sprawl:** Count distinct font sizes, off-grid spacing values (`10px`, `13px`, `15px`, `18px`), nested bordered boxes, unchunked form/metric walls (Miller), mystery-meat icons (Recognition), and missing loop states.
3. **Classify header composition:** Decide whether the screen warrants an **immersive full-bleed hero** (map, travel, media, product) or a **tonal architectural header band** (dense SaaS, forms, admin tables).
4. **Check platform constraints:** Confirm Light/Dark theme scope, safe-area insets (notches/home indicators), touch-target minimums, and mobile GPU blur limits.
5. **Capture a baseline audit score (existing UI):** Run `python3 scripts/audit_ui_tokens.py <target>` before modifying files so before/after deltas are objective.

---

## Canonical Token Vocabulary

Adopt or map these canonical token names from [assets/design-tokens.css](assets/design-tokens.css)
and [assets/design-tokens.json](assets/design-tokens.json):

- **Spacing (8pt grid):** `--space-1` (`4px` micro only), `--space-2` (`8px`), `--space-4` (`16px`), `--space-6` (`24px`), `--space-8` (`32px`), `--space-12` (`48px`), `--space-16` (`64px`)
- **Concentric Radii:** `--radius-sm` (`8px`), `--radius-md` (`16px`), `--radius-lg` (`24px`), `--radius-xl` (`32px`), `--radius-pill` (`9999px`)
- **4-Level Type Scale:** `--text-display`, `--text-heading`, `--text-body`, `--text-caption`
- **Surfaces & Ink:** `--surface-canvas`, `--surface-elevated`, `--text-primary`, `--text-secondary`, `--text-muted`, `--accent-primary`, `--status-positive`, `--status-warning`, `--status-critical`
- **Glass & Atmosphere:** `--glass-bg`, `--glass-bg-elevated`, `--glass-border`, `--glass-specular`, `--glass-blur` (`16px`), `--glass-saturate` (`140%`), `--glass-shadow`, `--ambient-primary`, `--ambient-secondary`, `--ambient-scrim-top`, `--ambient-scrim-bottom`

---

## Step 2: The 6-Pass Execution Workflow

### Phase A — Structural Foundation (Passes 1–3)
*Deep rules, responsive matrices, and UX law recipes: [references/01-structure-foundation.md](references/01-structure-foundation.md) · [references/05-ux-laws-playbook.md](references/05-ux-laws-playbook.md).*

#### Pass 1: Visual Hierarchy — Put the One Thing First
- **3-second squint test & 3-tier attention:** Blurring the screen must isolate **one** Tier-1 focal anchor; pair Tier 2 immediate context (`2–4` groups) and demote Tier 3 metadata (`--text-muted`).
- **60–30–10 color budget & Von Restorff isolation:** 60% calm canvas (`--surface-canvas`), 30% elevated structural surfaces (`--surface-elevated`), 10% purposeful accent (`--accent-primary` and semantic status). In comparison layouts, isolate **exactly one** recommended choice with an accent border, subtle elevation, and quiet badge.
- **Hick's Law, Miller's Law & Progressive Disclosure:** Cap top-level menus, filter bars, and action sheets at **`3–5` primary options** + `"More ▾"` / `⋯` overflow; chunk dense forms and KPI grids into **`3–5` scannable groups** (Miller's Law) rather than flat 10–15 item walls.
- **Gestalt Grouping (Proximity, Similarity, Common Region):** Replace nested borders with spatial proximity (`2×` outer-vs-inner spacing), keep interactive vs. static affordances visually consistent (**Law of Similarity**), and use at most **one** elevated/tonal region per group (**Law of Common Region**).
- **Recognition, Serial Position, Goal-Gradient & Jakob / Tesler / Occam:** Pair ambiguous icons with visible labels and surface active filters/recents (**Recognition Rather Than Recall**); honor platform conventions (**Jakob's Law**) and place key destinations **first and last** in bars/lists (**Serial Position Effect**); show stepped/seeded progress (**Goal-Gradient Effect**); strip redundant UI (**Occam's Razor**) and absorb complexity in smart defaults (**Tesler's Law**).
- **Doherty Threshold (`< 400ms`), Aesthetic-Usability & Peak-End craft:** Deliver visual state feedback under `400ms` (optimistic UI or layout-matched skeletons), treat aesthetic polish as trust amplification that **never masks broken flows**, and deliberately craft peak value moments and completion states (pair with `ui-motion-craft` for animation choreography).

#### Pass 2: 8-Point Spatial Grid — Give Everything Room to Breathe
- Snap layout padding, margins, and gaps strictly to `8px` multiples (`--space-2` through `--space-16`), allowing `--space-1` (`4px`) **only** as a micro half-step.
- **Concentric corner radii:** Maintain optical parallelism with `R_outer = R_inner + padding` (e.g., `24px` outer sheet containing `16px` inner card with `8px` inset, or `16px` outer card containing `8px` control with `8px` padding).
- **Fitts's Law ergonomics & safe areas:** Pair minimum tap targets (`44×44px` Web/PWA, `44×44pt` iOS, `48×48dp` Android) with ergonomic proximity—place generously sized primary CTAs inside the mobile thumb zone or near desktop pointer focus, and honor safe-area insets (`env(safe-area-inset-*)`, Flutter `SafeArea`, RN `useSafeAreaInsets()`).
- **Forgiving Forms & Closed Feedback Loops (Postel's Law & Feedback Loops):** Accept flexible input formats (spaces, dashes, country codes, mixed case) and normalize cleanly without scolding mid-typing; design every flow across all 6 loop states (`idle → press → pending → success → error + recovery → empty`).

#### Pass 3: Constrained Type Scale — Cut Font Sizes Down to Four
Standardize every screen to **at most 4 distinct semantic font sizes** (do not invent a 5th ad-hoc size):

| Token / Role | Size Range | Weight / LH / Tracking | Primary Use |
| :--- | :--- | :--- | :--- |
| `--text-display` | `36px–48px` (`clamp(2.25rem, 4vw + 1rem, 3rem)`) | `600–700` · `1.08` · `-0.025em` | Single primary KPI, timer, or hero headline |
| `--text-heading` | `18px–22px` (`clamp(1.125rem, 1vw + 0.9rem, 1.375rem)`) | `600` · `1.25` · `-0.01em` | Section headers, entity/route codes, sheet titles |
| `--text-body` | `14px–16px` (`1rem`) | `400–500` · `1.5` · `0` | Readable copy, primary values, controls |
| `--text-caption` | `11px–12px` (`0.75rem`) | `500` · `1.3` · `+0.01em` (`+0.04em` caps) | Field labels, timestamps, status pills, units |

- Always apply **tabular numerals** (`font-variant-numeric: tabular-nums`, `FontFeature.tabularFigures()`, `fontVariant: ['tabular-nums']`, `.monospacedDigit()`) on metrics, prices, countdowns, and coordinates.
- Separate **value vs. unit** visually (bold primary numeral paired with muted unit suffix) and constrain body prose measure to `45–75ch`.

---

### Phase B — Depth & Atmosphere (Passes 4–6)
*Exact light/dark recipes, scrim math, and GPU budgets: [references/02-depth-atmosphere.md](references/02-depth-atmosphere.md).*

#### Pass 4: Full-Bleed Hero & Edge-to-Edge Composition
- Extend focal visual subjects (maps, travel views, product photography, media covers) **edge-to-edge** behind floating navigation and status bars instead of boxing them inside bordered cards.
- Apply multi-stop smooth gradient scrims (`--ambient-scrim-top`, `--ambient-scrim-bottom`) so overlaid chrome remains legible without harsh horizontal cut lines.
- **PWA & Mobile edge-to-edge:** Configure `viewport-fit=cover`, a hero-harmonized `<meta name="theme-color">`, dynamic viewport units (`dvh`/`svh` instead of bare `100vh`), and native edge-to-edge flags (`extendBodyBehindAppBar`, translucent `StatusBar`).
- **Utility / SaaS adaptation:** When photography or maps do not serve the task (forms, CRUD tables, fintech ops), use a full-bleed **tonal architectural header band** to anchor the layout—never force decorative stock imagery.

#### Pass 5: Layered Glass & Elevation
- Float navigation buttons, status pills, and bottom/detail sheets above the hero or canvas using Light/Dark calibrated translucent surfaces (`--glass-bg`, `--glass-bg-elevated`).
- Standard optical stack: `backdrop-filter: blur(16px) saturate(140%)`, crisp `1px` specular border (`--glass-border` / `--glass-specular`), and diffused color-tinted shadow (`--glass-shadow`).
- **Strict guardrails:**
  - **Contrast:** All text over glass or imagery must meet WCAG AA (`>= 4.5:1` body/caption, `>= 3:1` display/large text).
  - **No glass-on-glass:** Never nest translucent glass inside translucent glass, and avoid frosted surfaces behind dense forms or long reading prose.
  - **Fallbacks & GPU budget:** Always include `@media (prefers-reduced-transparency: reduce)` and `@supports not (backdrop-filter: blur(1px))` opaque fallbacks; cap live blur layers at **2–3 concurrent regions** on mobile (use elevated translucent fills on low-end Android).

#### Pass 6: Ambient Light, Tactile Volume & Atmospheric Depth
- Replace flat solid canvases with subtle, palette-derived radial or directional light washes at **`6%–15%` opacity** (`--ambient-primary`, `--ambient-secondary`).
- **Tactile volume (Solid Drawing):** Give primary interactive controls and elevated surfaces subtle physical volume rather than flat dead fills—combine a top-edge specular highlight (`inset 0 1px 0`), a gentle vertical tonal gradient (`3%–6%` lighter top to darker bottom), and a soft color-tinted shadow.
- Tint shadows with the surface/ambient hue instead of muddy opaque black (`rgba(0, 0, 0, 0.5+)`). Keep lighting quiet and atmospheric.

---

## Hard Non-Negotiables & Forbidden Clichés

Never ship these regressions (full remediation playbook & 100-point rubric in
[references/04-anti-patterns-and-audit.md](references/04-anti-patterns-and-audit.md)):

- **No "AI Slop" Styling:** No purple/violet neon-on-dark clichés, rainbow gradient-clipped headlines, glowing colored outlines, grid/particle mesh wallpapers, pulsing headline "biscuit pills", or icon-stuffed bento boxes.
- **No Structural or Cognitive Clutter:** No 3+ nested bordered cards, no 5+ arbitrary font sizes on one screen, no off-grid spacing drift (`10px`, `13px`, `15px`, `18px`), no pinched nested radii, no `10+` flat exposed menu/filter options, no unchunked form/metric walls (Miller), no mystery-meat icon-only actions or recall traps (Recognition), and no un-isolated identical comparison cards.
- **No Unreadable or Laggy Glass:** No glass-on-glass stacking, no low-contrast text over imagery, no missing `prefers-reduced-transparency` fallback, and no live blur inside fast-scrolling list cells.
- **No Ergonomic, Feedback, Aesthetic-Masking, or Mobile Traps:** Never use aesthetic polish to mask broken flows or low contrast (Aesthetic-Usability guardrail), no clipped notches/home indicators, no `< 44px` tap targets or tiny corner-marooned primary CTAs, no bare `100vh` layouts, no mid-typing validation punishment (Postel), no missing `idle/press/pending/success/error/empty` feedback loop states or `2s+` dead spinners (`< 400ms`), and no flat lifeless primary controls or unstyled completion states.

---

## Step 3: Automated Verification

After applying the 6 passes, run the zero-dependency auditor against your modified UI files or directory:

```bash
python3 scripts/audit_ui_tokens.py <target_path> --platform auto --format markdown
```

- **Platforms:** `--platform auto|web|pwa|flutter|rn` (recursively scans `.css`, `.scss`, `.html`, `.tsx`, `.jsx`, `.vue`, `.svelte`, `.dart`, `.ts`, `.js`).
- **Strict / Machine Modes:** Pass `--strict` to exit non-zero on warnings as well as errors, or `--format json` for structured output.
- **Intentional Exceptions:** Exclude demo/baseline lines with inline `/* polish-ignore */` / `// polish-ignore`, or wrap multi-line blocks with `/* polish-ignore-start */ ... /* polish-ignore-end */` (also supported with `//` or `<!-- ... -->` comments).
- **Quality Gate:** Target **>= 85/100** with **0 errors**. Re-run after fixing flagged lines until clean.

### Reporting Changes to the User

Keep the closing summary concise and traceable:
1. **Primary Anchor & Archetype:** State the focal metric/CTA chosen and whether Hero or Tonal Header was applied.
2. **6-Pass Delta:** One concise bullet per pass noting concrete structural and visual improvements.
3. **Audit Score:** Report the before/after `audit_ui_tokens.py` score (e.g., `62/100 -> 96/100`, 0 errors) and any explicitly justified warnings.

---

## Final Verification Checklist

Confirm every item before completing the task:

- [ ] **Hierarchy, Cognitive & Gestalt UX (Pass 1):** 3-second squint isolates one focal anchor; 60–30–10 discipline holds; menus/filters & chunks cap at `3–5` (Hick/Miller); Gestalt Proximity/Similarity/Common Region replace nested boxes; Recognition (labeled icons, active filters), Serial Position (first/last nav anchors), Goal-Gradient, Jakob/Tesler/Occam, Von Restorff isolation, and `< 400ms` Doherty + Peak-End states hold.
- [ ] **8pt Grid, Fitts, Forgiving Forms & Loops (Pass 2):** Spacing uses `8px` multiples (`4px` micro only), nested radii satisfy `R_outer = R_inner + padding`, safe areas and `>= 44px`/`48dp` targets sit in thumb/pointer reach, Postel's Law input forgiveness holds, and all 6 feedback loop states (`idle/press/pending/success/error/empty`) are covered without Aesthetic-Usability masking.
- [ ] **4-Level Type Scale (Pass 3):** At most 4 distinct font sizes appear on screen; numeric data uses `tabular-nums`.
- [ ] **Edge-to-Edge Composition (Pass 4):** Hero or tonal architectural header spans cleanly edge-to-edge with smooth scrims and `viewport-fit=cover` / `dvh` where applicable.
- [ ] **Safe Glass, Ambient Depth & Tactile Volume (Passes 5–6):** Calibrated Light/Dark translucent layers have crisp `1px` borders, `>= 4.5:1` / `>= 3:1` WCAG AA contrast, reduced-transparency fallbacks, `<= 3` mobile blur regions, quiet `6%–15%` ambient light, and subtle physical volume (`inset 0 1px 0` + `3%–6%` vertical gradient + tinted shadow) on primary controls.
- [ ] **Automated Audit:** `scripts/audit_ui_tokens.py` reports **0 errors** and **>= 85/100** (pair with `ui-motion-craft` if the task adds interactive animations or micro-interactions).
