# 20 UX Laws Engineering Playbook

This playbook translates **20 foundational cognitive, Gestalt, ergonomic, and behavioral UX laws** into concrete cross-platform UI engineering rules for **Web, PWA, Flutter, React Native/Expo, SwiftUI, and Jetpack Compose**.

Every rule here maps directly to the **6-Pass `ui-ux-polish` workflow** ([`../SKILL.md`](../SKILL.md)) and canonical design tokens ([`../assets/design-tokens.css`](../assets/design-tokens.css), [`../assets/design-tokens.json`](../assets/design-tokens.json)). For structural layout math and typography, pair with [`01-structure-foundation.md`](./01-structure-foundation.md); for depth and glass surfaces, see [`02-depth-atmosphere.md`](./02-depth-atmosphere.md); for anti-patterns and the 100-point rubric, see [`04-anti-patterns-and-audit.md`](./04-anti-patterns-and-audit.md). Whenever a law requires animated transitions, spring physics, or `< 300ms` micro-interactions, hand off motion choreography to the companion skill **`ui-motion-craft`**.

---

## 20-Law Master Routing Matrix

Use this routing table to locate where each law applies in the suite and which engineering guardrail prevents misuse:

| # | UX Law | Core UX Principle | Where It Lives in the Suite | Value & Engineering Guardrail |
| :--- | :--- | :--- | :--- | :--- |
| **1** | **Aesthetic-Usability Effect** | Visually cohesive, well-crafted interfaces are perceived as easier to use and more trustworthy | `ui-ux-polish` Passes 1–6 (especially Passes 4–6 over Passes 1–3) | **Hard Guardrail:** Polish amplifies perceived trust—**never** use glass, shadows, or gradients to disguise broken flows, missing error states, or sub-AA contrast |
| **2** | **Hick's Law** | Decision time grows logarithmically with option count ($T = b \cdot \log_2(n + 1)$) | `ui-ux-polish` Pass 1 (`01-structure-foundation.md`) | Cap primary menus, filter bars, and action sheets at `3–5` visible options + `"More ▾"` / `⋯` overflow; avoid burying urgent actions inside deep nested menus |
| **3** | **Fitts's Law** | Target acquisition depends on target width ($W$) and travel distance ($D$) | `ui-ux-polish` Pass 2 (`01-structure-foundation.md`) | Enforce `>= 44×44px` (`48×48dp` Android) hit boxes with `>= 8px` gap in the mobile thumb zone / desktop pointer focus; apply defensive friction to destructive buttons |
| **4** | **Jakob's Law** | Users spend most of their time on other apps and transfer those mental models to yours | `ui-ux-polish` Pass 1 & Pass 4 (`03-platform-adapters.md`) | Honor platform conventions (iOS bottom tabs/back swipe, Android system back/sheets, Web link/form semantics); innovate only where it delivers clear domain value |
| **5** | **Miller's Law** | Working memory holds roughly `7 ± 2` items (practically `3–5` visual chunks) | `ui-ux-polish` Pass 1 & Pass 3 | Chunk dense forms into `3–5` field sections, KPI strips into `3–4` cards, and long codes/cards/OTPs into `3–4`-character groups (`4242 •••• 4242`) |
| **6** | **Doherty Threshold** | Interaction flow breaks when visual feedback lags beyond `400ms` | `ui-ux-polish` Pass 1 + **`ui-motion-craft`** | Acknowledge taps in `<= 100ms` and reveal optimistic state or layout-matched skeletons well before `400ms`; never block on `2s+` dead spinners |
| **7** | **Law of Proximity** | Elements placed close together are perceived as a single functional unit | `ui-ux-polish` Pass 1 & Pass 2 (`--space-*`) | Maintain `>= 2×` gap ratio (`4px`–`8px` within a group vs. `24px`–`32px` between groups) so spacing replaces heavy horizontal divider lines |
| **8** | **Law of Similarity** | Elements sharing color, shape, or elevation are perceived as sharing behavior | `ui-ux-polish` Pass 1 & Pass 3 | Give interactive controls consistent affordances (filled/tinted/elevated) and static status pills flat, non-clickable styling so users never tap static badges |
| **9** | **Law of Common Region** | Elements enclosed in a shared boundary or tonal surface read as one group | `ui-ux-polish` Pass 1, Pass 2 & Pass 5 | Group related rows inside **one** `--surface-elevated` or Pass 5 `--glass-bg` sheet with concentric radii (`R_outer = R_inner + padding`); ban 3+ nested boxes |
| **10** | **Visual Hierarchy** | Scale, weight, contrast, and spacing direct attention in strict priority order | `ui-ux-polish` Pass 1 & Pass 3 | Pass the **3-Second Squint Test**: 1 Tier-1 focal anchor (`--text-display`), 2–4 Tier-2 context cues, quiet Tier-3 metadata (`--text-muted`), `60–30–10` color discipline |
| **11** | **Progressive Disclosure** | Reveal essential controls first; defer secondary complexity until requested | `ui-ux-polish` Pass 1 (`01-structure-foundation.md`) | Keep initial viewports scannable; move advanced filters, bulk actions, and raw settings into `"More ▾"`, inline accordions, or secondary sheets |
| **12** | **Recognition Rather Than Recall** | People recognize visible cues faster than they recall hidden commands or IDs | `ui-ux-polish` Pass 1 & Pass 3 | Pair ambiguous icons with `--text-caption` labels, show recent items/active filter chips with one-tap clear, and keep field labels visible above inputs |
| **13** | **Von Restorff Effect** | One distinct item inside a uniform set captures attention and memory | `ui-ux-polish` Pass 1 (`01-structure-foundation.md`) | Isolate **exactly one** recommended plan/CTA with `--accent-primary` perimeter, elevation lift, and quiet badge; highlighting `>= 2` siblings cancels the effect |
| **14** | **Peak-End Rule** | Experiences are judged disproportionately by their peak value moment and ending | `ui-ux-polish` Pass 1 + **`ui-motion-craft`** | Craft completion screens, receipts, and empty states with `--status-positive` clarity, summary context, and next step; pair with `ui-motion-craft` celebration springs |
| **15** | **Goal-Gradient Effect** | Motivation accelerates as users perceive measurable proximity to completion | `ui-ux-polish` Pass 1 + **`ui-motion-craft`** | Use stepped progress bars (`Step 2 of 4`), seeded checklists (pre-crediting completed setup), and smooth width/progress transitions via `ui-motion-craft` |
| **16** | **Serial Position Effect** | Users recall and notice the **first** (primacy) and **last** (recency) items best | `ui-ux-polish` Pass 1 & Pass 2 | Place primary destinations and decisive actions in the **first** and **last** slots of bottom nav bars, tab strips, and action lists; place low-frequency items mid-bar |
| **17** | **Tesler's Law** | Every system has irreducible complexity; either the code or the user bears it | `ui-ux-polish` Pass 1 & Forms | Absorb complexity in application logic via smart defaults, locale/timezone detection, and inferred formatting—never dump raw backend toggles onto the user |
| **18** | **Postel's Law** | Be conservative in what you send, liberal in what you accept | `ui-ux-polish` Pass 2 & Forms/Inputs | Accept flexible phone, date, card, and search inputs (`(11) 99999-0000`, `11999990000`, spaces/case), normalize cleanly, and never scold mid-typing |
| **19** | **Occam's Razor** | Among equally effective designs, the simplest one with fewest elements wins | `ui-ux-polish` Pass 1 & Pass 3 | Audit every badge, icon, border, and wrapper: if removing an element loses zero meaning or task speed, delete it |
| **20** | **Feedback Loops** | Every action needs immediate state confirmation and a clear recovery path | `ui-ux-polish` Pass 1 + **`ui-motion-craft`** | Implement the full **6-state loop** (`idle → press → pending → success/undo → error + recovery → empty`) with `ui-motion-craft` micro-confirmations & `6000ms` undo |

---

## Chapter 1: Mental Models & Simplicity

*Laws covered: **Jakob's Law**, **Aesthetic-Usability Effect**, **Occam's Razor**, **Tesler's Law**.*

### 1.1 Jakob's Law — Match Platform Mental Models

Users arrive with strong muscle memory from the OS and flagship apps they use daily. Breaking standard navigation geometry, back gestures, or form semantics forces users to re-learn basic mechanics before they can even start their task.

- **Web / PWA:** Keep primary navigation at top or left rail on desktop (`>= 1024px`) and bottom dock or clean top sheet nav on mobile (`< 640px`). Use real `<a href>` links for navigation (preserving Cmd/Ctrl+click and right-click), `<button type="submit">` inside `<form>` for submissions, and standard `Esc` / backdrop click to dismiss modals.
- **iOS (SwiftUI / PWA on iOS):** Respect top-left back navigation, swipe-from-left-edge back gesture, bottom `TabView` (3–5 tabs), and `sheet` swipe-to-dismiss.
- **Android (Compose / Flutter / RN):** Respect system back behavior, bottom navigation bar (`NavigationBar`) or floating bottom sheet, and `48dp` Material touch targets.
- **Cross-Platform Guardrail:** Never hijack native scroll direction (horizontal scroll-jacking on vertical mouse wheels), replace standard search (`⌘K` / magnifying glass) with obscure symbols, or invert `Cancel` / `Confirm` placement mid-app.

```text
BEFORE (Broken Mental Model)                 AFTER (Jakob-Aligned Conventions)
┌─────────────────────────────────┐          ┌─────────────────────────────────┐
│ [✓ Confirm]          [× Cancel] │ <- Swapped│ [← Back]   Checkout             │
│ (Tapping backdrop does nothing) │          │  ...                            │
│ Custom div pretending to be <a> │          │ [ Cancel ]     [ Confirm Pay  ] │
└─────────────────────────────────┘          └─────────────────────────────────┘
```

### 1.2 Aesthetic-Usability Effect (+ Non-Negotiable Guardrail)

Users perceive visually coherent interfaces (`8pt` spacing, balanced 4-level typography, restrained `60–30–10` palette, calibrated glass) as **more reliable and tolerant of minor friction**. That trust is real—and dangerous if abused.

> **Aesthetic-Usability Hard Guardrail:**
> Visual polish (Passes 4–6) **amplifies** functional clarity; it **never** excuses broken flows, hidden primary actions, missing error recovery, or low contrast. Pretty `--glass-bg` over unreadable `2.8:1` text or a glossy gradient on a button that fails to show pending/error feedback destroys trust faster than plain HTML.

**Enforcement Rules:**
1. **Structure before atmosphere:** Complete Passes 1–3 (`01-structure-foundation.md`) before adding Pass 4 hero scrims, Pass 5 `--glass-bg`, or Pass 6 `--ambient-primary` washes.
2. **Contrast stays sacred:** All text over glass, scrims, or tactile gradients must pass WCAG AA (`>= 4.5:1` body/caption, `>= 3:1` display/large text).
3. **Zero decorative lies:** Never show a `--status-positive` green checkmark before validation succeeds, and never render fake telemetry or non-interactive "pills" styled like clickable buttons.

### 1.3 Occam's Razor — Subtract Until Meaning Breaks

Every extra border, redundant unit label, decorative bento icon, and duplicate `"View Details"` link taxes visual parsing. When two designs accomplish the exact same user goal, ship the one with **fewer competing elements**.

**Before -> After (KPI & Action Card):**
- **Before (Cluttered):** Card has a category icon box, a pulsing `"Live"` biscuit pill, title `"Monthly Revenue"`, subtitle `"Total revenue generated this month"`, value `"$42,810.00 USD"`, horizontal divider, footer `"Updated 2 mins ago"`, and `"View Report →"` button. (8 competing tokens).
- **After (Occam-Trimmed):**
  - Eyebrow (`--text-caption`, `--text-muted`): `MONTHLY REVENUE · UPDATED 2M AGO`
  - Focal Anchor (`--text-display`, `--text-primary`, `tabular-nums`): `$42,810` + muted `.00` (`--text-heading`)
  - Context Delta (`--text-caption`, `--status-positive`): `+12.4% vs last month`
  - Make the single `--surface-elevated` card itself the interactive row/link (with subtle chevron `›`), cutting redundant sub-chrome in half.

### 1.4 Tesler's Law — Absorb Complexity in Code, Not UI

**Tesler's Law (Law of Conservation of Complexity)** states that every workflow has an irreducible core of complexity. You cannot wish it away—you can only choose **who handles it**: your engineering logic or your user.

**Where Engineering Should Absorb Complexity:**
- **Smart Defaults & Inference:** Auto-detect currency, timezone (`Intl.DateTimeFormat().resolvedOptions().timeZone`), country calling code, and credit-card network (`4...` → Visa, `5...` → Mastercard) from the first digits typed—never add a separate `"Select Card Type"` dropdown.
- **Sensible Presets + Progressive Override:** Offer `3–4` curated presets (`"Standard"`, `"Compact"`, `"Custom..."`) instead of surfacing 14 raw numeric sliders on the main screen.
- **Batch & Automatic Normalization:** Convert uploaded CSV delimiters, date formats, or billing addresses in code instead of rejecting the user's file with `"Error: must use YYYY-MM-DD and semicolon delimiter"`.

---

## Chapter 2: Cognitive Load & Scanning

*Laws covered: **Hick's Law**, **Miller's Law**, **Progressive Disclosure**, **Recognition Rather Than Recall**, **Visual Hierarchy**, **Von Restorff Effect**.*

### 2.1 Hick's Law — Cap Choices at `3–5` + Overflow

As visible options increase, reaction and decision time climb logarithmically. A toolbar with 11 equal buttons or a filter bar with 14 ungrouped chips stalls action.

- **Navigation & Filter Bars:** Cap top-level visible choices at **`3–5` primary items**. Place remaining options behind a clean `"More ▾"` / `⋯` overflow menu or filter drawer.
- **CTA Hierarchy:** Allow **1 primary `--accent-primary` CTA** and **at most 1 quiet secondary action** per card, modal, or bottom sheet.
- **Sorting & Priority:** Order the `3–5` visible choices by frequency of use (`ui-motion-craft` *Frequency of Use* aligns here too: high-frequency actions stay immediate and fast).

### 2.2 Miller's Law — Chunk Dense Data & Forms into `3–5` Groups

Human working memory holds roughly `7 ± 2` unchunked items, and mobile scanning drops comfortably to **`3–5` visual chunks** before fatigue sets in.

**Concrete Cross-Platform Chunking Rules:**
1. **KPI Strips & Grids:** Group related metrics into `3–4` borderless columns (e.g., `GATE · SEAT · BOARDING`) separated by `--space-6` (`24px`), never a 12-tile wall of identical boxes.
2. **Forms (> 5 Fields):** Split long forms into `3–5` titled chunks (`Contact`, `Shipping`, `Payment`) separated by `--space-8` (`32px`) or clear stepper stages—never a continuous 18-input scroll wall.
3. **Formatted Codes, Cards, Phones & OTPs:** Break machine strings into 3–4 character chunks visually while storing raw unspaced strings in state:
   - Card number: `4532  8190  2214  9011`
   - 6-digit 2FA / OTP: `482  910` (two 3-digit chunks, `tabular-nums`, `--font-mono` or `--text-heading`)
   - IBAN / API keys / Flight locators: group with `--space-1` (`4px`) or non-breaking space separators.

### 2.3 Progressive Disclosure — Stage Complexity on Demand

Show users **only what they need for the current step**, while keeping secondary capabilities reliably discoverable:

- **Tiered Disclosure Ladder:**
  1. **Always visible:** Tier-1 focal value, Tier-2 context, primary CTA, and `3–5` top filters.
  2. **One tap away:** `"Advanced options ▾"` inline disclosure (`<details>` on Web, `AnimatedSize` / `ExpansionTile` in Flutter, `DisclosureGroup` in SwiftUI, animated `Column` in Compose).
  3. **Contextual modal / sheet:** Bulk edit, export configuration, audit logs, and destructive resets inside `⋯` overflow menus or bottom sheets.

### 2.4 Recognition Rather Than Recall — Make State & Labels Visible

Never force users to remember what an abstract icon means, which filters they enabled two screens ago, or what a masked value looked like before editing.

**Engineering Checklist for Recognition:**
- **Icon + Label Discipline:** Pair non-universal icons (anything beyond `←`, `✕`, `+`, `🔍`, `⋯`) with a visible `--text-caption` label or keep persistent text headers in bottom nav bars. Never ship icon-only mystery toolbars without labels or instant tooltips.
- **Persistent Active State:** Display active filters as removable chips (`Status: Delayed ✕`, `Date: Last 7d ✕`) directly above the result list so users recognize the query scope immediately.
- **Recents & Previews:** Surface `3–5` recent searches, recently opened projects, or live font/theme previews next to picker options instead of forcing users to recall exact IDs or names.
- **Keep Labels Above Inputs (Not Placeholder-Only):** Never rely solely on placeholder text for field names. Once the user types, a placeholder vanishes and forces recall (`"Wait, was this Billing ZIP or Shipping ZIP?"`). Keep `--text-caption` labels anchored above or floating cleanly inside the field.

### 2.5 Visual Hierarchy & Von Restorff Effect

Visual Hierarchy (`01-structure-foundation.md` §1.1–1.4) and the **Von Restorff Effect (Isolation Effect)** work together so the eye lands immediately on what matters most:

- **3-Second Squint Test + 3 Tiers:**
  - **Tier 1 (1 anchor):** `--text-display` (`36–48px`), `--text-primary`.
  - **Tier 2 (2–4 cues):** `--text-heading` / `--text-body`, `--text-primary` or `--text-secondary`.
  - **Tier 3 (metadata):** `--text-caption`, `--text-muted` (still `>= 4.5:1` contrast).
- **60–30–10 Color Budget:** `60%` `--surface-canvas`, `30%` `--surface-elevated`, `10%` `--accent-primary` + semantic `--status-*`.
- **Von Restorff Isolation:** In pricing tiers, plan selectors, or primary vs. secondary CTAs, isolate **exactly one** recommended item using:
  1. `--accent-primary` `1px`–`2px` perimeter,
  2. One elevation step (`--surface-elevated` + `--glass-shadow`),
  3. A quiet `--text-caption` badge (`Recommended`), and a single filled `--accent-primary` CTA (demote siblings to neutral/ghost).

```text
BEFORE (Cognitive Overload — Recall + Unchunked + Flat Siblings)
┌────────────────────────────────────────────────────────────────┐
│ [?] [⚡] [⚙] [⇪] [★] [◷] [≡] [⊞] [↗] [⏻]    <- 10 mystery icons│
│ [ Placeholder-only input... ] [ Placeholder-only input... ]    │
│ [ Placeholder-only input... ] [ Placeholder-only input... ]    │
│ [ Placeholder-only input... ] [ Placeholder-only input... ]    │
│ [Plan A: Choose]   [Plan B: Choose]   [Plan C: Choose]         │
└────────────────────────────────────────────────────────────────┘

AFTER (Chunked, Recognition-First, Von Restorff Isolated)
┌────────────────────────────────────────────────────────────────┐
│ Filter: [All] [Active] [Pending] [More ▾]   Active: [Last 7d ✕]│
│                                                                │
│ CONTACT DETAILS                     <- Miller chunk 1 of 2     │
│ Full Name                           <- Persistent visible label│
│ [ Jane Doe                       ]                             │
│ Phone (auto-formatted)                                         │
│ [ +1 (415) 555-0192              ]                             │
│                                                                │
│ ┌──────────┐  ╔══════════════════╗  ┌──────────┐               │
│ │ Starter  │  ║ ★ Pro (Rec.)     ║  │ Team     │ <- 1 isolated │
│ │ (Select) │  ║ [  Choose Pro  ] ║  │ (Select) │    Von Restorff│
│ └──────────┘  ╚══════════════════╝  └──────────┘               │
└────────────────────────────────────────────────────────────────┘
```

---

## Chapter 3: Gestalt Spatial Grouping

*Laws covered: **Law of Proximity**, **Law of Similarity**, **Law of Common Region**.*

Gestalt perception rules let interfaces communicate structure effortlessly **without** wrapping every datum in boxes and divider lines.

### 3.1 Law of Proximity — Replace Dividers with `8pt` Math

Items placed closer to each other belong together; items separated by larger gaps belong to distinct groups. Enforce a **minimum `2×` proximity ratio** using canonical spacing tokens (`--space-1..16`):

| Relationship | Canonical Token | Pixel Value | Example |
| :--- | :--- | :--- | :--- |
| **Tightly Coupled Pair** | `--space-1` | `4px` *(micro only)* | Field label → value; icon → badge label |
| **Sibling Stack** | `--space-2` | `8px` | Card title → subtitle; adjacent pill buttons |
| **Group Internal Padding** | `--space-4` | `16px` | Inside a form section, list card, or mobile margin |
| **Distinct Group Separation** | `--space-6` – `--space-8` | `24px` – `32px` | Between form chunks, metric strips, or toolbar & list |
| **Top-Level Section Rhythm** | `--space-12` – `--space-16` | `48px` – `64px` | Between hero band and content bands |

### 3.2 Law of Similarity — Keep Interactive vs. Static Visual Grammar Distinct

By the **Law of Similarity**, if a static tag (`"Flight NH 007"`) and a clickable filter button (`"Filter by Gate"`) use the exact same `--radius-pill` background, border, and font weight, users will waste taps on the static tag or ignore the real button.

**Enforce Role-Based Visual Consistency:**
- **Primary CTA:** Filled `--accent-primary`, tactile volume (`inset 0 1px 0` top highlight + `3%–6%` subtle vertical gradient + tinted shadow), `>= 44px`/`48dp` height.
- **Secondary Action:** Neutral `--surface-elevated` or transparent ghost with crisp `1px` `--glass-border-solid` / hairline border and `--text-primary` label.
- **Static Status Pill / Metadata:** Flat subtle tint (`8%–12%` semantic status fill or bare `--text-muted` + `--text-caption`), **no** elevation shadow, **no** press cursor, and paired with clear icon/label (never color alone).
- **Interactive Chip / Toggle:** Distinct `1px` border or selectable state indicator + `cursor: pointer` + tactile `--duration-press` (`100ms`) feedback (`ui-motion-craft`).

### 3.3 Law of Common Region — One Elevated Surface, Concentric Radii, Zero Nested Boxes

When elements need explicit containment beyond proximity alone, use **one** shared region (`--surface-elevated` or Pass 5 `--glass-bg` sheet) instead of nesting 3+ bordered cards ("Russian Doll UI").

- **Max 2 Surface Levels:** `--surface-canvas` -> `--surface-elevated` (or glass sheet) -> **borderless** rows separated by `--space-4` / `--space-6` (and at most a subtle `1px` hairline inside dense tables).
- **Concentric Geometry (`R_outer = R_inner + padding`):** A `--radius-lg` (`24px`) outer sheet with `--space-4` (`16px`) padding pairs with `--radius-sm` (`8px`) inner controls; a `--radius-xl` (`32px`) sheet with `--space-4` (`16px`) padding pairs with `--radius-md` (`16px`) inner cards.

#### Cross-Platform Gestalt Grouping Patterns

```css
/* Web / PWA: Proximity + Single Common Region + Concentric Radii (zero nested borders) */
.summary-sheet {
  background: var(--surface-elevated);
  border-radius: var(--radius-lg);          /* 24px */
  padding: var(--space-4);                  /* 16px */
  display: grid;
  gap: var(--space-6);                      /* 24px between distinct groups (3x internal gap) */
}

.metric-pair {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);                      /* 4px tight label-to-value proximity */
}

.summary-sheet__cta {
  border-radius: var(--radius-sm);          /* 24px - 16px = 8px concentric */
  min-block-size: var(--touch-target-android); /* 48px */
}
```

```dart
// Flutter: Single elevated region + 8pt Proximity (no nested Card inside Card)
Container(
  padding: const EdgeInsets.all(16), // --space-4
  decoration: BoxDecoration(
    color: tokens.surfaceElevated,
    borderRadius: BorderRadius.circular(24), // --radius-lg
  ),
  child: Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: [
      // Group 1: tight 4px internal proximity
      Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('BALANCE', style: captionMuted),
          const SizedBox(height: 4), // --space-1
          Text('\$4,280.00', style: displayTabular),
        ],
      ),
      const SizedBox(height: 24), // --space-6: 6x internal gap separates groups
      SizedBox(
        width: double.infinity,
        height: 48, // --touch-target-android
        child: FilledButton(
          style: FilledButton.styleFrom(
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)), // 24 - 16 = 8
          ),
          onPressed: onTransfer,
          child: const Text('Transfer Funds'),
        ),
      ),
    ],
  ),
);
```

---

## Chapter 4: Ergonomics, Sequence & Motivation

*Laws covered: **Fitts's Law**, **Serial Position Effect**, **Goal-Gradient Effect**, **Peak-End Rule**.*

### 4.1 Fitts's Law — Size, Thumb Zone & Defensive Friction

Target acquisition time grows with travel distance ($D$) and shrinks with target size ($W$). Meeting minimum dimensions is only half the rule; **placement** determines effortless ergonomics.

- **Minimum Hit Targets:**
  - **Web / PWA:** `>= 44 × 44 px` (`--touch-target-min`), preferred primary CTA height `48px` (`--touch-target-android`).
  - **iOS (SwiftUI):** `>= 44 × 44 pt` (`contentShape(Rectangle())` / `.frame(minWidth: 44, minHeight: 44)`).
  - **Android / Flutter / RN:** `>= 48 × 48 dp` (`hitSlop={{ top: 12, bottom: 12, left: 12, right: 12 }}` for compact icons).
  - **Inter-Target Separation:** At least `--space-2` (`8px`) between adjacent tap targets so fat-finger slips never trigger the wrong action.
- **Mobile Thumb Zone vs. Desktop Pointer Focus:**
  - On mobile (`< 640px`), anchor primary navigation and decisive CTAs (`48–56px` height) in the **lower-third thumb zone**, padded cleanly above hardware home bars (`padding-bottom: calc(var(--space-4) + var(--safe-area-bottom))`, Flutter `SafeArea`, RN `useSafeAreaInsets()`). Never strand the main CTA in the far top-right corner.
  - On desktop (`>= 1024px`), place inline row actions and contextual popovers close to the active selection/pointer focus (paired with `ui-motion-craft` Origin Awareness).
- **Defensive Fitts's Law (Destructive Friction):** Make irreversible actions (`Delete Account`, `Revoke Key`) smaller or visually secondary, separated by at least `--space-6` (`24px`) from the primary positive CTA, or placed behind a confirmation step.

### 4.2 Serial Position Effect — Anchor First & Last Slots

People recall and notice the **first item (primacy)** and **last item (recency)** in a horizontal bar or vertical list far better than items buried in the middle.

**Practical Placement Rules:**
- **Bottom Navigation Bar / Tab Bar (3–5 items):**
  - **First slot (Left / Leading):** Primary home / overview / core feed.
  - **Last slot (Right / Trailing):** Primary creation, account/profile, or decisive checkout/cart destination.
  - **Middle slots:** Secondary browse, search, or settings views.
- **Horizontal Action / Stepper Bars:** Place `Back` / `Cancel` at the leading edge and the primary `--accent-primary` action (`Continue`, `Pay Now`, `Save`) at the trailing edge (automatically mirroring in RTL layouts when using CSS logical properties `padding-inline`, `inset-inline-end`, or `EdgeInsetsDirectional`!).
- **Vertical Summary Lists:** Put the headline value/status first and the primary CTA or takeaway summary last.

```text
MOBILE THUMB ZONE + SERIAL POSITION (Bottom Nav / Action Dock)
┌──────────────────────────────────────────┐
│  Scrollable / Hero Content               │
│                                          │
├──────────────────────────────────────────┤
│ [ Home ]   (Search)  (Saved)  [ Profile ]│  <- First (Primacy) & Last (Recency)
│  ▲ primary                       ▲ key   │     >= 44x44px / 48x48dp targets
│  padding-bottom: var(--safe-area-bottom) │
└──────────────────────────────────────────┘
```

### 4.3 Goal-Gradient Effect — Seeded & Stepped Progress

Users accelerate effort and drop off far less when they clearly see how close they are to finishing a multi-step task.

- **Seeded Progress (Endowed Progress):** If an onboarding flow requires 3 user inputs after account creation, render it as **`Step 2 of 4 (Account Created ✓)`** rather than `Step 1 of 3 (0%)`. Starting slightly past zero measurably improves completion.
- **Concrete Step Labeling:** Show explicit remaining steps (`"2 steps left · ~1 min"`) with `--text-caption` and `tabular-nums`, avoiding vague `"Loading..."` or unnumbered dots.
- **Smooth Progress Motion:** Pair stepped widths or circular rings with **`ui-motion-craft`** (note: deterministic progress bars tracking real % completion are one of the few valid `linear` or `ease-out` cases depending on continuous vs. stepped updates).

### 4.4 Peak-End Rule — Engineer the Milestone & Ending

Users judge an entire 5-minute flow primarily by its **highest emotional peak** (value unlocked) and **final ending screen** (confirmation, receipt, or empty-state transition).

**Before -> After (Payment / Onboarding Completion):**
- **Before (Flat Dead End):** Unstyled toast `"Transaction saved"` disappearing after 2 seconds on an unchanged screen.
- **After (Crafted Peak-End State):**
  1. Calm `--surface-elevated` confirmation sheet with `--status-positive` icon badge (`48px`) + crisp `--text-heading` confirmation (`"Payment sent to Studio Norte"`).
  2. Scannable receipt chunk (`$1,240.00` in `tabular-nums`, confirmation ID, instant delivery timestamp).
  3. Clear closing CTA (`"Back to Dashboard"`) + quiet secondary receipt download link.
  4. Hand off the entrance checkmark scale (`1.0 → 1.2 → 1.0`, `300ms`, `bouncy` spring) and celebratory micro-interaction to **`ui-motion-craft`**.

---

## Chapter 5: Responsiveness, Forgiving Inputs & Closed Loops

*Laws covered: **Doherty Threshold**, **Postel's Law**, **Feedback Loops (Closed 6-State Matrix)**.*

### 5.1 Doherty Threshold (`< 400ms` Perceived Speed)

When an interface stays silent past `400ms`, users lose flow and double-tap buttons (risking duplicate submissions).

- **`0–100ms` (Instant):** Depress button (`--scale-press: 0.97`, `--duration-press: 100ms` via `ui-motion-craft`) and flip local optimistic UI state immediately (like heart, bookmark toggle, archive row removal).
- **`100–399ms` (Transition / Skeleton):** If network data isn't ready within `150–250ms`, reveal **layout-matched skeleton placeholders** using exact `--text-*` line heights and `--radius-*` geometry so zero Cumulative Layout Shift (CLS) occurs when real content arrives.
- **Never Block on Dead Spinners:** Avoid full-screen modal spinners for routine saves, searches, or list refreshes.

### 5.2 Postel's Law — Liberal Input Parsing, Clean Normalized Output

*"Be conservative in what you send, be liberal in what you accept."* Rigid input masks and premature red error borders punish users for harmless formatting differences.

**Postel's Law Form Engineering Rules:**
1. **Accept Natural Human Formatting:**
   - **Phones:** Strip spaces, dashes, dots, and parentheses in code (`"(11) 98765-4321"`, `"11 987654321"`, `"+5511987654321"`) instead of failing validation if a user omits or includes punctuation.
   - **Credit Cards / IBAN / Postal Codes:** Strip spaces/hyphens automatically (`replace(/\s|-/g, '')`), accept pasted values cleanly, and format visually for readability (Miller's Law).
   - **Dates & Search:** Normalize diacritics (`"São Paulo"` matches `"Sao Paulo"`), trim leading/trailing whitespace, ignore case, and accept both `/` and `-` date separators.
2. **Never Scold Mid-Typing ("Reward Early, Punish Late"):**
   - Do **not** flash red `--status-critical` `"Invalid email"` after the user types `"a"` on the very first keystroke.
   - Validate errors **on blur** or on submit; once a field enters an error state, clear the error **immediately as soon as the value becomes valid** while typing (instant positive feedback).
3. **Preserve User Input on Failure:** Never wipe a form or search query if a network request times out—keep every field intact alongside an inline retry action.

```tsx
// Web / React: Postel's Law — liberal input parsing + "reward early, punish late"
function normalizePhone(raw: string): string {
  return raw.replace(/[^\d+]/g, ''); // Accepts spaces, dashes, parens effortlessly
}

function PhoneField({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  const [touched, setTouched] = useState(false);
  const digits = normalizePhone(value).replace(/^\+/, '');
  const isValid = digits.length >= 10 && digits.length <= 15;
  // Punish late (only after blur), reward early (clear error immediately once valid)
  const showError = touched && value.length > 0 && !isValid;

  return (
    <div className="field-group">
      <label htmlFor="phone" className="field-label">Phone number</label>
      <input
        id="phone"
        type="tel"
        inputMode="tel"
        autoComplete="tel"
        value={value}
        aria-invalid={showError}
        aria-describedby={showError ? 'phone-error' : 'phone-hint'}
        onChange={(e) => onChange(e.target.value)}
        onBlur={() => setTouched(true)}
      />
      {showError ? (
        <p id="phone-error" className="field-error" role="alert">
          Enter 10–15 digits (spaces, dashes, and + are fine).
        </p>
      ) : (
        <p id="phone-hint" className="field-hint">
          Spaces, dashes, or +country code accepted automatically.
        </p>
      )}
    </div>
  );
}
```

### 5.3 Closed Feedback Loops — The Complete 6-State Interactive Matrix

Every interactive flow—buttons, mutations, forms, lists, and uploads—must close the feedback loop across **all six states**. Designing only the happy path (`idle` + `success`) leaves users stranded whenever networks lag, fail, or return zero items.

| State | Visual & Structural Contract (`ui-ux-polish`) | Motion & Timing Handoff (`ui-motion-craft`) | Accessibility & Recovery Rule |
| :--- | :--- | :--- | :--- |
| **1. `idle`** | Clear `--accent-primary` or neutral role affordance (Law of Similarity); `>= 44×44px`/`48dp` hit target | Ready at rest; fine-pointer hover contrast lift only | Visible focus ring (`>= 2px`, `--accent-primary`, `>= 3:1` contrast) |
| **2. `active / press`** | Immediate tactile surface shift (subtle darker tonal press state) within `0–100ms` | `--scale-press: 0.97` over `--duration-press: 100ms` (`snappy` spring) | Interruptible mid-tap; never lock input with `isAnimating` |
| **3. `pending / optimistic`** | Show inline spinner inside fixed-width button (zero width jump) OR apply optimistic row update / layout-matched skeleton `< 400ms` | Smooth `150ms` label/spinner crossfade (`--duration-fast`) | Disable duplicate submit (`aria-busy="true"`) while keeping cancel/back reachable |
| **4. `success / undo`** | `--status-positive` icon + label (Peak-End craft), OR non-blocking bottom undo toast for destructive actions (`Archive` / `Delete`) | Icon morph `→ ✓` + `1.2x` exaggeration (`300ms`) or exact-slot Animated Undo with `--duration-undo: 6000ms` timer | Announce via `aria-live="polite"`; let user reverse destructive edits for `6000ms` |
| **5. `error + recovery`** | `--status-critical` icon + specific human explanation (never raw `HTTP 500`) + preserved input + explicit **`Retry`** action | Subtle horizontal shake (`<= 4px`, `150ms`) or crisp inline banner reveal (`--duration-normal: 220ms`) | Roll back failed optimistic state cleanly; `role="alert"` + focus/scroll to first invalid field |
| **6. `empty state`** | Intentional centered `--surface-elevated` card or quiet canvas with icon, concise `--text-heading` explanation, and 1 `--accent-primary` CTA to create/reset filters | Gentle entrance (`--duration-normal`, `--ease-out`), respecting `prefers-reduced-motion` | Distinguish *"No data yet"* (create CTA) from *"No filter matches"* (one-tap `"Clear filters"` CTA) |

#### Cross-Platform Closed-Loop Examples

**SwiftUI (Native iOS — Tactile Press + Closed-Loop Mutation + Undo):**
```swift
enum SubmitPhase: Equatable {
    case idle, pending, success, failure(String)
}

struct PrimaryActionButton: View {
    let title: String
    let phase: SubmitPhase
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            HStack(spacing: 8) { // --space-2
                if case .pending = phase {
                    ProgressView().controlSize(.small)
                } else if case .success = phase {
                    Image(systemName: "checkmark.circle.fill")
                }
                Text(phase == .success ? "Saved" : title)
                    .fontWeight(.semibold)
            }
            .frame(maxWidth: .infinity, minHeight: 48) // Fitts's Law thumb-zone height
            .padding(.horizontal, 16)                  // --space-4
        }
        .buttonStyle(.borderedProminent)
        .disabled(phase == .pending)
        .accessibilityValue(phase == .pending ? "Saving" : "")
    }
}
```

**Jetpack Compose (Native Android — `48dp` Target + Safe-Area + Closed 6-State Feedback):**
```kotlin
@Composable
fun SaveActionBar(
    isPending: Boolean,
    errorMessage: String?,
    onSave: () -> Unit,
    onRetry: () -> Unit
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .navigationBarsPadding() // Hardware safe area
            .padding(16.dp),         // --space-4
        verticalArrangement = Arrangement.spacedBy(8.dp) // --space-2
    ) {
        if (errorMessage != null) {
            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
                modifier = Modifier.fillMaxWidth()
            ) {
                Text(errorMessage, color = MaterialTheme.colorScheme.error)
                TextButton(
                    onClick = onRetry,
                    modifier = Modifier.defaultMinSize(minWidth = 48.dp, minHeight = 48.dp)
                ) { Text("Retry") }
            }
        }
        Button(
            onClick = onSave,
            enabled = !isPending,
            shape = RoundedCornerShape(8.dp), // --radius-sm concentric inside 24dp sheet
            modifier = Modifier
                .fillMaxWidth()
                .heightIn(min = 48.dp) // Material 48dp Fitts's Law minimum
        ) {
            if (isPending) {
                CircularProgressIndicator(modifier = Modifier.size(18.dp), strokeWidth = 2.dp)
            } else {
                Text("Save Changes")
            }
        }
    }
}
```

**React Native / Expo (Mobile Safe-Area + `hitSlop` + Optimistic Undo Loop):**
```tsx
// Enforce 48dp Fitts target even on compact trailing actions via hitSlop + SafeArea
<Pressable
  onPress={handleArchiveWithUndo}
  hitSlop={{ top: 12, bottom: 12, left: 12, right: 12 }}
  accessibilityRole="button"
  accessibilityLabel="Archive item"
  style={({ pressed }) => ({
    minWidth: 48,
    minHeight: 48,
    borderRadius: 8, // --radius-sm
    justifyContent: 'center',
    alignItems: 'center',
    transform: [{ scale: pressed ? 0.97 : 1 }], // --scale-press (pair with Reanimated for springs)
  })}
>
  <ArchiveIcon />
</Pressable>
```

---

## Pre-Ship 20-Law Quick Verification

Before running `python3 scripts/audit_ui_tokens.py <target>` (see [`04-anti-patterns-and-audit.md`](./04-anti-patterns-and-audit.md)), verify these 8 fast checks:

1. **Mental Models & Simplicity:** Does the screen honor platform conventions (**Jakob**), strip unnecessary chrome (**Occam**), absorb formatting/defaults in code (**Tesler**), and avoid disguising broken flows or weak contrast behind pretty glass (**Aesthetic-Usability guardrail**)?
2. **Hierarchy & Isolation:** Does the 3-second squint test isolate **1** focal anchor (**Visual Hierarchy**) and at most **1** recommended comparison option (**Von Restorff**)?
3. **Chunking & Disclosure:** Are menus/filters capped at `3–5` options + `"More ▾"` (**Hick** + **Progressive Disclosure**) and dense forms/codes chunked into `3–5` groups (**Miller**)?
4. **Recognition:** Do non-obvious icons carry visible labels, do inputs keep persistent top labels, and do active filters remain visible as removable chips (**Recognition > Recall**)?
5. **Gestalt Grouping:** Is spacing snapped to `8pt` multiples with `>= 2×` group separation (**Proximity**), are static badges visually distinct from interactive buttons (**Similarity**), and is nesting `<= 2` levels with concentric radii (**Common Region**)?
6. **Ergonomics & Sequence:** Are all targets `>= 44px`/`48dp` inside the thumb zone / pointer focus (**Fitts**), with highest-priority items placed first and last (**Serial Position**)?
7. **Motivation & Closure:** Do multi-step flows show seeded stepped progress (**Goal-Gradient**) and end with a crafted confirmation state (**Peak-End**)?
8. **Responsiveness & Robustness:** Does feedback land `< 400ms` (**Doherty**), do inputs accept flexible formatting without mid-typing scolding (**Postel**), and are all **6 states** (`idle`, `press`, `pending`, `success/undo`, `error + recovery`, `empty`) implemented (**Feedback Loops**)?
