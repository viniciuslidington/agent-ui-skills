---
name: ui-motion-craft
description: >-
  Adds fast, quiet, physical animations and micro-interactions to Web, PWA,
  and Mobile (Flutter, React Native/Expo, SwiftUI, Jetpack Compose) interfaces
  grounded in motion physics, UX timing laws, and 13 production interaction
  patterns: tactile button press, sliding tab indicator, tabular rolling
  counters, origin-aware expanding cards, desktop-only magnetic buttons and
  mouse spotlights, icon morphing, expanding buttons, RTL-aware slide
  direction, FLIP animated sorting, accessible drag-and-drop, interruptible
  springs, and exact-slot animated undo. Use when asked to animate UI, refine
  transitions, tune spring physics, fix sluggish or janky motion, or audit
  motion performance and accessibility. Don't use for static visual hierarchy,
  8pt layout, color, glass, or typography redesign (use ui-ux-polish instead),
  nor for backend APIs, database schemas, CI/CD pipelines, infrastructure
  scripts, non-UI business logic, or unit-test scaffolding.
---

# UI Motion Craft — Fast, Quiet, Physical Micro-Interactions

Follow one doctrine: **"Fast, Quiet, Physical."** Every animation must either
**explain what changed** (origin, direction, reorder, state) or **confirm an
interaction** (press, copy, save, delete). If an effect does neither, leave it
out. Improve interactions that already exist—never invent a feature just to
animate it.

Map these physics and tokens onto the project's existing stack (CSS/WAAPI/View
Transitions, `motion/react`, Flutter, React Native Reanimated, SwiftUI, or
Jetpack Compose) instead of introducing redundant animation libraries.

> **Companion Skill (`ui-ux-polish`):** `ui-motion-craft` governs animation
> physics, `< 300ms` timing budgets, interruptibility, and interactive
> micro-interactions. Whenever a screen first needs visual hierarchy, cognitive
> UX laws (Hick, Von Restorff, Fitts), 8pt spacing, 4-level type scale,
> edge-to-edge hero, layered glass, or tactile surface volume, apply
> **`ui-ux-polish`** before or alongside this skill.

---

## Quick Platform Routing (Progressive Disclosure)

Read **only** the companion files required for the active task and stack:

| Target / Need | Reference & Tokens to Read | Reference Example / Tool |
| :--- | :--- | :--- |
| **Motion Physics & UX Timing Laws** | [references/01-physics-and-ux-laws.md](references/01-physics-and-ux-laws.md) | — |
| **13 Micro-Interaction Patterns Spec** | [references/02-micro-interaction-patterns.md](references/02-micro-interaction-patterns.md) | — |
| **Web (Vanilla CSS / WAAPI / View Transitions / FLIP)** | [references/03-platform-adapters.md](references/03-platform-adapters.md) · [assets/motion-tokens.css](assets/motion-tokens.css) | [examples/web-pwa-motion-playground.html](examples/web-pwa-motion-playground.html) |
| **Web (React / Next.js + `motion/react` + Tailwind)** | [references/03-platform-adapters.md](references/03-platform-adapters.md) · [assets/motion-tokens.json](assets/motion-tokens.json) | [examples/react-motion-patterns.tsx](examples/react-motion-patterns.tsx) |
| **PWA (Standalone Mobile Touch & Overscroll)** | [references/03-platform-adapters.md](references/03-platform-adapters.md) · [assets/motion-tokens.css](assets/motion-tokens.css) | [examples/web-pwa-motion-playground.html](examples/web-pwa-motion-playground.html) |
| **Flutter / React Native (Reanimated + Gesture Handler)** | [references/03-platform-adapters.md](references/03-platform-adapters.md) · [assets/motion-tokens.json](assets/motion-tokens.json) | [examples/mobile-flutter-rn-motion.md](examples/mobile-flutter-rn-motion.md) |
| **Native iOS (SwiftUI) / Android (Jetpack Compose)** | [references/03-platform-adapters.md](references/03-platform-adapters.md) · [assets/motion-tokens.json](assets/motion-tokens.json) | — |
| **Motion Audit, Anti-Patterns & 100pt Rubric** | [references/04-anti-patterns-and-audit.md](references/04-anti-patterns-and-audit.md) | [scripts/audit_motion.py](scripts/audit_motion.py) |

---

## Step 1: Interaction Audit First ("What Earns Motion?")

Before writing animation code, run a 60-second interaction audit:

1. **Apply the two-question gate:** Does this motion *explain what changed* or *confirm an interaction*? Strip decorative entrances, permanent loops, and invented widgets.
2. **Score by Frequency of Use:** Scale duration inversely with how often a user performs the action:

| Usage Tier | Examples | Timing Budget | Motion Strategy |
| :--- | :--- | :--- | :--- |
| **High-Frequency / Power Tools** | `⌘K` command palettes, search inputs, inline toggles, rapid list filters | `0ms–100ms` (`--duration-instant` / `--duration-press`) | Instant snap or crisp press dip; zero entrance ceremony |
| **Standard Navigation & State** | Tabs, dropdowns, popovers, expanding cards, FLIP sorting, step slides | `150ms–220ms` (`--duration-fast` / `--duration-normal`) | Compositor `--ease-out` or `snappy`/`gentle` spring; exits faster than entrances |
| **Low-Frequency / Peak-End** | Order/payment confirmation, celebratory checkmark, first-time reveal, undo | `220ms–300ms` (`--duration-emphasis` max; `6000ms` undo bar) | Expressive `--ease-overshoot` or `bouncy` spring; craft the completion peak |

3. **Check platform, locale & accessibility constraints:** Confirm RTL support (`dir="rtl"` / `Directionality` / `I18nManager.isRTL`), fine vs. coarse pointer (desktop hover vs. touch), keyboard/non-drag reordering fallbacks, and reduced-motion APIs.
4. **Capture a baseline score (existing UI):** Run `python3 scripts/audit_motion.py <target>` before modifying files so before/after deltas are objective.

---

## Canonical Motion Token Vocabulary

Adopt or map these canonical token names from [assets/motion-tokens.css](assets/motion-tokens.css)
and [assets/motion-tokens.json](assets/motion-tokens.json):

- **Durations:** `--duration-instant` (`0ms`), `--duration-press` (`100ms`), `--duration-fast` (`150ms`), `--duration-normal` (`220ms`), `--duration-emphasis` (`300ms` max standard UI cap), `--duration-undo` (`6000ms` reversible undo window)
- **Easings (never `linear` for interactive UI):** `--ease-out` (`cubic-bezier(0.22, 1, 0.36, 1)`), `--ease-in-out` (`cubic-bezier(0.45, 0, 0.55, 1)`), `--ease-spring` (`cubic-bezier(0.34, 1.56, 0.64, 1)`), `--ease-overshoot` (`cubic-bezier(0.175, 0.885, 0.32, 1.275)`), `--ease-snappy` (`cubic-bezier(0.2, 0, 0, 1)`)
- **Spring Physics Presets (JS / Flutter / RN / Native):** `snappy` (`stiffness: 500, damping: 35, mass: 0.8`), `gentle` (`stiffness: 300, damping: 30, mass: 1.0`), `bouncy` (`stiffness: 420, damping: 22, mass: 0.9`)
- **Choreography & Limits:** `--stagger-step` (`35ms`), `--stagger-max` (`240ms`), `--scale-press` (`0.97`), `--scale-emphasis` (`1.2`), `--magnetic-max` (`6px`)

---

## Step 2: Core Physics & UX Timing Laws

*Full cross-platform physics equations, Portuguese/English terminology, and reduced-motion mapping: [references/01-physics-and-ux-laws.md](references/01-physics-and-ux-laws.md).*
*(For static UX laws—Fitts's Law, Hick's Law, Von Restorff Effect, and Solid Drawing/Tactile Volume—see companion skill `ui-ux-polish`.)*

- **Physicality & Organic Shape:** **Slow In, Slow Out** (accelerate/decelerate naturally—never `linear` on UI); **Squash & Stretch** (subtle volume-preserving deformation on impacts/toggles); **Rubber Banding** (damped resistance past scroll/drag limits with spring snap-back); **Anticipation** (`2–4px` / `40–60ms` micro-recoil before directional launches); **Exaggeration** (scale key feedback like `1.2x` + semantic color rather than flat color-only swaps).
- **Spatial Continuity & Choreography:** **Origin Awareness** (popovers, menus, and cards grow from their trigger's exact `transform-origin` / rect, never screen center); **Stagger** (`25–45ms` sequential entrance capped at `<= 240ms` total); **Follow-Through** (inner labels/CTAs settle `30–60ms` after parent container); **Arcs** (2D travel uses curved paths via `offset-path` / `MaterialRectArcTween`, not robotic straight lines); **Secondary Action** (lightweight supporting cue like `Copy → ✓` + transient `Copied` pill).
- **Responsiveness & Emotional Timing:** **Timing `< 300ms`** (100–300ms UI budget; `~200ms` sweet spot; exits faster than entrances); **Doherty Threshold `< 400ms`** (acknowledge every action visually under 400ms via instant press, optimistic UI, or progressive skeletons); **Interruptible Motion** (re-triggering reverses smoothly mid-flight from current position/velocity—never lock input); **Frequency of Use** (frequent tools near-instant); **Peak-End Rule** (invest craft in emotional peaks and completion endings while keeping routine transitions quiet).

---

## Step 3: The 13 High-Craft Micro-Interaction Patterns

*Complete implementation recipes, numeric defaults, and platform code: [references/02-micro-interaction-patterns.md](references/02-micro-interaction-patterns.md) & [references/03-platform-adapters.md](references/03-platform-adapters.md).*

| # | Pattern | Motion Recipe & Budget | Mandatory Guardrails |
| :--- | :--- | :--- | :--- |
| 1 | **Button Press** | `scale(0.97)` on press (`--duration-press` `~100ms`) + spring return | Compositor `transform` only; never shift layout or delay click |
| 2 | **Sliding Tab Indicator** | Single shared pill gliding across active tab/filter (`--duration-normal`, `snappy`) | Use `transform` / shared `layoutId` (never `left`/`width`); keep interruptible |
| 3 | **Rolling Number Counter** | Smooth vertical digit roll only when value changes (`--duration-normal`) | Mandatory `tabular-nums` / `tabularFigures()` + fixed digit width |
| 4 | **Expanding Cards** | Shared-element / FLIP expand from exact card origin; collapse back to origin | Add `30–60ms` follow-through for inner details; preserve origin on close |
| 5 | **Magnetic Buttons** | Subtle cursor pull (`<= 6px`, `--magnetic-max`) on primary hero CTA only | **Desktop fine-pointer ONLY** (`@media (hover: hover) and (pointer: fine)`) |
| 6 | **Mouse Spotlight** | Soft brand-tinted radial glow tracking pointer on one focused dark section | **Desktop fine-pointer ONLY** (`pointer: fine`); never global or on light forms |
| 7 | **Icon Morphing** | Smooth path/stroke morph (`Copy ↔ ✓`, `Menu ↔ Close`, `Play ↔ Pause`, `+ ↔ ✓`, `Sun ↔ Moon`) | `150ms–220ms`; keep icon box fixed and sync accessible label/state |
| 8 | **Expanding Buttons** | Icon widens to labeled pill on hover/focus as siblings glide aside, or `+` FAB fans out | Smooth FLIP/`layout` shift (no jumps); trigger on `:focus-visible` too |
| 9 | **Slide Direction** | `Next` enters from right, `Back` from left (steppers, galleries, calendars) | **Mandatory RTL reversal** (`dir="rtl"`, `Directionality`, `I18nManager.isRTL`) |
| 10 | **Animated Sorting** | FLIP / `layout` glide when lists re-sort or filter (`--duration-normal`, `gentle`) | Compositor `transform` only; cap stagger (`<= 240ms`) on long lists |
| 11 | **Drag and Drop** | Real-time sibling displacement + elevated shadow/tilt on existing reorderable lists | **Mandatory non-drag keyboard/button fallback**; confirm if move notifies others |
| 12 | **Interruptible Animations** | Second tap/hover reverses smoothly mid-flight from current position/velocity | Never block taps with `isAnimating` locks or non-interruptible `@keyframes` |
| 13 | **Animated Undo** | Reversible delete collapses row + `5–6s` (`--duration-undo`) Undo bar | **Restore into exact original slot**; keep explicit confirmation on permanent deletes |

---

## Hard Non-Negotiables & Forbidden Anti-Patterns

Never ship these regressions (full anti-pattern catalog, 100-point rubric & remediation playbook in
[references/04-anti-patterns-and-audit.md](references/04-anti-patterns-and-audit.md)):

- **60/120fps Compositor-Only:** Animate strictly `transform`, `opacity`, and `clip-path`. Never use `transition: all` or animate layout-thrashing properties (`width`, `height`, `top`, `left`, `margin`, `padding`, `font-size`).
- **Timing & Easing Discipline:** Never use `linear` easing on interactive UI (reserve `linear` strictly for continuous spinners/marquees/progress). Keep standard UI transitions `<= 300ms`, cap total stagger at `<= 240ms`, and keep high-frequency tools (`⌘K`, typing) near-instant (`0–100ms`).
- **Interruptibility & Continuity:** Never lock pointer/touch input while animating, never pop contextual overlays from screen center instead of trigger origin, and never append Animated Undo items to the bottom of the list instead of their original slot.
- **Accessibility, Pointer & Locale Safety:** Always honor `prefers-reduced-motion` (`useReducedMotion`, `disableAnimationsOf`, `isReduceMotionEnabled`) by replacing spatial travel with instant updates or quiet fades. Gate magnetic/spotlight effects to `(hover: hover) and (pointer: fine)`, invert directional slides in RTL, pair drag-and-drop with keyboard/button actions, and enforce `tabular-nums` on animated counters.

---

## Step 4: Automated Verification

After implementing or refining UI motion, run the zero-dependency auditor against your modified UI files or directory:

```bash
python3 scripts/audit_motion.py <target_path> --platform auto --format markdown
```

- **Platforms:** `--platform auto|web|pwa|flutter|rn` (recursively scans `.css`, `.scss`, `.html`, `.tsx`, `.jsx`, `.vue`, `.svelte`, `.dart`, `.ts`, `.js`).
- **Strict / Machine Modes:** Pass `--strict` to exit non-zero on warnings as well as errors, `--format json` for structured output, or `--version` to check CLI version.
- **Rules Enforced:** `motion-linear-ui`, `motion-duration-budget`, `motion-layout-thrash`, `motion-reduced-motion`, `motion-pointer-guard`, `motion-rtl-slide`, `motion-tabular-counter`.
- **Intentional Exceptions:** Exclude intentional "before/cheap" demo lines with inline `/* motion-ignore */` / `// motion-ignore`, or wrap multi-line blocks with `/* motion-ignore-start */ ... /* motion-ignore-end */` (also supported with `//` and `<!-- ... -->` comments).
- **Quality Gate:** Target **>= 85/100** with **0 errors**. Re-run after fixing flagged lines until clean.

### Reporting Changes to the User

Keep the closing summary concise and traceable:
1. **Interaction Audit & Patterns Applied:** State which interactions earned motion, their frequency tier, and which of the 13 patterns were implemented.
2. **Physics & Guardrails Confirmed:** Note compositor-only properties, timing budgets, interruptibility, reduced-motion, RTL, fine-pointer, and keyboard/undo safeguards.
3. **Audit Score:** Report the before/after `audit_motion.py` score (e.g., `58/100 -> 98/100`, 0 errors) and any explicitly justified warnings.

---

## Final Verification Checklist

Confirm every item before completing the task:

- [ ] **Doctrine & Frequency:** Every animation explains a change or confirms an interaction; high-frequency tools stay `0–100ms`, standard UI `<= 300ms`, Doherty feedback `< 400ms`.
- [ ] **Physics & Compositor 60/120fps:** Non-linear easings or calibrated springs (`snappy`/`gentle`/`bouncy`); strictly `transform`/`opacity`/`clip-path` (zero `transition: all` or layout thrash).
- [ ] **Interruptible & Origin-Aware:** Rapid re-triggers reverse smoothly mid-flight; cards/popovers expand from trigger origin; stagger cascades cap at `<= 240ms`.
- [ ] **Pattern Guardrails:** `tabular-nums` on rolling counters; `(hover: hover) and (pointer: fine)` on magnetic (`<= 6px`) & spotlight; RTL inversion on directional slides; keyboard/button fallback + notify confirmation on drag-and-drop; exact-slot restoration (`5–6s` bar) on Animated Undo with confirmation retained for permanent deletes.
- [ ] **Reduced Motion:** `prefers-reduced-motion` / platform reduced-motion API cleanly disables spatial travel without breaking state feedback.
- [ ] **Automated Audit:** `scripts/audit_motion.py` reports **0 errors** and **>= 85/100** (or remaining warnings are explicitly justified).
