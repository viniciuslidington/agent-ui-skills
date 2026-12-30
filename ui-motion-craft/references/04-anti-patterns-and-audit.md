# Motion Anti-Patterns, 100-Point Audit Rubric & Remediation Playbook

Use this reference to diagnose and eliminate "moves cheap" motion defects, score any interface objectively out of **100 points**, and run a repeatable before/after pre-ship audit with [scripts/audit_motion.py](../scripts/audit_motion.py). Pair with [01-physics-and-ux-laws.md](./01-physics-and-ux-laws.md), [02-micro-interaction-patterns.md](./02-micro-interaction-patterns.md), [03-platform-adapters.md](./03-platform-adapters.md), [assets/motion-tokens.css](../assets/motion-tokens.css), and [assets/motion-tokens.json](../assets/motion-tokens.json).

> **Core Doctrine ("Fast, Quiet, Physical"):** Every animation must either **explain what changed** or **confirm an interaction**. If a motion does neither, delete it. Improve interactions that already exist—never invent UI features just to showcase an animation.

---

## 1. Forbidden Motion Anti-Patterns & "Moves Cheap" Catalogue

Treat every entry below as an immediate defect unless an explicit domain exception applies (such as continuous loading spinners or accessibility-required timers).

### 1.1 Linear Easing on Interactive UI
- **Law / Pattern Violated:** Slow In, Slow Out (*Entrada e saída suaves*) — **Rule ID:** `motion-linear-ui`
- **Symptom:** Menus, cards, modals, buttons, or tab indicators animated with constant speed (`transition: transform 250ms linear`, Tailwind `ease-linear`, Framer Motion `ease: "linear"`, Flutter `Curves.linear`, React Native `Easing.linear`).
- **Why It Feels Cheap / Broken:** Physical objects accelerate and decelerate; constant velocity slams abruptly into rest, making even fast transitions feel robotic, harsh, and amateur.
- **Exact Fix:** Replace `linear` on all interactive UI with canonical easing curves (`--ease-out: cubic-bezier(0.22, 1, 0.36, 1)` for entrances/settles, `--ease-in-out: cubic-bezier(0.45, 0, 0.55, 1)` for on-screen shifts, `--ease-snappy: cubic-bezier(0.2, 0, 0, 1)` for tactile responses) or real springs (`snappy` `500/35/0.8`, `gentle` `300/30/1.0`, `bouncy` `420/22/0.9`). Reserve `linear` strictly for continuous infinite spinners, marquees, progress bars, or shimmers.

### 1.2 Sluggish UI Timing (`> 300ms` Interaction Budget)
- **Law / Pattern Violated:** Timing `< 300ms` (*Tempo*) & Doherty Threshold (`< 400ms`) — **Rule ID:** `motion-duration-budget`
- **Symptom:** Dropdowns, tab pills, tooltips, drawers, or modals running at `450ms–800ms` (`duration-500`, `duration-700`, `Duration(milliseconds: 600)`, `transition: transform 600ms ease`).
- **Why It Feels Cheap / Broken:** Forces users to wait on UI choreography after they have already decided their next action, crossing the Doherty Threshold and making fast software feel bloated and laggy.
- **Exact Fix:** Lock all standard UI transitions strictly inside **`<= 300ms`**: `--duration-press` (`100ms`) for button press, `--duration-fast` (`150ms`) for tooltips/micro-toggles/exits, `--duration-normal` (`220ms`) for dropdowns/tabs/cards/sheets, and `--duration-emphasis` (`300ms`) as the hard ceiling for celebratory or major spatial shifts. (Only non-animation state timers like `--duration-undo: 6000ms` sit outside this window.)

### 1.3 Uninterruptible Animation Locks
- **Law / Pattern Violated:** Interruptible Motion (*Movimento interrompível*) & Pattern 12
- **Symptom:** Wrapping toggles in JS state locks (`if (isAnimating) return;`), disabling pointer events during routine open/close transitions, or using CSS `@keyframes` that yank elements back to frame 0 when tapped rapidly mid-flight.
- **Why It Feels Cheap / Broken:** Dropped taps feel like broken touchscreens or frozen apps; snapping back to frame 0 breaks physical momentum and destroys trust in responsiveness.
- **Exact Fix:** Never block input while animating. Prefer CSS transitions, WAAPI (`el.getAnimations()` cancellation/reversal from live computed transform), Framer Motion springs (`useMotionValue` + `useSpring`), Flutter `AnimationController.animateWith(SpringSimulation(..., controller.velocity))`, or Reanimated `withSpring`, all of which reverse seamlessly from the current position and velocity.

### 1.4 Layout-Thrashing Animations
- **Law / Pattern Violated:** GPU Compositor Budget (60/120fps) — **Rule ID:** `motion-layout-thrash`
- **Symptom:** Animating `width`, `height`, `top`, `left`, `right`, `bottom`, `margin`, `padding`, or `font-size` in CSS transitions or `@keyframes`, or slapping `transition: all 220ms ease` / Tailwind `transition-all` onto interactive containers.
- **Why It Feels Cheap / Broken:** Every animated frame triggers full browser Layout → Paint → Composite recalculations across sibling nodes, causing visible stutter on mobile CPUs, battery drain, and dropped frames on 120Hz displays.
- **Exact Fix:** Restrict animated properties strictly to compositor-only `transform` (`translate`, `scale`, `rotate`), `opacity`, `clip-path`, and `offset-distance`. Use `transition-property: transform, opacity` (never `transition: all`). For size or position reflows (Expanding Cards, Expanding Buttons, Animated Sorting), use View Transitions (`document.startViewTransition()`), manual **FLIP** (`First, Last, Invert, Play`), Framer Motion `layout` / `layoutId`, or Reanimated `LinearTransition.springify()`.

### 1.5 Over-Animating High-Frequency Power Tools
- **Law / Pattern Violated:** Frequency of Use (*Frequência de uso*) & Doherty Threshold
- **Symptom:** Adding bouncy `250ms–350ms` entrances to `⌘K` command palettes, live search inputs, keyboard-driven list filters, table checkboxes, or actions users trigger dozens of times per minute.
- **Why It Feels Cheap / Broken:** Delight on first use turns into infuriating friction on the fiftieth repetition—power users feel the interface getting in their way.
- **Exact Fix:** Scale duration inversely with frequency: set `--duration-instant` (`0ms`) for `⌘K` palettes, search inputs, and rapid keyboard navigation; `--duration-press` (`100ms`) for repeated toggles and press feedback; reserve `--duration-emphasis` (`300ms`) and `bouncy` springs strictly for rare milestones and **Peak-End** completion moments.

### 1.6 Origin Amnesia
- **Law / Pattern Violated:** Origin Awareness (*Origem do toque*) & Pattern 4 (Expanding Cards)
- **Symptom:** Context menus, dropdown popovers, tooltips, or detail cards popping in from screen center or an arbitrary top-left coordinate disconnected from the button or card the user tapped.
- **Why It Feels Cheap / Broken:** Breaks spatial cause-and-effect; the user's eye loses track of where the new surface came from and where it returns when dismissed.
- **Exact Fix:** Anchor `transform-origin` directly to the trigger edge or computed trigger coordinates (`--origin-x`, `--origin-y`) for menus/popovers, and use shared-element geometry (`document.startViewTransition()`, manual FLIP, Framer `layoutId`, Flutter `Hero` + `MaterialRectArcTween`, SwiftUI `.matchedGeometryEffect`, Compose `SharedTransitionLayout`) so cards expand from and collapse back to their exact source origin.

### 1.7 Uncapped Stagger Cascades
- **Law / Pattern Violated:** Stagger (*Stagger*) & Timing Budget
- **Symptom:** Multiplying index by `60ms–100ms` across a 20–50 item feed or grid (`delay = i * 80ms`), forcing the bottom items to trickle in 1.6–4.0 seconds after load.
- **Why It Feels Cheap / Broken:** Turns a crisp sequential cue into a slow waterfall that delays reading and scrolling on long lists.
- **Exact Fix:** Keep per-item steps tight (`--stagger-step: 35ms`, range `25–45ms`) and **always cap total cascade delay** at **`--stagger-max: 240ms`** (`transition-delay: min(calc(var(--stagger-index, 0) * var(--stagger-step)), var(--stagger-max))`). Items beyond the first ~6–7 visible rows enter together immediately at the cap.

### 1.8 Broken RTL Slide Direction
- **Law / Pattern Violated:** Spatial Continuity & Pattern 9 (Slide Direction) — **Rule ID:** `motion-rtl-slide`
- **Symptom:** Translating copy and layout to Arabic, Hebrew, or Farsi (`dir="rtl"`) while leaving multi-step wizards, carousels, and calendars sliding `Next` from the right and `Back` from the left.
- **Why It Feels Cheap / Broken:** Moving "forward" visually runs backward against the user's reading flow, creating immediate disorientation for RTL users.
- **Exact Fix:** Multiply every horizontal directional slide offset by a runtime direction sign (`--slide-dir: -1` under `[dir="rtl"]` / `:dir(rtl)`, `getComputedStyle(el).direction === 'rtl'`, Flutter `Directionality.of(context) == TextDirection.rtl`, React Native `I18nManager.isRTL`, SwiftUI `@Environment(\.layoutDirection) == .rightToLeft`, Compose `LocalLayoutDirection.current == LayoutDirection.Rtl`).

### 1.9 Pointer-Only Effects Leaking to Touch Devices
- **Law / Pattern Violated:** Patterns 5 (Magnetic Buttons) & 6 (Mouse Spotlight) — **Rule ID:** `motion-pointer-guard`
- **Symptom:** Magnetic CTA pull or dark-section Mouse Spotlight triggered on touch taps (`mousemove`/`pointermove` without pointer check), leaving buttons stuck offset or spotlights frozen over tapped cards on iOS/Android/PWA.
- **Why It Feels Cheap / Broken:** Hover-dependent physics make zero sense without a continuous cursor; sticky offsets look like broken CSS positioning on mobile.
- **Exact Fix:** Gate CSS with `@media (hover: hover) and (pointer: fine)` (and explicitly reset under `@media (hover: none), (pointer: coarse)`), and gate JS/React handlers with `window.matchMedia('(hover: hover) and (pointer: fine)').matches && e.pointerType === 'mouse'`. Restrict Magnetic pull strictly to `--magnetic-max: 6px` on the primary hero CTA, and Mouse Spotlight to one focused dark section.

### 1.10 Undoing to the Bottom of the List
- **Law / Pattern Violated:** Pattern 13 (Animated Undo) & Spatial Continuity
- **Symptom:** Pressing `Undo` after deleting an item appends the restored row to the end of the array (or jumps it instantly without opening space), or replacing confirmation dialogs on **permanent** destructive deletes with a fake undo toast.
- **Why It Feels Cheap / Broken:** Appending to the bottom forces the user to hunt for their restored item; omitting confirmation on irreversible deletes risks permanent data loss.
- **Exact Fix:** Snapshot `{ item, originalIndex }` on reversible delete, collapse the row smoothly (`--duration-normal: 220ms`), display the Undo bar for **`--duration-undo: 6000ms`**, and animate the item back into its **exact `originalIndex`** (`splice(originalIndex, 0, item)` + FLIP/`layout`, Flutter `AnimatedList.insertItem(originalIndex)`). Keep an explicit confirmation dialog for permanent, non-reversible deletions.

### 1.11 Drag-and-Drop Accessibility Trap & Silent Shared-State Moves
- **Law / Pattern Violated:** Pattern 11 (Drag and Drop) & Inclusive Ergonomics
- **Symptom:** Shipping drag-only reordering with zero keyboard or button alternative, snapping items invisibly without live sibling displacement, or silently persisting a drag move that reassigns/notifies other users without asking confirmation.
- **Why It Feels Cheap / Broken:** Completely locks out keyboard, switch-control, and screen-reader users; silent shared-state drops cause embarrassing accidental notifications to teammates or customers.
- **Exact Fix:** Add drag-and-drop only where reordering already has real value. Provide live sibling displacement + subtle elevation during drag, ship a first-class non-drag fallback (`↑`/`↓` buttons, `Space` keyboard grab, Flutter `Semantics(customSemanticsActions)`, RN `accessibilityActions`), and prompt for confirmation before saving any drop that modifies shared state or notifies other people.

### 1.12 Ignoring `prefers-reduced-motion` & Jittery Un-Tabular Number Counters
- **Law / Pattern Violated:** Accessibility Guardrails & Pattern 3 (Number Counter) — **Rule IDs:** `motion-reduced-motion`, `motion-tabular-counter`
- **Symptom:** Full-amplitude slides, bounces, and shared-element zooms still playing when OS Reduced Motion is enabled (or blasting global `* { transition-duration: 0.01ms !important }` that breaks `transitionend` listeners and strips quiet color feedback); AND animated numeric counters wobbling horizontally every tick because proportional digits (`1` vs `8`) have unequal widths.
- **Why It Feels Cheap / Broken:** Unchecked spatial motion triggers vestibular nausea and migraines; horizontal digit jitter makes live totals and timers look unstable and hard to read.
- **Exact Fix:** Implement targeted reduced-motion rules everywhere (`@media (prefers-reduced-motion: reduce)` removing spatial translation/scale while keeping quiet opacity/color cues and final visible states, `<MotionConfig reducedMotion="user">`, Flutter `MediaQuery.disableAnimationsOf(context)`, RN `useReducedMotion()`, SwiftUI `\.accessibilityReduceMotion`, Compose `ANIMATOR_DURATION_SCALE`). Lock every animated or live number with `font-variant-numeric: tabular-nums` (Flutter `FontFeature.tabularFigures()`, RN `fontVariant: ['tabular-nums']`, SwiftUI `.monospacedDigit()`, Compose `fontFeatureSettings = "tnum"`).

### 1.13 Motion for Motion's Sake & Distracting Permanent Loops
- **Law / Pattern Violated:** Core Doctrine ("Fast, Quiet, Physical"), Peak-End Rule & WCAG 2.2.2 (Pause, Stop, Hide)
- **Symptom:** Inventing superfluous pop-out widgets purely to show an animation, floating/bouncing idle CTAs, continuously pulsing badges on static cards, or >5s looping animations without a visible pause/stop control.
- **Why It Feels Cheap / Broken:** Competes relentlessly for peripheral vision, increases cognitive load, drains mobile battery, and violates WCAG 2.2.2.
- **Exact Fix:** Delete every animation that neither explains a state change nor confirms an interaction. Allow continuous loops strictly for active system-busy indicators (spinners, loading skeletons), ensure zero content flashes more than 3 times/second (WCAG 2.3.1), and provide a keyboard-accessible Pause/Stop control for any auto-running motion lasting >5 seconds.

---

## 2. 100-Point Motion Craft Scoring Rubric

Score every interactive screen, flow, or component library across these **6 weighted dimensions (100 points total)**.

### Grade Thresholds
- **90–100 (Flagship Motion Craft):** Ship-ready; tactile, interruptible, 60/120fps, RTL-safe, and fully accessible.
- **85–89 (Pass):** Ship-ready; minor micro-tuning optional.
- **70–84 (Needs Refinement):** Do not ship yet; remediate flagged timing, physics, compositor, or accessibility gaps and re-score.
- **< 70 (Fail):** Strip slow/cheap animations and rebuild using the canonical tokens and platform adapters.

### Hard-Fail Blockers (Automatic Fail Regardless of Numeric Score)
An interface **cannot pass** if ANY blocker below exists:
1. **Reduced-Motion Omission / Seizure Risk:** Animated spatial transitions or loops ship with zero reduced-motion handling (`prefers-reduced-motion` / `disableAnimationsOf` / `useReducedMotion`), OR any element flashes `> 3` times per second (WCAG 2.3.1).
2. **Layout-Thrashing Interactive Animation:** Animating `width`, `height`, `top`, `left`, `margin`, or `padding` on core interactive flows or scrolling lists causing visible jank / `< 30fps` drops.
3. **Input-Blocking Animation Lock:** Rapid taps or clicks are dropped (`isAnimating` guard or blocking overlay) while a routine UI transition is in flight.
4. **Drag-Only Accessibility Trap:** Drag-and-drop reordering lacks a working keyboard/button/assistive fallback, OR silently commits a drop that notifies other users without confirmation.
5. **Sluggish Core Interaction (`> 500ms`):** Standard menus, dropdowns, tabs, or high-frequency tools (`⌘K`, search) animate slower than `500ms`.
6. **Broken RTL or Leaking Touch Effects:** Horizontal slide transitions are inverted in an RTL-enabled app, OR magnetic/spotlight effects fire and stick on mobile touchscreens.

### Detailed 100-Point Breakdown

| Dimension | Weight | Full-Credit Criteria (Target) | Common Deductions |
| :--- | :---: | :--- | :--- |
| **1. Timing & Frequency Discipline** | **20** | All standard UI transitions `<= 300ms` (`100ms` press, `150ms` fast/exit, `220ms` normal, `300ms` max emphasis); Doherty Threshold `< 400ms` feedback; Frequency of Use respected (`⌘K`/search instant `0ms`); stagger capped at `<= 240ms` (`35ms` step) | `-6` transitions `301–500ms` (Hard-Fail if `> 500ms`); `-5` animated `⌘K`/high-frequency tools; `-5` uncapped stagger cascade; `-4` exits slower than entrances |
| **2. Physics & Interruptibility** | **20** | Zero `linear` easing on interactive UI; canonical bezier curves or physics springs (`snappy 500/35/0.8`, `gentle 300/30/1.0`, `bouncy 420/22/0.9`); 100% interruptible mid-flight preserving velocity; organic arcs, subtle follow-through, and damped rubber-banding where relevant | `-7` `linear` easing on interactive UI; `-7` restart snap on rapid re-tap (Hard-Fail if input locked); `-3` robotic straight line where curved arc fits; `-3` excessive cartoonish bounce on utility flows |
| **3. Spatial Continuity & RTL** | **15** | Origin-aware popovers, menus, and expanding cards (`transform-origin` / FLIP / `layoutId` / `Hero`); directional slides match navigation mental model and automatically invert under RTL (`dir="rtl"` / `Directionality` / `I18nManager.isRTL`); Animated Undo restores to exact original slot | `-5` origin amnesia (center pop); `-5` missing RTL direction inversion (Hard-Fail if app ships RTL); `-5` undo appends to bottom instead of original index |
| **4. Pattern Craft & Guardrails** | **15** | Every animation explains a change or confirms an action (zero motion-for-motion's-sake); tactile press `0.97`; single shared sliding tab pill; `tabular-nums` on rolling counters; Magnetic (`<= 6px`, hero CTA only) & Spotlight (1 dark section) strictly fine-pointer guarded; Drag & Drop has live sibling shift + fallback + shared-impact confirmation; permanent delete keeps confirmation | `-5` unguarded pointer effects leaking to touch; `-4` missing `tabular-nums` on animated counters; `-3` decorative idle loops or redundant feature bloat; `-3` missing permanent-delete or shared-move confirmation |
| **5. GPU Compositor Performance** | **15** | Strictly compositor-only properties (`transform`, `opacity`, `clip-path`, `offset-distance`); zero `transition: all` or layout-property animations; sustained 60/120fps across desktop & mobile; scoped `will-change` cleared on settle; `100dvh` safe PWA sheets; UI-thread worklets on RN | `-6` `transition: all` / `transition-all`; `-5` animating `width`/`height`/`top`/`left`/`margin`/`padding` (Hard-Fail if janky); `-4` permanent `will-change` sprawl or JS-thread frame drops on mobile |
| **6. Accessibility & Reduced Motion** | **15** | Targeted `prefers-reduced-motion` / `MotionConfig` / `disableAnimationsOf` / `useReducedMotion` removes spatial travel while preserving final state & quiet opacity/color cues; focus routed cleanly after View Transitions; keyboard/assistive fallback for Drag & Drop; WCAG 2.2.2 pause control for >5s motion; zero >3Hz flashing | `-6` crude global `0.01ms` reset breaking visibility/events or missing fallback on a platform (Hard-Fail if reduced motion omitted completely); `-5` abandoned focus after View Transition; `-4` missing pause control on auto-running >5s motion |
| **TOTAL** | **100** | **Pass threshold: `>= 85` with `0` Hard-Fail blockers** | |

---

## 3. Pre-Ship Motion Diagnostic & Remediation Playbook

Execute this four-step before/after workflow on every animated screen, PR diff, or component library.

### Step 1: Run Baseline Automated Motion Audit (Before Editing)

Run the zero-dependency Python 3 motion auditor first to record your baseline score and pinpoint exact `file:line` violations across Web, PWA, React/Tailwind, Flutter, and React Native:

```bash
# Baseline human-readable Markdown report
python3 scripts/audit_motion.py <path-or-file> --platform auto --format markdown

# Machine-readable JSON report for CI diffs or PR summaries
python3 scripts/audit_motion.py <path-or-file> --platform auto --format json
```

#### Automated Rule ID Reference (`scripts/audit_motion.py`)

| Rule ID | Severity | What It Detects | Canonical Remediation |
| :--- | :---: | :--- | :--- |
| `motion-linear-ui` | WARN / ERROR | `linear` easing (`ease-linear`, `Curves.linear`, `Easing.linear`) on interactive UI (auto-ignores infinite spinners/shimmers/progress/gradients) | Switch to `--ease-out`, `--ease-snappy`, `--ease-in-out`, `--ease-spring`, or physics springs |
| `motion-duration-budget` | WARN / ERROR | Interactive durations `> 300ms` (WARN `301–500ms`, ERROR `> 500ms`; auto-ignores undo/toast/snackbar timers & infinite loops) | Snap to `--duration-press` (`100ms`), `--duration-fast` (`150ms`), `--duration-normal` (`220ms`), or `--duration-emphasis` (`300ms`) |
| `motion-layout-thrash` | WARN / ERROR | `transition: all` / `transition-all` or animating `width`, `height`, `top`, `left`, `right`, `bottom`, `margin`, `padding`, `font-size` | Animate `transform`/`opacity`/`clip-path` only; use FLIP, View Transitions, Framer `layout`, or Reanimated `LinearTransition` |
| `motion-reduced-motion` | WARN / ERROR | Animated code missing `prefers-reduced-motion`, `motion-reduce:`, `MotionConfig`/`useReducedMotion`, `disableAnimationsOf`, or `isReduceMotionEnabled` | Add targeted reduced-motion branch collapsing spatial movement while keeping final state & quiet opacity cues |
| `motion-pointer-guard` | WARN | Web/React pointer-tracking hover effects (`mousemove`/`pointermove`/`magnetic`/`spotlight`) missing `(hover: hover)` / `(pointer: fine)` / `pointerType === 'mouse'` | Wrap CSS in `@media (hover: hover) and (pointer: fine)` and guard JS handlers with `matchMedia` + `pointerType === 'mouse'` |
| `motion-rtl-slide` | INFO / WARN | Horizontal directional slide animations (`slideInRight`/`slide-next`/directional `translateX`) missing RTL direction checks | Multiply horizontal vector by RTL sign (`[dir="rtl"]`, `document.dir`, `Directionality`, `I18nManager.isRTL`) |
| `motion-tabular-counter` | WARN | Animated numeric counters (`number-counter`, `RollingNumber`, `NumberCounter`, `countUp`) missing tabular digit settings | Apply `tabular-nums`, `FontFeature.tabularFigures()`, `fontVariant: ['tabular-nums']`, `.monospacedDigit()`, or `"tnum"` |

> **Intentional Demo Escape Hatch:** Only when documenting an intentional "Before / Cheap" demo snippet (such as inside a playground toggle), exclude specific lines using inline `/* motion-ignore */` / `// motion-ignore` or multi-line ranges `/* motion-ignore-start */ ... /* motion-ignore-end */` (also `//` or `<!-- ... -->`). Never use ignore comments to silence real production defects.

### Step 2: Interactive Feel, Frame-Budget & Edge-Case Audit

Automated scanning catches syntax and guardrail misses; verify physical feel directly in a live build:

1. **Rapid-Tap Interruptibility Test:** Trigger every toggle, drawer, card expansion, and tab switch 3× in 200ms. Motion must reverse seamlessly from its live mid-flight position with zero freezes or snap-to-zero resets.
2. **4× Slowdown Inspection:** Enable 25% animation speed in browser DevTools (or Flutter `timeDilation`) and watch every transition: verify easing deceleration, trigger origin alignment, follow-through timing, and curved arcs.
3. **Frame-Budget Profile:** Record a transition in Chrome DevTools Performance / Flutter DevTools / Reanimated FPS monitor—confirm zero pink Layout/Reflow bars during motion and steady 60/120fps.
4. **Frequency Check:** Open `⌘K` / search / primary filters repeatedly—verify zero laggy entrance animations blocking typing.
5. **RTL Flip Test:** Toggle `dir="rtl"` (or Arabic/Hebrew locale)—verify every horizontal stepper, tab indicator, and carousel reverses cleanly.
6. **Coarse-Pointer Touch Test:** Emulate a mobile touch viewport (`pointer: coarse`, `hover: none`)—verify Magnetic CTAs and Mouse Spotlights stay completely dormant with no stuck transforms.
7. **Reduced-Motion Test:** Toggle OS Reduced Motion ON—verify spatial travel collapses cleanly while content never gets stuck invisible (`opacity: 0`) and focus/selection remains clear.
8. **Undo & Drag Safety Test:** Delete a middle list item and hit `Undo` within `6s`—confirm it re-opens in its exact original index; verify permanent deletes still ask confirmation; reorder via keyboard/buttons without touching the mouse.

### Step 3: Remediate in Strict Priority Order

| Priority | Defect Class | Concrete Fix |
| :--- | :--- | :--- |
| **P0 — Blockers** | Missing reduced motion, layout-thrash jank, input-blocking locks, drag-only a11y dead end, `> 500ms` menus, flashing `> 3Hz` | Wire reduced-motion guards; remove `isAnimating` locks; replace layout-property animations with `transform`/`opacity`/FLIP; add keyboard/button reorder fallback & shared-impact confirmation; cut durations `<= 300ms`. |
| **P1 — Timing & Physics** | `linear` UI easing, `301–500ms` transitions, animated `⌘K`/search, uncapped stagger cascades | Apply canonical easing curves or `snappy`/`gentle`/`bouncy` springs; snap `⌘K`/search to `0ms`; cap stagger at `35ms` step / `240ms` max. |
| **P2 — Continuity & Guardrails** | Origin amnesia, broken RTL slides, leaking touch magnetic/spotlight, undo appending to bottom, jittery non-tabular counters | Anchor `transform-origin` / shared-element IDs; add RTL direction sign; guard magnetic (`<= 6px`) & spotlight with `(hover: hover) and (pointer: fine)`; splice undo back to `originalIndex`; enable `tabular-nums`. |
| **P3 — Craft & Peak-End Polish** | Flat emotionless completion states, missing tactile `0.97` press, stray permanent idle loops, unrouted View Transition focus | Delete decorative loops; add quiet `100ms / 0.97` press feedback; invest restrained `300ms` Peak-End craft on checkout/completion; route focus on `transition.finished`. |

### Step 4: Post-Fix Re-Audit (After) & Ship Sign-Off

Re-run the automated auditor in **strict mode** and compare against your Step 1 baseline:

```bash
python3 scripts/audit_motion.py <path-or-file> --platform auto --strict
```

Confirm every gate before shipping:

- [ ] **Automated Gate Passes:** `python3 scripts/audit_motion.py <target> --strict` exits `0` (score `>= 90` on new components, `>= 85` on refactors, and strictly improved over baseline).
- [ ] **Compositor Clean:** Zero `transition: all`, zero layout-property animations, smooth 60/120fps on mobile and desktop.
- [ ] **Interruptible & Fast:** All interactive transitions `<= 300ms`, high-frequency power tools near-instant (`0–100ms`), rapid re-taps reverse cleanly mid-flight.
- [ ] **Guardrails Verified:** RTL slides invert properly; Magnetic (`<= 6px`) & Spotlight are dormant on coarse touch pointers; rolling numbers use `tabular-nums`; Animated Undo restores to exact original slot (`6s` bar); Drag & Drop has non-drag fallback and shared-impact confirmation.
- [ ] **Accessibility Verified:** OS Reduced Motion tested end-to-end (no trapped `opacity: 0`, focus routed cleanly after View Transitions), zero >3Hz flashing, >5s loops pausable.
- [ ] **Rubric Sign-Off:** Final score **`>= 85 / 100`** with **zero Hard-Fail blockers**.
