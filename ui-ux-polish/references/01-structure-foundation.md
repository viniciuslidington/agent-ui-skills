# Structure & Foundation Specification (Passes 1–3)

Passes 1–3 establish the structural skeleton of a high-craft interface: **what the user notices first**, **how space organizes meaning**, and **how typography guides scanning**. Complete all three structural passes *before* introducing full-bleed heroes, glassmorphism, or ambient lighting ([`02-depth-atmosphere.md`](./02-depth-atmosphere.md)). For the full 20-law routing matrix and deep cognitive/Gestalt recipes, pair this spec with [`05-ux-laws-playbook.md`](05-ux-laws-playbook.md). Depth effects amplify good structure; applied over cluttered hierarchy or inconsistent spacing, they only magnify noise.

All tokens referenced here map 1:1 to [`../assets/design-tokens.css`](../assets/design-tokens.css) and [`../assets/design-tokens.json`](../assets/design-tokens.json).

---

## Pass 1: Visual Hierarchy — Put the One Thing First

Visual hierarchy is an attention budget. When everything shouts at the same size, weight, and saturation, nothing is readable.

### 1.1 The 3-Second Squint Test

Before and after modifying any screen, perform the **3-Second Squint Test** (squint at the screen, view it at 50% zoom, or apply a mental `4px` blur):

1. **Second 0–1 (Focal Lock):** Can you point immediately to the **one primary value, status, or action** the screen exists to communicate? If two or more blocks compete equally for dominance, Pass 1 has failed.
2. **Second 1–2 (Immediate Context):** Do 2–4 high-value supporting details (e.g., route, timestamp, primary trend, key control) group cleanly beneath or beside the focal anchor without colliding with it?
3. **Second 2–3 (Calm Support):** Do field labels, units, footnotes, and secondary controls recede quietly into the background until the user deliberately seeks them?

### 1.2 Three-Tier Attention Architecture

Assign every visible element on a screen to exactly one attention tier before styling it:

| Attention Tier | Budget per Viewport | Typographic Role | Foreground Token | Placement & Visual Weight | Examples |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Tier 1 — Primary Focal Anchor** | **1** (never > 1) | `--text-display` | `--text-primary` | Upper-center or leading focal slot; maximum scale + weight (`600`–`700`) | Live flight countdown (`2h 14m`), account balance (`$1,240.00`), primary hero headline, decisive order status |
| **Tier 2 — Secondary Immediate Context** | **2–4** compact groups | `--text-heading` / `--text-body` | `--text-primary` or `--text-secondary` | Direct proximity to Tier 1 (`--space-2` to `--space-4`); medium/semibold clarity | Origin → destination (`SFO → NRT`), primary CTA button, key summary row, active alert banner |
| **Tier 3 — Tertiary Metadata & Overflow** | Quiet support only | `--text-caption` / `--text-body` | `--text-muted` | Lower hierarchy, demoted contrast (still WCAG AA `>= 4.5:1`), or progressively disclosed | Field labels (`GATE`, `UPDATED`), units, timestamps, helper copy, edit/export/delete actions |

### 1.3 The 60–30–10 Color & Contrast Discipline

Constrain chromatic energy so color communicates meaning rather than decoration:

- **60% Atmospheric Canvas & Whitespace:** `--surface-canvas` (and hero imagery/tonal wash in Pass 4). Provides breathing room so content floats effortlessly.
- **30% Structural Surfaces & Neutral Ink:** `--surface-elevated`, translucent glass surfaces, and neutral typography (`--text-primary`, `--text-secondary`, `--text-muted`).
- **10% Intentional Signal:** `--accent-primary` for the single primary CTA or active navigation indicator, plus `--status-positive`, `--status-warning`, and `--status-critical` strictly for truthful semantic states.
- **WCAG 1.4.1 Guardrail (Never Color Alone):** Always pair status color with a crisp label, icon, or shape (e.g., emerald dot + `"On Time"`, never a bare colored dot).

#### Calibrated Semantic Surface, Ink & Signal Tokens

Every foreground color below is calibrated to exceed WCAG AA (`>= 4.5:1`) against both `--surface-canvas` and `--surface-elevated` in Light and Dark themes:

| Token | Light Mode Value | Light Contrast on Canvas | Dark Mode Value | Dark Contrast on Canvas | Intended Role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `--surface-canvas` | `#f4f7fb` | — | `#0b101b` | — | Base page/screen background |
| `--surface-elevated` | `#ffffff` | — | `#141b29` | — | Elevated opaque card, sheet, or reduced-transparency surface |
| `--text-primary` | `#0f172a` | `16.6:1` | `#f1f5f9` | `17.4:1` | Display anchors, headings, primary values |
| `--text-secondary` | `#475569` | `7.1:1` | `#b6c2d4` | `10.6:1` | Supporting copy, subtitles, glass captions |
| `--text-muted` | `#59677b` | `5.4:1` | `#8b9bb4` | `6.7:1` | Field labels, units, timestamps, helper text |
| `--accent-primary` | `#0b63ce` | `5.3:1` | `#4da3ff` | `7.2:1` | Primary CTA, active tab, key interactive focus |
| `--status-positive` | `#0d7a4e` | `5.0:1` | `#34d399` | `9.9:1` | Confirmed, on-time, positive delta |
| `--status-warning` | `#9a5806` | `5.2:1` | `#fbbf24` | `11.4:1` | Delay, pending verification, threshold alert |
| `--status-critical` | `#c42836` | `5.3:1` | `#f87171` | `6.9:1` | Error, cancelled, destructive confirmation |

### 1.4 Von Restorff Effect (Isolation Effect) — Isolate One Recommended Choice

Human visual memory locks onto the single distinct item inside an otherwise uniform set. When pricing tiers, plan selectors, checkout cards, or sibling CTAs share identical borders, elevation, and button styling, every option competes equally and forces cognitive comparison paralysis.

In comparison layouts, apply the **Isolation Effect** within the 60–30–10 accent budget by elevating **exactly one** recommended option with three coordinated cues:

1. **Accent Perimeter:** Apply a crisp `1px`–`2px` `--accent-primary` border (or subtle tinted rim) while sibling cards remain neutral or borderless.
2. **One Elevation Step:** Give the recommended card a quiet lift (`--surface-elevated` + `--glass-shadow`, or subtle tonal emphasis) and the single solid `--accent-primary` CTA—demote sibling buttons to quiet neutral/ghost styles.
3. **Quiet Recommendation Badge:** Place a restrained, non-pulsing `--text-caption` badge (`Recommended` or `Most Popular`) aligned to the card header—never a bouncing or neon pill.

> **Isolation Guardrail:** Highlighting *two or more* sibling cards cancels the Von Restorff Effect and blows the 10% accent budget. If no option is genuinely recommended, keep all cards neutral and differentiate through scannable metadata instead.

```text
UN-ISOLATED (Equal Weight — Paralysis)      VON RESTORFF ISOLATED (1 Clear Anchor)
┌─────────┐ ┌─────────┐ ┌─────────┐         ┌─────────┐ ╔═════════╗ ┌─────────┐
│ Starter │ │   Pro   │ │  Team   │         │ Starter │ ║★ Pro    ║ │  Team   │
│  $12    │ │  $29    │ │  $79    │         │  $12    │ ║  $29    ║ │  $79    │
│ [Start] │ │ [Start] │ │ [Start] │         │ (Start) │ ║ [Start] ║ │ (Start) │
└─────────┘ └─────────┘ └─────────┘         └─────────┘ ╚═════════╝ └─────────┘
```

### 1.5 Borderless Grouping & the Gestalt Triad (Proximity, Similarity, Common Region)

Flat, amateur UIs try to create order by wrapping every metric in its own bordered card and placing `1px` dividers between every row ("card-inside-card-inside-card").

Replace heavy borders using this **Separation Preference Ladder** (always start at Level 1):

1. **Level 1 — Law of Proximity (Default):** Keep tightly related elements `--space-1` (`4px`) to `--space-2` (`8px`) apart, and separate distinct groups by `--space-6` (`24px`) to `--space-8` (`32px`). White space is a zero-noise divider.
2. **Level 2 — Law of Common Region (Tonal Surface Shift):** Enclose each logical group inside a single elevated or glass region (`--surface-elevated` over `--surface-canvas`), never nested bordered boxes. Limit container nesting to **at most 2 levels deep** (canvas -> sheet -> borderless rows/metrics).
3. **Level 3 — Hairline Separator (Last Resort):** Use a low-contrast `1px` hairline (`rgba(15, 23, 42, 0.08)` light / `rgba(255, 255, 255, 0.08)` dark) only inside dense multi-row lists or financial tables where horizontal scan alignment requires a track.
4. **Law of Similarity (Consistent Affordances):** Elements that share a visual style are perceived as sharing behavior. Keep interactive controls (buttons, filter chips, links) visually consistent across the screen, and never style static status badges identically to clickable primary pills.

### 1.6 Hick's Law, Miller's Law & Complexity Discipline (Progressive Disclosure, Occam, Tesler)

**Hick's Law** ($T = b \cdot \log_2(n + 1)$) shows that decision time grows logarithmically as the number of visible options increases, while **Miller's Law** shows working memory holds roughly **`7 ± 2`** chunks (`3–5` chunks for rapid mobile scanning). Dumping 10–15 flat links, KPI tiles, or form fields onto a single screen creates immediate cognitive drag.

Keep every primary decision surface tight, chunked, and progressively disclosed:

- **3–5 Primary Option Cap (Hick's Law):** Limit top-level navigation menus, filter bars, segmented controls, and action sheets to **`3–5` primary options**, paired with a clear progressive overflow trigger (`"More ▾"`, `⋯`, or an expandable filter drawer) for the remaining options.
- **3–5 Chunked Groupings (Miller's Law):** Break dense forms, dashboards, and summaries into **`3–5` scannable chunks** separated by `--space-6` (`24px`)–`--space-8` (`32px`), and format long strings (card numbers, tracking IDs, OTPs) into spaced `3–4` character blocks.
- **CTA Emphasis Discipline:** Allow **1 high-emphasis primary CTA** (`--accent-primary`) per viewport or sheet, and **at most 1 quiet secondary action** beside it (neutral text or ghost surface).
- **Disclose Secondary & Destructive Controls:** Move infrequent, bulk, or destructive controls (Export CSV, Edit Preferences, Share Raw Link, Cancel/Delete) into the overflow menu (`⋯`), expandable disclosure panel, or secondary bottom sheet.
- **Occam's Razor & Tesler's Law:** Strip every decorative widget, duplicate label, or redundant toggle (**Occam's Razor**). Because every workflow has an irreducible core of complexity (**Tesler's Law**), absorb it inside code—via smart defaults, automatic format/timezone detection, and sensible presets—instead of pushing configuration knobs onto users.

### 1.7 Cognitive Feedback Ergonomics: Doherty, Peak-End, Feedback Loops & Aesthetic-Usability

Visual polish collapses if state transitions feel sluggish, errors dead-end, or pretty surfaces disguise broken mechanics:

- **Doherty Threshold (`< 400ms` Perceived Responsiveness):** Users remain in effortless flow when visual state feedback arrives in under **`400ms`**. Never leave the interface frozen on a blank screen or a `2+` second dead spinner. Respond immediately with **optimistic UI updates**, **inline pending states**, or **layout-matched skeleton placeholders** (matching exact `--text-*` line heights and `--radius-*` geometry to avoid CLS).
- **Closed Feedback Loops (6-State Completeness):** Every interactive flow must close the loop cleanly across six explicit states: **`idle → active/press → pending/optimistic → success/undo → error + recovery → empty state`**. Never leave submissions silent or errors without a concrete recovery action.
- **Peak-End Rule (Deliberate Value Moments & Endings):** People judge an entire workflow disproportionately by its **emotional peak** (primary value delivered) and its **ending** (confirmation/completion state). Design completion views, empty states, and key milestone confirmations with deliberate hierarchy—pairing a clear `--status-positive` icon/badge, concise human confirmation, and calm next action—instead of dry, unstyled `"Saved."` or `"Done"` text.
- **Aesthetic-Usability Effect (Trust Guardrail):** Users perceive visually refined interfaces as more usable and forgiving of minor hiccups—which makes polish dangerous when abused. **Never use glass, ambient lighting, or tactile volume to mask broken flows, buried actions, or WCAG contrast failures.**
- **Companion Handoff (`ui-motion-craft`):** `ui-ux-polish` defines the static state hierarchy, skeleton geometry, and visual craft of these moments. Whenever a screen also requires `< 300ms` motion timing budgets, spring physics, rolling counters, or celebratory micro-interaction choreography, pair with the companion skill **`ui-motion-craft`**.

### 1.8 Mental Models, Scanning & Motivation (Jakob, Recognition, Serial Position, Goal-Gradient)

- **Jakob's Law (Respect Domain Conventions):** Users spend most of their time in other apps and bring those expectations with them. Honor standard navigation geometry (back chevron top-left, primary mobile tabs at the bottom, familiar search/filter/profile affordances) unless an alternative proves measurably clearer.
- **Recognition Rather Than Recall:** Never force users to memorize codes, hidden filter states, or cryptic icons. Pair ambiguous toolbar icons with concise `--text-caption` labels, keep active filters/breadcrumbs visibly pinned, and surface recents, presets, or live previews directly in context.
- **Serial Position Effect (First & Last Anchors):** Users locate and remember the **first** and **last** items in a list or navigation bar far better than middle slots. Place the primary home/overview destination **first** and the high-value action, checkout, or profile anchor **last** in tab bars, toolbars, and action menus.
- **Goal-Gradient Effect (Visible Momentum):** Completion motivation rises as users see the finish line approaching. Replace open-ended multi-step flows with clear stepped progress (`Step 2 of 4`), visible milestone checklists, and seeded initial progress (e.g., showing step 1/profile basics already underway) so momentum stays high.

*Deep cross-platform recipes and Before → After patterns for all 20 laws: [`05-ux-laws-playbook.md`](05-ux-laws-playbook.md).*

### 1.9 Concrete Before vs. After Anatomy

```text
BEFORE (Flat, Equal-Weight Clutter)
┌───────────────────────────────────────────────────────────┐
│ [Icon] Flight Tracker   [Share] [Edit] [Alerts] [Refresh] │  <- 4 competing header buttons
│ ┌───────────────────────────────────────────────────────┐ │  <- Box 1
│ │ ┌─────────────────┐ ┌─────────────────┐               │ │  <- Box 2 inside Box 1
│ │ │ Status: On Time │ │ Arrival: 2h 14m │               │ │  <- Same 14px size & weight
│ │ └─────────────────┘ └─────────────────┘               │ │
│ │ ───────────────────────────────────────────────────── │ │  <- Heavy gray divider
│ │ Departure: SFO 09:40   Arrival: NRT 14:25   Gate: G92 │ │  <- Dense unbroken line
│ │ [Track Bag] [View Seat] [Weather] [Download PDF]      │ │  <- 4 equal-colored accent pills
│ └───────────────────────────────────────────────────────┘ │
└───────────────────────────────────────────────────────────┘

AFTER (Pass 1 Hierarchy — 1 Dominant Anchor, Borderless Grouping)
┌───────────────────────────────────────────────────────────┐
│ ←  NH 007                                             ⋯   │  <- Tier 3 nav + disclosed overflow
│                                                           │
│    ON TIME  ·  SFO → NRT                                  │  <- Tier 2 status + route
│    2h 14m                                                 │  <- Tier 1 Display anchor (tabular)
│    Arriving 14:25 JST  ·  Terminal 1                      │  <- Tier 3 muted context
│                                                           │
│    GATE          SEAT          BOARDING                   │  <- Borderless 3-column metric strip
│    G92           14A           08:55                      │     separated by spacing, not boxes
│                                                           │
│    [         Open Boarding Pass         ]                 │  <- Single primary accent CTA
└───────────────────────────────────────────────────────────┘
```

---

## Pass 2: 8-Point Spatial Grid — Give Everything Room to Breathe

Arbitrary pixel values (`10px`, `13px`, `15px`, `18px`, `22px`) create subtle misalignment and visual tension across screens and platforms. Snap every padding, margin, gap, and vertical rhythm value to an **8-point spatial grid** (`8px` base unit, with `4px` strictly reserved for micro-spacing).

### 2.1 Canonical Spacing Scale

| Token | Value (`px`) | Value (`rem`) | Strict Permitted Usage |
| :--- | :--- | :--- | :--- |
| `--space-1` | `4px` | `0.25rem` | **Micro half-step ONLY:** icon-to-label gap, compact status pill vertical padding, inline badge gap, label-to-value tight stack |
| `--space-2` | `8px` | `0.5rem` | Tightly related sibling elements (heading + subtitle, adjacent action buttons, list-item internal gap) |
| `--space-4` | `16px` | `1rem` | Standard card/sheet internal padding, default mobile side margins, form field stack gap, default grid gutter |
| `--space-6` | `24px` | `1.5rem` | Group separation inside a container, tablet/desktop card padding, spacious modal padding |
| `--space-8` | `32px` | `2rem` | Distinct section separation, spacious desktop side margins, header-to-content breathing room |
| `--space-12` | `48px` | `3rem` | Major vertical rhythm between top-level page bands |
| `--space-16` | `64px` | `4rem` | Hero/page-level breathing room, generous desktop top/bottom canvas offset |

#### Non-Negotiable Spatial Rules

- **No Off-Grid Values:** Never introduce `6px`, `10px`, `12px`, `14px`, `18px`, `20px`, `28px`, or `36px` padding/margins. Choose the nearest canonical token (`--space-1` through `--space-16`) so horizontal and vertical baselines snap across sibling components.
- **2× Proximity Ratio:** The gap *between* separate groups must be at least **2×** the gap *within* a group (e.g., `4px` between label and value, `16px`–`24px` between adjacent metric groups, `32px`–`48px` between page sections).
- **Edge Alignment:** Align the leading edges of headers, primary metrics, card content, and list labels on a single vertical rail (`--space-4` mobile / `--space-6`–`--space-8` desktop).

### 2.2 Concentric Corner Radius Math (`R_outer = R_inner + padding`)

When a rounded element sits inside a rounded parent container with identical corner radii (e.g., a `16px` rounded image inside a `16px` rounded card with `16px` padding), the gap narrows diagonally at the corners and creates optical "pinching."

Enforce geometric concentricity:

$$R_{\text{outer}} = R_{\text{inner}} + P_{\text{padding}} \quad \Longleftrightarrow \quad R_{\text{inner}} = \max(0,\; R_{\text{outer}} - P_{\text{padding}})$$

#### Canonical Corner Radii Tokens

| Token | Value | Primary Use |
| :--- | :--- | :--- |
| `--radius-sm` | `8px` | Nested inset tiles, inputs, compact chips, buttons inside `24px` cards (`16px` padding) |
| `--radius-md` | `16px` | Standalone compact cards, inner cards inside `32px` sheets (`16px` padding), popovers |
| `--radius-lg` | `24px` | Standard feature cards, floating panels, primary content containers |
| `--radius-xl` | `32px` | Bottom sheets, full modals, floating dock containers, hero overlays |
| `--radius-pill` | `9999px` | Full capsule pills, segmented controls, circular icon buttons, status badges |

#### Worked Concentric Examples

| Outer Container | Container Padding (`P`) | Exact Math (`R_outer - P`) | Inner Element Token | Optical Result |
| :--- | :--- | :--- | :--- | :--- |
| Standard Card (`--radius-lg: 24px`) | `--space-4` (`16px`) | `24px - 16px = 8px` | `--radius-sm` (`8px`) | Perfectly parallel corner arcs |
| Bottom Sheet / Modal (`--radius-xl: 32px`) | `--space-4` (`16px`) | `32px - 16px = 16px` | `--radius-md` (`16px`) | Clean concentric inner panel |
| Desktop Sheet (`--radius-xl: 32px`) | `--space-6` (`24px`) | `32px - 24px = 8px` | `--radius-sm` (`8px`) | Generous frame, crisp inset controls |
| Compact Card (`--radius-md: 16px`) | `--space-2` (`8px`) | `16px - 8px = 8px` | `--radius-sm` (`8px`) | Balanced compact toolbar or thumbnail |
| Pill Track (`--radius-pill: 9999px`) | `--space-1` (`4px`) | Capsule inside capsule | `--radius-pill` (`9999px`) | Concentric segmented control |

> **Zero/Negative Clamp Rule:** If `R_outer - P <= 4px`, clamp the inner radius to `4px` (micro rounding) or let the inner media bleed edge-to-edge (`0px` inner padding, matching `R_outer` with `overflow: hidden`). Never use negative radii or mismatched outer < inner radii.

### 2.3 Fitts's Law, Touch-Target & Pointer Geometry

**Fitts's Law** ($MT = a + b \cdot \log_2(2D / W)$) states that time to acquire an interactive target increases with travel distance ($D$) and decreases with target size ($W$). Meeting minimum pixel dimensions is only half the rule—primary actions must also sit close to the user's natural thumb or pointer focus.

| Platform / Standard | Minimum Hit Area | Preferred Primary CTA Height | Minimum Inter-Target Spacing |
| :--- | :--- | :--- | :--- |
| **iOS (Apple HIG)** | `44 × 44 pt` | `48–52 pt` | `8 pt` (`--space-2`) |
| **Android (Material 3)** | `48 × 48 dp` | `48–56 dp` | `8 dp` (`--space-2`) |
| **Web / PWA (WCAG 2.5.8 / 2.5.5)** | `44 × 44 px` (`--touch-target-min`) | `48 px` (`--touch-target-android`) | `8 px` (`--space-2`) |

- **Decouple Visual Size from Hit Box:** A `20px` back chevron or close icon must never have a `20 × 20px` tap area. Wrap it in a `min-width: 44px; min-height: 44px` interactive button (`.touch-target`), or expand the hit area with a transparent `::after` pseudo-element so the visual icon stays crisp while the finger target remains forgiving.
- **Thumb-Zone & Pointer Proximity (Never Maroon Primary CTAs):** On mobile viewports, anchor primary navigation and decisive CTAs generously sized (`48–56px` height, full-width or prominent pill) inside the natural **thumb zone** (lower third / bottom sheet, padded cleanly above `--safe-area-bottom`)—never shrink critical CTAs into distant top corners. On desktop, place frequent actions close to the active selection or pointer focus (contextual row controls, anchored popovers, inline form submit bars) instead of forcing cross-screen travel.
- **Intentional Friction for Destructive Actions:** Apply Fitts's Law defensively on irreversible actions (Delete, Reset, Revoke): keep them visually quieter, separated by at least `--space-6` (`24px`) from the primary CTA or disclosed inside an overflow menu / confirmation step to prevent accidental taps.

### 2.4 Mobile & PWA Safe-Area Insets

Modern phones place notches, Dynamic Islands, camera cutouts, rounded corners, and home-indicator bars over the viewport perimeter. Never hardcode `padding-top: 44px` or `padding-bottom: 34px`—device geometries vary continuously.

Use the canonical CSS safe-area variables defined in [`../assets/design-tokens.css`](../assets/design-tokens.css):

```css
/* Always combine base 8pt spacing with dynamic hardware safe-area insets */
.app-topbar {
  padding-top: calc(var(--space-2) + var(--safe-area-top));
  padding-inline: max(var(--space-4), var(--safe-area-left))
                  max(var(--space-4), var(--safe-area-right));
}

.app-bottom-dock {
  padding-bottom: calc(var(--space-4) + var(--safe-area-bottom));
  padding-inline: max(var(--space-4), var(--safe-area-left))
                  max(var(--space-4), var(--safe-area-right));
}
```

- **Viewport Units:** Use `min-height: 100dvh` (dynamic viewport height) or `100svh` (small viewport height) instead of `100vh` so mobile browser chrome expansion/collapse does not cause vertical jump or clip fixed footers.
- **Landscape Cutouts:** Always use `max(var(--space-4), var(--safe-area-left))` and `max(var(--space-4), var(--safe-area-right))` on full-width containers so landscape notches never clip leading text.

### 2.5 Responsive Gutter & Margin Matrix

| Viewport Class | Breakpoint Range | Side Margin | Grid Columns | Column Gutter | Card Internal Padding | Max Content Width |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Compact Mobile** | `< 640px` | `--space-4` (`16px`) | `4` | `--space-4` (`16px`) | `--space-4` (`16px`) | `100%` |
| **Tablet / Large Phone** | `640px – 1023px` | `--space-6` (`24px`) | `8` | `--space-4` (`16px`) | `--space-6` (`24px`) | `100%` |
| **Desktop** | `1024px – 1439px` | `--space-8` (`32px`) | `12` | `--space-6` (`24px`) | `--space-6` (`24px`) | `1200px` |
| **Wide Desktop** | `>= 1440px` | `--space-8` (`32px`) | `12` | `--space-6` (`24px`) | `--space-6` (`24px`) | `1280px` |

### 2.6 Forgiving Form Ergonomics (Postel's Law & Chunked Validation)

- **Postel's Law (Liberal Input, Strict Output):** *"Be conservative in what you send, be liberal in what you accept."* Accept spaces, hyphens, parentheses, or country prefixes in phone/card numbers, mixed case in emails/promo codes, and varied date separators—then normalize silently in code (**Tesler's Law**) rather than rejecting valid human formatting.
- **Never Punish Mid-Typing:** Defer format error messages until `onBlur`, submit, or calm post-typing pause; never flash red borders while the user is mid-keystroke. Pair every validation error with concrete recovery guidance (**Closed Feedback Loops**).
- **Chunked Form Regions (Miller + Common Region):** Group long forms into **`3–5` logical fieldsets** separated by `--space-6` (`24px`)–`--space-8` (`32px`), keeping each field's label `--space-1` (`4px`) above its input (**Law of Proximity**) and full-width/accessible hit targets (`>= 44–48px` height).

---

## Pass 3: Constrained 4-Level Type Scale — Cut Font Sizes Down to Four

Font-size sprawl (`11px`, `12px`, `13px`, `14px`, `15px`, `17px`, `20px`, `26px`, `34px` on a single screen) is the fastest giveaway of uncrafted UI. Collapse every screen down to **at most 4 semantic font sizes**.

### 3.1 Hard Rule: Never Introduce a 5th Arbitrary Font Size

- **Maximum 4 distinct computed font sizes per screen:** `Display`, `Heading`, `Body`, and `Caption`.
- **How to create nuance without adding a 5th size:**
  1. Vary **font weight** within a role (e.g., `Body` `400` for narrative copy vs. `Body` `500` for control labels and key table values).
  2. Vary **ink contrast tier** (`--text-primary` vs. `--text-secondary` vs. `--text-muted`).
  3. Vary **casing and tracking** on `Caption` (`uppercase` + `+0.04em` for eyebrow/field labels vs. sentence case + `+0.01em` for timestamps and helper text).
  4. Apply `tabular-nums` or `--font-mono` for structured codes/IDs while keeping the exact same `Body` or `Caption` size.
- **Only Permitted Exception:** Integrating into a strict pre-existing enterprise design system whose brand tokens mandate a specific extra level—and even then, use no more than 4 active roles on any single screen view.

### 3.2 Canonical 4-Level Typographic Specification

| Role | CSS Token | Fluid Size Value (`rem` / `px`) | Font Weight | Line Height | Tracking (`letter-spacing`) | Default Ink Tier | Semantic Use |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Display** | `--text-display` | `clamp(2.25rem, 4vw + 1rem, 3rem)` (`36px–48px`) | `600–700` | `1.08` | `-0.025em` | `--text-primary` (100% ink) | Single primary metric, KPI, countdown, or hero headline |
| **Heading** | `--text-heading` | `clamp(1.125rem, 1vw + 0.9rem, 1.375rem)` (`18px–22px`) | `600` | `1.25` | `-0.01em` | `--text-primary` (100% ink) | Section titles, sheet headers, route/entity codes, card titles |
| **Body** | `--text-body` | `1rem` (`16px`; `14px–16px` range) | `400–500` | `1.5` | `0` | `--text-primary` (values) / `--text-secondary` (prose) | Readable copy, primary list values, form inputs, buttons |
| **Caption** | `--text-caption` | `0.75rem` (`12px`; `11px–12px` range) | `500` | `1.3` | `+0.01em` (`+0.04em` uppercase) | `--text-muted` (or `--text-secondary` over glass) | Field labels, units, timestamps, status pills, helper notes |

> **Optical Tracking Physics:** Large display text needs *negative* tracking (`-0.025em`) and tight leading (`1.08`) so big letters cohere into a single silhouette; small captions need *positive* tracking (`+0.01em`, or `+0.04em` when uppercased) so small glyphs remain legible at a glance.

### 3.3 Numeric & Data Typography (`tabular-nums` & Value-vs-Unit Hierarchy)

Proportional digits (`1` narrower than `8`) cause live timers, prices, coordinates, and table columns to jitter horizontally every time a number updates.

1. **Mandatory Tabular Numerals:** Apply `font-variant-numeric: tabular-nums` (`.tabular-nums` on Web, `FontFeature.tabularFigures()` in Flutter, `fontVariant: ['tabular-nums']` in React Native, `.monospacedDigit()` in SwiftUI, `fontFeatureSettings = "tnum"` in Jetpack Compose) to all KPIs, prices, timers, percentages, timestamps, and tabular data.
2. **Value-vs-Unit Styling (Zero 5th Size Required):** Demote units, currency prefixes, and fractional cents by stepping down to an existing canonical role (`Heading` or `Body`) and shifting ink to `--text-secondary` or `--text-muted`, aligned cleanly on the typographic baseline:

| Data Pattern | Visual Styling Recipe | Roles Used |
| :--- | :--- | :--- |
| **Duration (`2h 14m`)** | **`2`** (`Display`, `--text-primary`) `h` (`Heading`, `--text-muted`, `margin-inline-end: var(--space-1)`) **`14`** (`Display`, `--text-primary`) `m` (`Heading`, `--text-muted`) | Display + Heading |
| **Currency (`$1,240.00`)** | `$` (`Heading`, `--text-secondary`) **`1,240`** (`Display`, `--text-primary`) `.00` (`Heading`, `--text-muted`) | Display + Heading |
| **KPI + Delta (`98.4%`)** | **`98.4`** (`Display`, `--text-primary`) `%` (`Heading`, `--text-secondary`) beside `+2.1% vs last 7d` (`Caption`, `--status-positive`) | Display + Heading + Caption |
| **Route / Code (`SFO → NRT`)** | **`SFO`** (`Heading`, `--text-primary`) `→` (`Body`, `--text-muted`) **`NRT`** (`Heading`, `--text-primary`) | Heading + Body |

### 3.4 Readable Line Measure (`45–75ch`)

Long lines spanning a wide desktop monitor exhaust eye tracking; overly narrow lines break rhythm.

- **Prose & Descriptions:** Constrain paragraphs, empty states, and multi-line alerts to **`45ch–75ch`** (optimal target: `65ch`, encoded as `--measure-prose: 65ch`).
- **Display & Headings:** Target `14ch–28ch` per line and apply `text-wrap: balance` so headlines never orphan a single word on line two. Apply `text-wrap: pretty` to body paragraphs where supported.

### 3.5 Dynamic Type & Accessibility Scaling

- **Use `rem` (Web) / `sp` (Android) / Dynamic Type (iOS):** Never hardcode `px` on text sizes, so user font preferences and 200% browser zoom (WCAG 1.4.4 Resize Text) scale reliably.
- **Zoom-Safe Fluid `clamp()`:** Notice that `--text-display: clamp(2.25rem, 4vw + 1rem, 3rem)` and `--text-heading: clamp(1.125rem, 1vw + 0.9rem, 1.375rem)` combine a `vw` fluid term with a `rem` base term. Pure `vw` fonts (`clamp(2rem, 5vw, 3rem)`) fail WCAG 1.4.4 zoom tests because viewport width does not grow when a user zooms text; adding `+ 1rem` / `+ 0.9rem` preserves zoom responsiveness.
- **Flexible Containers:** Never set fixed `height` or `overflow: hidden` on single-line labels, pills, or metric cards when text scales to 200%. Use `min-height`, vertical padding (`--space-1` / `--space-2`), and flex wrapping so enlarged Dynamic Type flows cleanly without clipping.

---

## Structural Verification Gate (Before Pass 4)

Do not advance to [`02-depth-atmosphere.md`](./02-depth-atmosphere.md) until every item passes (see [`05-ux-laws-playbook.md`](05-ux-laws-playbook.md) for deep recipes):

- [ ] **Squint Test & Von Restorff Isolation:** Exactly one Tier-1 focal anchor dominates within 1 second; comparison grids isolate at most one recommended option via accent rim, elevation, and quiet badge.
- [ ] **Color Budget, Hick & Miller Chunking:** Accent color stays within 10%; top-level menus, filter bars, and action sheets cap at `3–5` primary options + `"More ▾"` / `⋯` overflow; dense forms and KPIs chunk into `3–5` scannable groups; semantic status colors pair with text or iconography.
- [ ] **Gestalt Triad & Restraint:** Proximity (`2×` group vs. item spacing), Similarity (consistent interactive vs. static affordances), and Common Region (`<= 2` surface levels, single elevated/glass sheet per group) replace nested bordered boxes.
- [ ] **Mental Models, Scanning & Simplicity:** Layout honors conventions (**Jakob**), labels ambiguous icons and pins active filters (**Recognition**), anchors key destinations first and last (**Serial Position**), shows stepped/seeded progress (**Goal-Gradient**), strips redundant UI (**Occam**), and absorbs complexity in smart defaults (**Tesler**).
- [ ] **Doherty, Peak-End, Postel & Closed Feedback Loops:** Actions return `< 400ms` feedback, all 6 loop states (`idle → press → pending → success/undo → error + recovery → empty`) are designed, inputs accept flexible formats without mid-typing scolding (**Postel**), completion states reflect **Peak-End** care, and polish never masks broken flows (**Aesthetic-Usability** guardrail).
- [ ] **8pt Grid & Concentricity:** Every margin, padding, and gap maps to `--space-1`..`--space-16` (`4px` strictly micro-only), and nested corner radii obey `R_outer = R_inner + padding`.
- [ ] **Fitts's Law, Touch & Safe Areas:** All interactive controls meet `>= 44×44px` (`48×48dp` Android) with `>= 8px` inter-target spacing, primary CTAs sit generously sized in the mobile thumb zone or near pointer focus, and `env(safe-area-inset-*)` is honored.
- [ ] **4-Level Type Cap:** Screen uses `<= 4` distinct font sizes (`Display`, `Heading`, `Body`, `Caption`), `tabular-nums` on all metrics, and `45–75ch` prose measure.
