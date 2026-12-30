# Anti-Patterns, AI Slop Catalogue & 100-Point Audit Rubric

Use this reference to eliminate decorative clichés, prevent cross-platform/PWA regressions, score any interface objectively out of **100 points**, and execute a disciplined pre-ship remediation pass. Pair with [01-structure-foundation.md](./01-structure-foundation.md), [02-depth-atmosphere.md](./02-depth-atmosphere.md), [03-platform-adapters.md](./03-platform-adapters.md), [05-ux-laws-playbook.md](./05-ux-laws-playbook.md), and the automated checker [scripts/audit_ui_tokens.py](../scripts/audit_ui_tokens.py).

> **Ecosystem Alignment:** This catalogue extends and harmonizes with the ecosystem's **Forbidden Cliché Design Tropes** (No Dashboard Overuse, No Purple on Dark, No Colored Border Accents, No Huge Untracked Typefaces, No Textureless Surfaces, No Icon-Stuffed Bento Boxes, No Headline Biscuit Pills, No Gradient Keywords, No Grid Backgrounds, and No Over-Nested Cards), adding root-cause analysis, mobile/PWA failure modes, and exact 6-Pass fixes.

---

## 1. Forbidden Clichés & "AI Slop" Catalogue

Unless the user explicitly requests one of these patterns for a brand-specific reason, treat every entry below as a defect to fix immediately.

### 1.1 Generic "Make It Modern" Superficial Shadow & Gradient Dumps
- **Pass Violated:** Passes 1–3 (Hierarchy, Grid, Type) skipped in favor of premature decoration.
- **Symptom:** A flat, cluttered layout gets thick drop shadows, pastel/neon card gradients, and rounded borders pasted on top—yet every label, metric, and button still has identical weight and messy spacing.
- **Why It Fails:** Surface decoration amplifies visual noise when information hierarchy and spatial rhythm are broken. Users still fail the 3-second squint test.
- **Exact Fix:** Strip decorative gradients and heavy shadows first. Execute **Pass 1** (promote one primary focal value), **Pass 2** (snap all gaps/padding to 8pt multiples), and **Pass 3** (collapse text to 4 roles) before touching glass or ambient lighting.

### 1.2 Purple/Violet Neon-on-Dark Cliché & Rainbow Gradient Headline Text
- **Pass Violated:** Pass 1 (Color Budget) & Pass 6 (Ambient Light).
- **Symptom:** Default dark slate (`#09090b`) drenched in glowing purple/magenta accents (`#7c3aed`, `#a855f7`), glowing colored card outlines, cyber grid-line/particle-mesh backgrounds, and `background-clip: text` multi-stop gradient keywords inside headlines.
- **Why It Fails:** Instantly signals generic template output, degrades headline legibility (gradient stops dip below WCAG contrast), and creates distracting chromatic vibration around body content.
- **Exact Fix:** Derive a restrained domain palette (neutral 60% canvas, 30% elevated surface, 10% single purposeful accent). Render headlines in solid high-contrast `--text-primary`. Replace neon glows and grid meshes with a quiet `6%–15%` palette-derived ambient wash (`--ambient-primary`).

### 1.3 Card-Inside-Card-Inside-Card Nesting ("Russian Doll UI")
- **Pass Violated:** Pass 1 (Borderless Grouping) & Pass 2 (Spatial Grid).
- **Symptom:** Three or more nested bordered rounded boxes (page container → section card → group card → metric card → bordered pill), often compounded by horizontal divider lines between every row.
- **Why It Fails:** Each extra border consumes horizontal width (crippling mobile viewports), breaks eye flow, and steals visual weight from the actual data.
- **Exact Fix:** Flatten nesting to **at most 2 surface levels** (canvas → elevated sheet/card). Use spatial grouping (`--space-6: 24px` between groups vs `--space-2: 8px` within a group) and subtle tonal shifts (`--surface-elevated` tint) instead of inner borders.

### 1.4 Font-Size Sprawl & Untracked Display Type
- **Pass Violated:** Pass 3 (Constrained 4-Level Type Scale).
- **Symptom:** 5 to 12 distinct font sizes on a single screen (`10px, 11px, 13px, 14px, 15px, 17px, 20px, 24px, 32px, 44px`); large `40px+` headings left at default `0` letter-spacing and loose `1.5` line-height; live counters/tables jittering horizontally because numerals are proportional.
- **Why It Fails:** Micro-differences (`13px` vs `14px` vs `15px`) destroy clear typographic hierarchy while making the UI feel subtly off-balance. Loose display tracking makes hero numbers look disconnected.
- **Exact Fix:** Collapse every screen to **at most 4 font sizes**: `--text-display` (`36–48px`, tracking `-0.025em`, line-height `1.08`), `--text-heading` (`18–22px`, line-height `1.25`), `--text-body` (`14–16px`, line-height `1.5`), and `--text-caption` (`11–12px`, line-height `1.3`). Apply `tabular-nums` (`FontFeature.tabularFigures()`, `fontVariant: ['tabular-nums']`) to all numeric values.

### 1.5 Off-Grid Spacing Chaos
- **Pass Violated:** Pass 2 (8-Point Spatial Grid).
- **Symptom:** Arbitrary padding, margins, and gaps like `10px`, `13px`, `15px`, `18px`, `22px`, `26px`, `30px` (or Tailwind `p-[11px]`, `p-3` 12px mixed haphazardly with `p-5` 20px) across sibling cards and rows.
- **Why It Fails:** Adjacent cards fail to align vertically or horizontally, breaking visual rhythm and making responsive layouts look hand-nudged rather than systematic.
- **Exact Fix:** Snap all spacing to `--space-2` (`8px`), `--space-4` (`16px`), `--space-6` (`24px`), `--space-8` (`32px`), `--space-12` (`48px`), and `--space-16` (`64px`). Restrict `--space-1` (`4px`) strictly to micro-gaps (icon-to-label gap, pill vertical padding).

### 1.6 Mismatched Nested Corner Radii ("Visual Pinching")
- **Pass Violated:** Pass 2 (Concentric Geometry).
- **Symptom:** Applying the same `border-radius: 16px` (or `24px`) to both an outer card and its nested button/image/sub-tile, creating uneven wedge-shaped gaps at the corners.
- **Why It Fails:** Equal outer and inner radii are not optically parallel; the eye immediately reads the corner spacing as pinched or misaligned.
- **Exact Fix:** Enforce concentric radius math: **`R_outer = R_inner + padding`** (e.g., outer `--radius-xl: 32px` with `--space-4: 16px` padding → inner `--radius-md: 16px`; outer `--radius-lg: 24px` with `16px` padding → inner `--radius-sm: 8px`).

### 1.7 Glass-on-Glass Stacking & Unreadable Low-Contrast Frosted Text
- **Pass Violated:** Pass 5 (Layered Glass & Contrast Guardrails).
- **Symptom:** Placing a translucent blurred pill or modal on top of another blurred glass sheet, putting light gray text over `rgba(255, 255, 255, 0.25)` glass on top of bright imagery, or omitting `@supports` and `prefers-reduced-transparency` fallbacks.
- **Why It Fails:** Stacking blur filters muddies depth cues, fails WCAG AA contrast (`< 4.5:1`), doubles GPU overdraw, and becomes illegible for users with reduced-transparency accessibility needs.
- **Exact Fix:** Allow only **one** live glass layer above a visual canvas (use opaque/tonal surfaces inside sheets). Calibrate fill opacity (`~0.72` light / `~0.62` dark), pair with `blur(16px) saturate(140%)`, insert a multi-stop scrim behind text over photography, verify WCAG AA (`>= 4.5:1` body, `>= 3:1` large), and ship a solid `@media (prefers-reduced-transparency: reduce)` fallback.

### 1.8 Forced Stock Photo Hero & Unrequested Dashboard Overuse on Utility Screens
- **Pass Violated:** Pass 4 (Full-Bleed Composition) & Function-Driven Design.
- **Symptom:** Stuffing a random decorative landscape photo above an invoice CRUD table, settings page, or checkout form—or turning a simple focused workflow into a 6-widget KPI dashboard nobody asked for.
- **Why It Fails:** Pushes primary controls below the fold, inflates LCP load times, and adds visual clutter that slows task completion.
- **Exact Fix:** Match Pass 4 to screen intent: use a full-bleed photographic/map/media hero only when a visual subject anchors the task. On data-dense, SaaS, admin, or form screens, apply a **full-bleed tonal architectural header band** (`6%–10%` palette wash fading cleanly into `--surface-canvas`) to establish top anchoring without decorative bloat.

### 1.9 Muddy Neutral Gray / Heavy Pure-Black Drop Shadows
- **Pass Violated:** Pass 6 (Atmospheric Depth).
- **Symptom:** Using `box-shadow: 0 10px 25px rgba(0, 0, 0, 0.45)` or `#000` shadows on tinted light cards or dark navy/charcoal canvases.
- **Why It Fails:** Real ambient light absorbs surface hue; pure black alpha shadows make light cards look grimy and disappear or create muddy halos on dark themes.
- **Exact Fix:** Use low-opacity, wide-diffusion **color-tinted shadows** derived from the canvas/horizon hue (e.g., `rgba(27, 54, 93, 0.10)` on cool light surfaces; `rgba(2, 6, 23, 0.35)` on dark slate) paired with a crisp `inset 0 1px 0 var(--glass-specular)` top-edge light catch.

### 1.10 Headline "Biscuit Pills" with Pulsing Dots & Icon-Stuffed Bento Boxes
- **Pass Violated:** Pass 1 (Visual Hierarchy).
- **Symptom:** A floating rounded pill badge with a pulsing green/purple status dot (`● Introducing AI 2.0`) perched above every hero `<h1>`, paired with a 3×3 bento grid where every small cell carries an unrelated icon inside a tinted square box.
- **Why It Fails:** Competes directly with the primary Display focal point, wastes vertical viewport budget, and creates repetitive visual clutter that signals boilerplate generation.
- **Exact Fix:** Start directly with the primary value/headline or a quiet uppercase `--text-caption` eyebrow label without borders or animations. Reserve status dots strictly for live operational telemetry (e.g., `On time`, `Connected`) and include icons only when they accelerate recognition.

### 1.11 Mobile & PWA Craft Regressions (Four-Point Trap)

| Regression | Symptom | Why It Fails | Exact Fix |
| :--- | :--- | :--- | :--- |
| **Clipped Notch / Home Indicator** | Top header collides with Dynamic Island/status bar; bottom CTA sits behind the iOS home bar | Unusable buttons and broken native feel in standalone PWA & mobile apps | Add `viewport-fit=cover` + `env(safe-area-inset-top/bottom/left/right)` (Web/PWA), `SafeArea` (Flutter), or `useSafeAreaInsets()` (RN) |
| **Sub-44px Tap Targets** | `24px–32px` icon buttons, tight close icons, or cramped pills | High mistap rate on touchscreens; fails Apple HIG (44pt) & Material (48dp) | Enforce `min-inline-size: 44px; min-block-size: 44px` (`48dp` Android/Flutter) or expand hit box via padding / `hitSlop` |
| **`100vh` Mobile Address-Bar Jump** | Hero or sticky footer clips below the fold or jumps as iOS Safari / Android Chrome collapses the URL bar | Bottom primary CTA becomes unreachable until user scrolls | Replace `100vh` with `100svh` (stable hero) or `100dvh` (dynamic full-screen shell) |
| **Live Blur Scroll Jank** | 6–12+ scrolling list cards each running `backdrop-filter: blur(16px)` / `BackdropFilter` / `BlurView` | Mobile GPU compositing drops below 30fps and spikes battery heat | Cap simultaneous live blur regions to **2–3 static surfaces** (header pill, floating bottom sheet, dock); use solid/tonal surfaces for repeating list cards |

### 1.12 Choice Overload & Un-Isolated Comparison Grids (Hick's Law & Von Restorff Failures)
- **Pass Violated:** Pass 1 (Visual Hierarchy & Cognitive UX).
- **Symptom:** Dumping 10–12 flat links, filter chips, or action buttons across a single top bar or action sheet; or styling 3–4 pricing tiers / plan cards with identical borders, elevation, and button emphasis.
- **Why It Fails:** Decision latency increases logarithmically with exposed choices (Hick's Law), while visually identical siblings remove the focal anchor users need to decide confidently (Von Restorff Effect).
- **Exact Fix:** Limit top-level menus, filter bars, and action sheets to **`3–5` primary options** paired with **Progressive Disclosure** (`"More ▾"` / `⋯` overflow). In comparison layouts, isolate **exactly one** recommended option using an `--accent-primary` border, subtle elevation lift, and a quiet `--text-caption` badge.

### 1.13 Distant Primary CTAs, 2s+ Dead Spinners & Flat Endings (Fitts, Doherty & Peak-End Failures)
- **Pass Violated:** Pass 1 (Cognitive Feedback) & Pass 2 (Spatial Ergonomics).
- **Symptom:** Shrinking the primary mobile CTA into a distant top corner far from the thumb zone; blocking the screen behind a 2+ second dead spinner after a click; ending a key workflow with dry, unstyled `"Done."` text.
- **Why It Fails:** Small, far targets increase travel time and mistaps (Fitts's Law); missing visual feedback past `400ms` breaks interactive flow (Doherty Threshold); neglected completion states undermine trust in the whole journey (Peak-End Rule).
- **Exact Fix:** Place generously sized (`>= 48px` height) primary CTAs inside the lower-third mobile thumb zone (or near desktop pointer focus) with `>= 44×44px`/`48×48dp` hit areas. Return optimistic updates or layout-matched skeletons in **`< 400ms`**, design intentional Peak-End confirmation states (`--status-positive` icon + concise summary + calm next step), and pair with **`ui-motion-craft`** for interactive press/transition choreography.

### 1.14 Flat, Lifeless Primary Controls & Glossy Over-Gradients (Missing Tactile Volume)
- **Pass Violated:** Pass 6 (Ambient Light & Tactile Surface Craft).
- **Symptom:** Primary CTA buttons rendered as completely flat solid rectangles with no edge catch-light or grounding shadow—or overcorrected with dated `> 15%` shiny bevel gradients and glowing outer halos.
- **Why It Fails:** Dead flat fills lack physical affordance over layered surfaces; heavy glossy gradients look amateur and undermine WCAG text contrast across gradient stops.
- **Exact Fix:** Give primary controls and elevated surfaces restrained **Tactile Volume**: a crisp `inset 0 1px 0` top-edge specular highlight, a gentle `3%–6%` vertical tonal gradient (lighter top to darker bottom), and a soft color-tinted shadow.

### 1.15 Mystery-Meat Icons & Recall Traps (Recognition Rather Than Recall + Law of Similarity)
- **Pass Violated:** Pass 1 (Recognition Rather Than Recall & Gestalt Similarity).
- **Symptom:** Toolbars or bottom navs packed with unlabelled abstract icons; active search filters or prior choices hidden inside collapsed menus; or clickable pills styled identically to static telemetry badges.
- **Why It Fails:** Forcing users to guess icon meanings or memorize filter state spikes cognitive load (violating **Recognition Rather Than Recall**), while inconsistent visual cues break **Law of Similarity** affordances.
- **Exact Fix:** Pair ambiguous icons with concise `--text-caption` labels, keep active filters/breadcrumbs visibly pinned, and distinguish interactive controls from static status pills consistently across every surface.

### 1.16 Unchunked Wall of Inputs & Unforgiving Validation (Miller, Tesler & Postel Failures)
- **Pass Violated:** Pass 1 (Miller's Law, Tesler's Law, Occam's Razor) & Pass 2 (Postel's Law).
- **Symptom:** Long 12–20 field forms dumped in one unbroken vertical column, raw technical settings exposed instead of smart defaults, inputs rejecting valid spaces/hyphens/prefixes, or red error text flashing mid-typing.
- **Why It Fails:** Unchunked walls exceed working memory (**Miller's Law**), raw settings offload engineering complexity onto users (**Tesler's Law** & **Occam's Razor**), and rigid validation punishes natural human input (**Postel's Law**).
- **Exact Fix:** Chunk forms and metrics into **`3–5` Common Regions** (`--space-6` separation), strip redundant toggles, absorb formatting/defaults in code, accept flexible input formats cleanly, and validate on blur/submit with clear recovery hints.

### 1.17 Broken Nav Conventions & Buried Key Actions (Jakob's Law + Serial Position + Goal-Gradient)
- **Pass Violated:** Pass 1 (Jakob's Law, Serial Position Effect & Goal-Gradient Effect).
- **Symptom:** Moving Back/Search/Profile away from expected platform locations, burying key destinations in the middle of a 5-tab bar, or hiding step counts in multi-stage checkout/onboarding flows.
- **Why It Fails:** Violating familiar cross-app patterns breaks user transfer (**Jakob's Law**); middle sequence slots suffer lowest recall (**Serial Position Effect**); unmeasured multi-step flows raise abandonment (**Goal-Gradient Effect**).
- **Exact Fix:** Honor platform navigation conventions, anchor primary entry and completion/account destinations **first and last** in bars/lists, and show clear stepped/seeded progress indicators on multi-step workflows.

### 1.18 Cosmetic-Only Polish Masking Broken States (Aesthetic-Usability Guardrail + Closed Feedback Loops)
- **Pass Violated:** Passes 1–6 Integration (Aesthetic-Usability Effect & Closed Feedback Loops).
- **Symptom:** Shipping translucent glass, ambient gradients, and tactile shadows over workflows with silent submissions, unstyled dead-end errors, missing empty states, or low-contrast text.
- **Why It Fails:** The **Aesthetic-Usability Effect** only creates initial goodwill; once users hit broken validation, missing `pending`/`error`/`empty` states, or dead loops, visual polish destroys credibility.
- **Exact Fix:** Never use aesthetic polish to disguise broken UX. Design all 6 **Closed Feedback Loop** states (`idle → active/press → pending → success/undo → error + recovery → empty state`) before adding depth effects, and pair state transitions with `ui-motion-craft`.

---

## 2. 100-Point UI/UX Polish Scoring Rubric

Score every reviewed screen or component against these **8 weighted dimensions (100 points total)**.

### Grade Thresholds
- **90–100 (Flagship Craft):** Ready to ship; crisp hierarchy, disciplined geometry, cohesive atmosphere, and verified cross-platform resilience.
- **85–89 (Pass):** Ship-ready; minor micro-polish optional.
- **70–84 (Needs Polish):** Do not ship yet; remediate flagged structural or depth gaps and re-score.
- **< 70 (Fail):** Re-run Passes 1–3 from scratch before applying surface styling.

### Hard-Fail Blockers (Automatic Fail Regardless of Numeric Score)
A screen **cannot pass** if ANY blocker below is present:
1. **Contrast Failure:** Any primary body text, metric, or interactive label fails WCAG AA (`< 4.5:1` normal text, `< 3:1` large text / UI icons) over glass, scrims, or tactile button gradients.
2. **Type-Scale Breach:** More than **5 distinct font sizes** rendered on a single screen.
3. **Viewport / Safe-Area Clipping:** Content or controls occluded by notch, status bar, or home indicator, or unintended horizontal overflow (`scrollWidth > innerWidth`).
4. **Unusable Touch Geometry:** Primary mobile controls with interactive hit area `< 40px` or colliding tap zones.
5. **Glass Stacking / GPU Overload:** Glass-on-glass nesting OR `> 4` live `backdrop-filter`/`BackdropFilter`/`BlurView` elements scrolling together on mobile.
6. **Unrequested AI Slop:** Purple-on-dark neon glow, pulsing headline biscuit pill, rainbow gradient headline text, or 3+ nested card borders.

### Detailed 100-Point Breakdown

| Category | Weight | Full-Credit Criteria (Target) | Common Deductions |
| :--- | :---: | :--- | :--- |
| **1. Visual Hierarchy & Cognitive UX (Pass 1)** | **15** | Single dominant focal value/CTA wins 3-second squint test; clear 3-tier attention; 60–30–10 color budget; Gestalt Proximity/Similarity/Common Region (`<= 2` surface levels); Hick's `3–5` options + Miller `3–5` chunks; Recognition (labeled icons, active filters), Jakob conventions, Serial Position (first/last anchors), Goal-Gradient progress, Occam/Tesler simplicity; Von Restorff single isolated choice; `< 400ms` Doherty feedback & crafted Peak-End state | `-5` competing accents, un-isolated comparison cards, or cosmetic polish masking broken UX (Aesthetic-Usability violation); `-4` over-nested borders (3+), unchunked walls, `10+` flat choices, or mystery-meat icon-only bars; `-3` broken nav conventions, 2s+ dead spinner, or missing loop/end states |
| **2. 8-Point Spatial Grid & Ergonomics (Pass 2)** | **15** | All padding, margins, and gaps snap to `8px` multiples (`4px` micro only); aligned sibling edges; concentric radii (`R_outer = R_inner + padding`); Fitts's Law ergonomic proximity (generous primary CTAs in mobile thumb zone or near pointer focus); Postel's Law forgiving inputs & full 6-state Closed Feedback Loops | `-5` repeated off-grid px (`10, 13, 15, 18px`); `-4` mismatched nested corner radii or unforgiving mid-typing validation; `-3` cramped group spacing (`< 16px`), tiny corner-marooned primary CTA, or missing error/empty recovery states |
| **3. 4-Level Type Scale (Pass 3)** | **15** | `<= 4` distinct font sizes (`Display`, `Heading`, `Body`, `Caption`); tight Display tracking (`-0.025em`) & line-height (`1.08`); `tabular-nums` on all metrics; clear value-vs-unit styling | `-6` 5th font size (Hard-Fail if > 5); `-4` untracked/loose Display type; `-3` missing `tabular-nums` on numbers/timers; `-2` line measure > 75ch on prose |
| **4. Full-Bleed / Tonal Header (Pass 4)** | **10** | Visual hero extends edge-to-edge behind status/nav bar with smooth multi-stop scrims — OR utility/data screen uses a restrained tonal header band | `-4` hero trapped inside bordered box; `-3` harsh scrim cutoff line; `-3` forced stock photo on CRUD/utility screen |
| **5. Layered Glass & Elevation (Pass 5)** | **10** | Calibrated Light/Dark translucency (`~0.72`/`~0.62`), `blur(16px) saturate(140%)`, crisp `1px` specular border, zero glass-on-glass, `<= 2–3` mobile blur layers | `-4` missing specular border or uncalibrated opacity; `-3` `> 3` live blur layers; `-3` no `@supports` / Android fallback |
| **6. Ambient Light & Tactile Volume (Pass 6)** | **10** | Palette-derived `6%–15%` radial/directional wash; subtle `inset 0 1px 0` top specular edge; restrained tactile volume (`3%–6%` vertical tonal gradient + specular top edge + soft tinted shadow) on primary controls/elevated surfaces; diffused color-tinted shadows | `-4` flat textureless solid canvas or lifeless flat primary controls; `-3` muddy `#000`/opaque gray drop shadow; `-3` harsh neon glow, loud glossy `> 15%` button gradient, or competing gradients |
| **7. Accessibility & Contrast** | **15** | WCAG AA `>= 4.5:1` body & `>= 3:1` large in Light & Dark modes; `prefers-reduced-transparency` + `prefers-reduced-motion` fallbacks; visible `:focus-visible` rings; Dynamic Type / 200% zoom intact | `-5` missing reduced-transparency or reduced-motion fallback; `-5` missing focus indicators; `-5` broken layout at 200% zoom (contrast failure is a Hard-Fail) |
| **8. Cross-Platform & PWA Readiness** | **10** | `viewport-fit=cover` + `theme-color` + safe-area insets; `dvh`/`svh` (no bare `100vh`); `>= 44×44px` (`48dp`) tap targets; smooth scroll & `< 400ms` offline/skeleton polish | `-3` bare `100vh`; `-3` missing `viewport-fit=cover` or `theme-color` on PWA; `-2` `overscroll` seam; `-2` sub-44px secondary icon targets |
| **TOTAL** | **100** | **Pass threshold: `>= 85` with `0` Hard-Fail blockers** | |

---

## 3. Pre-Ship Diagnostic & Remediation Playbook

Follow this exact sequence when auditing an existing screenshot, PR diff, or component file. **Always repair structure (Passes 1–3) before tuning glass or lighting (Passes 4–6).** If the screen also ships interactive animations, springs, or micro-interactions, follow up with the companion skill **`ui-motion-craft`** and its `scripts/audit_motion.py` checker.

### Step 1: Run Automated Token & Guardrail Audit (Code Targets)

Execute the bundled zero-dependency auditor first to surface objective violations with exact `file:line` pointers:

```bash
python3 scripts/audit_ui_tokens.py <path-or-file> --platform auto --format markdown
```

For CI gates or final sign-off, run in strict mode:

```bash
python3 scripts/audit_ui_tokens.py <path-or-file> --platform auto --strict
```

### Step 2: Visual Squint & Inventory Audit (Screenshots & Live Builds)

Inspect the rendered screen (at `375×812` mobile and `1440×900` desktop) and record six concrete facts before editing:
1. **Primary Focal Anchor, Conventions & Choice Load:** Squint for 3 seconds—what single metric, status, or CTA wins? Check Jakob conventions, Serial Position (first/last anchors), `3–5` primary options (+ overflow) and `3–5` Miller chunks, labeled Recognition cues, and Von Restorff single-choice isolation.
2. **Font-Size Census:** Count every unique computed `font-size`. Target `<= 4`.
3. **Surface Depth Count:** Count nested bordered containers from page canvas to leaf element. Target `<= 2` (Gestalt Common Region + Similarity).
4. **Live Blur Inventory:** Count simultaneous `backdrop-filter` / `BackdropFilter` / `BlurView` layers visible in one viewport. Target `<= 2–3` on mobile, zero nested glass.
5. **Ergonomics, Forms & Edge Safe Areas:** Confirm primary CTAs sit generously sized in the mobile thumb zone (or near desktop pointer focus), forms follow Postel's Law, and top status bar, bottom home-indicator bar, and horizontal scroll edges (`scrollWidth === innerWidth`) are clean.
6. **Feedback & Completion Craft:** Verify actions return `< 400ms` optimistic/skeleton feedback, all 6 loop states (`idle/press/pending/success/error/empty`) exist, and peak/completion states feel intentionally crafted without Aesthetic-Usability masking.

### Step 3: Remediate in Strict Priority Order

| Priority | Defect Class | Remediation Action |
| :--- | :--- | :--- |
| **P0 — Blockers** | Contrast `< 4.5:1`, notch/home clipping, horizontal overflow, `> 5` font sizes, sub-40px primary tap targets | Fix immediately: add gradient scrim or raise glass opacity; wire safe-area insets; collapse rogue font sizes to the 4 canonical roles; expand touch targets to `>= 44px`/`48dp`. |
| **P1 — Structure (Passes 1–3)** | Competing hierarchy, `10+` flat options, unchunked form/metric walls, mystery-meat icons, broken Jakob/Serial Position nav, un-isolated comparisons, 3+ nested cards, off-grid spacing (`10/13/15/18px`), pinched radii, distant tiny CTAs, missing `tabular-nums` | Strip inner borders and biscuit pills; cap menus/filters to `3–5` + `"More ▾"` and chunk forms into `3–5` Common Regions; label icons & align Similarity affordances; anchor key nav first/last and add stepped Goal-Gradient progress; isolate one recommended option; move primary CTAs to thumb zone/pointer focus; snap spacing to `8/16/24/32/48/64px` (`4px` micro only); apply `R_outer = R_inner + padding`; enable `tabular-nums` and value-vs-unit contrast. |
| **P2 — Depth (Passes 4–6)** | Boxed hero or forced photo on utility view, uncalibrated glass, flat solid background or lifeless flat primary controls, muddy black shadows | Extend visual hero edge-to-edge (or apply tonal header band for CRUD/utility); calibrate `blur(16px) saturate(140%)` + `1px` specular border; apply tactile volume (`inset 0 1px 0` + `3%–6%` vertical gradient + soft tinted shadow) on primary controls; swap muddy gray/black shadows for color-tinted elevation + `6%–15%` ambient wash. |
| **P3 — Resilience & Loops** | Missing `prefers-reduced-transparency` / `prefers-reduced-motion`, bare `100vh`, missing `theme-color`, mid-typing form scolding, missing `error/empty` states, 2s+ dead spinners, unstyled Peak-End states | Add preference media-query fallbacks; replace `100vh` with `100dvh`/`100svh`; sync `<meta name="theme-color">`; adopt Postel's Law format normalization + smart Tesler defaults; return `< 400ms` optimistic/skeleton feedback; close all 6 loop states (`idle/press/pending/success/error/empty`) and craft Peak-End confirmations (pair with `ui-motion-craft` for animated choreography). |

### Step 4: Verify Across States & Re-Score

Before closing the task, confirm every box passes cleanly:

- [ ] **Automated Audit Clean:** `python3 scripts/audit_ui_tokens.py <target> --strict` exits `0` (score `>= 90` on new screens, `>= 85` on refactors).
- [ ] **20 UX Laws & Cognitive Craft:** Menus/filters and chunks cap at `3–5` (Hick/Miller); Gestalt Proximity/Similarity/Common Region replace nested boxes; Recognition (labeled icons, active filters), Jakob conventions, Serial Position (first/last anchors), Goal-Gradient progress, Occam/Tesler simplicity, Postel's Law form forgiveness, `< 400ms` Doherty feedback, full 6-state Feedback Loops, and Peak-End craft hold with zero Aesthetic-Usability masking.
- [ ] **Theme Parity & Tactile Volume:** Both Light and Dark modes maintain WCAG AA contrast (`>= 4.5:1` / `>= 3:1`), calibrated glass/shadow recipes, and restrained `3%–6%` tactile volume on primary controls.
- [ ] **Accessibility States:** Tested with Reduced Transparency ON, Reduced Motion ON, keyboard focus navigation, and enlarged font scaling (200% web / Dynamic Type mobile).
- [ ] **Viewport Matrix:** Verified at narrow mobile (`375×812` with safe-area insets), tablet (`768×1024`), and desktop (`1440×900`) with zero clipping or scroll jank.
- [ ] **Rubric Sign-Off:** Final score `>= 85 / 100` with **zero Hard-Fail blockers**.
