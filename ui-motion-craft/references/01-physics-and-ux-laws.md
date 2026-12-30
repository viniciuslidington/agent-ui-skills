# Motion Physics & UX-Timing Laws Specification

High-craft interface motion follows one non-negotiable doctrine: **"Fast, Quiet, Physical."** Every animation must do one of two jobs — **explain what changed spatially** or **confirm an interaction**. If a motion does neither, omit it.

All tokens referenced below map 1:1 to [`../assets/motion-tokens.css`](../assets/motion-tokens.css) and [`../assets/motion-tokens.json`](../assets/motion-tokens.json). For concrete UI component implementations of these laws, continue to [`02-micro-interaction-patterns.md`](./02-micro-interaction-patterns.md) and [`03-platform-adapters.md`](./03-platform-adapters.md).

> **Companion Skill Cross-Reference (`ui-ux-polish`):** This specification governs **temporal physics, choreography, and UX timing**. For static visual structure, cognitive layout, and the complete **20-Law UX Playbook**, consult the sister skill `ui-ux-polish` (`references/01-structure-foundation.md`, `references/02-depth-atmosphere.md`, and `references/05-ux-laws-playbook.md`). Structure and hierarchy come first; motion clarifies and elevates what is already well-structured.
>
> **How the 20 UX Laws Split & Bridge Across Both Skills:**
> - **Owned Primarily by `ui-ux-polish` (`references/05-ux-laws-playbook.md` & `01`–`02`):**
>   - *Mental Models & Simplicity:* **Jakob's Law**, **Aesthetic-Usability Effect** (guardrail: never mask broken UX with pretty surfaces), **Occam's Razor**, **Tesler's Law** (absorb complexity in smart defaults).
>   - *Cognitive Load & Scanning:* **Hick's Law**, **Miller's Law** (3–5 chunking), **Visual Hierarchy**, **Progressive Disclosure**, **Von Restorff Effect**, **Recognition Rather Than Recall**.
>   - *Gestalt Spatial Grouping:* **Law of Proximity**, **Law of Similarity**, **Law of Common Region** (plus **Solid Drawing / Tactile Volume** in `02-depth-atmosphere.md`).
>   - *Ergonomics & Forgiving Input:* **Fitts's Law** (`>= 44px`/`48dp` thumb-zone targets), **Postel's Law** (liberal input parsing without mid-typing scolding).
> - **Shared & Motion-Bridging Laws (`ui-ux-polish` structure ↔ `ui-motion-craft` execution):**
>   - **Goal-Gradient Effect (*Efeito Gradiente de Meta*):** `ui-ux-polish` designs seeded checklists and stepped progress bars; `ui-motion-craft` animates smooth progress fills and directional stepper slides (`--slide-dir`, `--duration-normal: 220ms`) that make momentum toward completion tangible.
>   - **Serial Position Effect (*Efeito de Posição Serial*):** `ui-ux-polish` anchors primary destinations first and last in navigation bars and lists; `ui-motion-craft` reinforces those anchors with crisp `snappy` sliding tab indicators and restrained terminal emphasis.
>   - **Closed Feedback Loops (*Ciclos de Feedback Fechados*):** `ui-ux-polish` enforces full 6-state UI coverage (`idle → active/press → pending → success/undo → error → empty`); `ui-motion-craft` drives the live `press → pending → success/undo` loop (`100ms` tactile press dip, `< 400ms` Doherty handoff, `Copy → ✓` secondary action, and exact-slot `6000ms` Animated Undo).
>   - **Recognition Rather Than Recall (*Reconhecimento em vez de Recordação*):** `ui-ux-polish` keeps labels, recents, and active filters visible; `ui-motion-craft` preserves spatial memory across state transitions via **Origin Awareness** (`transform-origin` / `Hero` / `FLIP` so users see where an element came from) and **Icon Morphing** instead of disorienting hard cuts.
>   - **Doherty Threshold (`< 400ms`) & Peak-End Rule:** Shared end-to-end — static skeleton shells and optimistic UI pair with immediate `< 100ms` press feedback and `250–300ms` completion peaks.

---

## Canonical Motion Token Contract

Use these exact tokens across CSS, JSON, React, Flutter, React Native, SwiftUI, and Jetpack Compose so every screen shares one physical feel.

### Durations

| Token | Value | Budget Tier | Intended Role |
| :--- | :--- | :--- | :--- |
| `--duration-instant` | `0ms` | Ultra-high frequency | Command palettes (`⌘K`), keyboard navigation, typing filters, reduced-motion snaps |
| `--duration-press` | `100ms` | Tactile confirmation | Button press dip (`scale: 0.97`) and immediate touch/pointer feedback |
| `--duration-fast` | `150ms` | Micro state & exits | Tooltips, icon toggles/morphs, spotlight fades, and brisk exit transitions |
| `--duration-normal` | `220ms` | Standard spatial | Dropdowns, sliding tab pills, bottom sheets, expanding cards, FLIP sorting |
| `--duration-emphasis` | `300ms` | Standard UI ceiling | Maximum standard transition budget; celebratory checkmarks, major spatial transitions |
| `--duration-undo` | `6000ms` | Functional timer | Reversible delete Undo bar window (NOT an animation duration; preserved under reduced motion) |

### Easings (Never `linear` for Interactive UI)

| Token | Curve | Role |
| :--- | :--- | :--- |
| `--ease-out` | `cubic-bezier(0.22, 1, 0.36, 1)` | Entering & settling — rapid departure, calm friction-like deceleration |
| `--ease-in-out` | `cubic-bezier(0.45, 0, 0.55, 1)` | Morphing & repositioning elements already visible on screen |
| `--ease-spring` | `cubic-bezier(0.34, 1.56, 0.64, 1)` | CSS tactile overshoot approximation; prefer true physics springs in JS/Native |
| `--ease-overshoot` | `cubic-bezier(0.175, 0.885, 0.32, 1.275)` | Exaggerated emphasis and celebratory Peak-End confirmation peaks |
| `--ease-snappy` | `cubic-bezier(0.2, 0, 0, 1)` | Crisp high-frequency UI responses with immediate impulse and zero wobble |

### Spring Physics Presets

Whenever the runtime supports spring solvers (`motion/react`, Flutter `SpringDescription`, React Native Reanimated `withSpring`, SwiftUI `.spring`, Jetpack Compose `spring`), prefer real velocity-preserving springs over fixed-duration beziers:

| Preset | `stiffness` | `damping` | `mass` | Damping Ratio ($\zeta$) | Primary Usage |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `snappy` | `500` | `35` | `0.8` | `0.875` (crisp) | Button press release, sliding tab indicator, interruptible toggles, drop settle |
| `gentle` | `300` | `30` | `1.0` | `0.866` (composed) | Expanding cards, FLIP sorting, bottom sheets, exact-slot Animated Undo |
| `bouncy` | `420` | `22` | `0.9` | `0.566` (lively) | Rubber-banding boundary recovery, Peak-End celebration checkmark, exaggeration |

### Choreography & Spatial Constants

| Token | Value | Constraint |
| :--- | :--- | :--- |
| `--stagger-step` | `35ms` | Per-item sibling entrance delay (`25–45ms` valid range) |
| `--stagger-max` | `240ms` | Hard cap on cumulative stagger delay (`min(index * 35ms, 240ms)`) |
| `--scale-press` | `0.97` | Active tactile button compression (3% dip) |
| `--scale-emphasis` | `1.2` | Exaggeration peak scale for high-value feedback states |
| `--magnetic-max` | `6px` | Hard ceiling for desktop fine-pointer magnetic CTA displacement |

---

## The Motion Physics & UX-Timing Laws (Laws 1–15)

Each law below includes both its English and Brazilian Portuguese name so design briefs, prompts, and code reviews map deterministically to the same engineering rules.

---

### 1. Exaggeration (*Exagero*)

**Principle:** Important state confirmations must read unmistakably at a glance. A quiet, flat color-only swap on a decisive user action (liking an item, saving a bookmark, completing checkout) often goes unnoticed in peripheral vision. Briefly exaggerating scale (`--scale-emphasis: 1.2`) alongside semantic color and iconography gives the feedback physical weight.

- **Canonical Recipe:** Scale `1.0 → 1.2 → 1.0` over `--duration-emphasis` (`300ms`) with `--ease-overshoot` (or `bouncy` spring `420 / 22 / 0.9`), paired with semantic color (`--status-positive` / `--accent-primary`) and crisp icon fill or stroke change.
- **Cross-Platform Notes:** Always composite with `transform: scale()` (never animate `font-size` or icon `width`/`height`). Pair with WCAG-compliant icon/label change so color is never the sole indicator.
- **Do:** Reserve `1.2x` exaggeration for high-signal feedback (favorite heart, bookmark saved, order-complete checkmark, milestone badge).
- **Don't:** Bounce every checkbox, navigation link, or table row. When everything exaggerates, nothing feels important.

---

### 2. Origin Awareness (*Origem do toque*)

**Principle:** Elements should never materialize from nowhere or randomly zoom out of the exact center of the viewport. Modals, dropdown menus, context popovers, tooltips, and expanding detail cards must emerge directly from the **trigger element's exact bounding rect / `transform-origin`** and collapse back into that same origin on dismiss.

```text
Trigger Button [ • ]  <── transform-origin pinned to trigger edge/center
       │
       ▼  grows smoothly along anchor vector (scale 0.94 → 1.0 + opacity 0 → 1)
┌──────────────────────┐
│ Contextual Menu      │
└──────────────────────┘
```

- **Canonical Recipe:** Compute trigger geometry (`getBoundingClientRect()` on Web, `anchor` positioning, Flutter `Hero` / `RectTween`, SwiftUI `matchedGeometryEffect`), assign `--origin-x` / `--origin-y` to the floating surface, and animate from `scale(0.94)` + `opacity: 0` over `--duration-normal` (`220ms`, `--ease-out`); exit back toward the exact same origin in `--duration-fast` (`150ms`).
- **Do:** Anchor dropdowns to the clicked button edge, popovers to the tapped badge, and expanded cards to their grid tile.
- **Don't:** Slide a desktop dropdown from the bottom of the window or fade a card's detail modal out of dead-center screen space while the source card sits in the top-left corner.

---

### 3. Stagger (*Stagger*)

**Principle:** When multiple sibling elements enter a viewport (menu items, card grids, notification lists, speed-dial actions), revealing them sequentially creates directional scan flow instead of a flat, jarring wall of UI. However, **uncapped stagger is a classic latency bug**: 25 rows × 60ms = 1.5 seconds of dead waiting.

- **Canonical Recipe:** Delay each visible sibling by `25–45ms` (canonical `--stagger-step: 35ms`), **strictly capped** at `--stagger-max: 240ms`:
  - Fixed-cap formula: `delay = min(index * 35ms, 240ms)` (implemented cleanly in `.stagger-item`).
  - Adaptive formula for dense grids: `step = min(35ms, 240ms / visibleCount)`.
- **Cross-Platform Notes:** Only stagger items currently inside the visible viewport; scrolled-off items revealed later should animate cleanly on demand or appear immediately.
- **Do:** Use subtle `8–12px` `translateY` + `opacity` with `--duration-normal` (`220ms`) and `--ease-out`.
- **Don't:** Stagger exits symmetrically (exits should collapse together in `--duration-fast: 150ms`) or exceed `240ms` total cascade delay.

---

### 4. Squash and Stretch (*Comprimir e esticar*)

**Principle:** Real physical materials deform slightly under impact and acceleration while **preserving perceived volume** ($s_x \cdot s_y \approx 1$). In UI craft, subtle squash-and-stretch makes switches, toggle thumbs, pill indicators, and drop landings feel elastic and alive rather than stiff wireframe rectangles.

- **Canonical Recipe:** Keep deformation subtle (`4%–8%` amplitude) and fast (`100–220ms`):
  - *Tactile impact / drop landing:* brief `scaleX(1.05) scaleY(0.95)` settling back to `scale(1, 1)` via `snappy` (`500 / 35 / 0.8`) or `bouncy` (`420 / 22 / 0.9`) spring.
  - *Switch thumb travel:* thumb stretches horizontally (`scaleX(1.12) scaleY(0.92)` or elongated capsule during mid-travel) while crossing the track, then snaps back to a crisp circle on arrival.
- **Do:** Apply to organic interactive affordances (switches, toggles, floating action buttons, drag drop settle).
- **Don't:** Apply squash-and-stretch to containers holding text paragraphs or dense tables — distorting typography looks broken and harms readability.

---

### 5. Rubber Banding (*Efeito elástico*)

**Principle:** When a user scrolls or drags past the edge of a list, carousel, bottom sheet, or pull-to-refresh container, stopping abruptly against a rigid invisible wall feels unresponsive. Rubber banding applies **progressive damped resistance** past the boundary and returns smoothly with a spring snap-back upon release.

- **Canonical Recipe:** Map raw overscroll displacement $d$ to visual offset using an asymptotic damping curve (classic iOS formula):
  $$y_{\text{visual}} = \frac{d \cdot c \cdot D}{d \cdot c + D} \quad (c \approx 0.55,\; D = \text{container dimension})$$
  On release, animate back to boundary `0` using `bouncy` (`420 / 22 / 0.9`) for playful carousels or `gentle` (`300 / 30 / 1.0`) for sheets and drawers.
- **Cross-Platform Notes:** On iOS/Flutter (`BouncingScrollPhysics`), leverage native platform physics where appropriate; on Web/PWA, respect native scroll momentum (`overscroll-behavior`) for standard scroll containers and reserve custom rubber-banding for gesture-driven sheets, carousels, and sliders.
- **Don't:** Let dragged sheets travel off-screen linearly past their anchor or fight the OS's native pull-to-refresh gesture without setting `touch-action` intentionally.

---

### 6. Doherty Threshold (*Limiar de Doherty*)

**Principle:** Productivity and perceived speed soar when computer response stays strictly under **`400ms`**. Beyond `400ms` without visual acknowledgment, users break cognitive flow, suspect the tap failed, and double-click.

- **Canonical Recipe:**
  - `0–100ms`: Immediate tactile press feedback (`--duration-press: 100ms`, `--scale-press: 0.97`) + optimistic state toggle.
  - `100–300ms`: Visual transition completes (`--duration-fast` / `--duration-normal` / `--duration-emphasis`).
  - `> 300ms` network/compute work: Reveal structured skeleton placeholders or inline pending progress well before the `400ms` mark — never leave a frozen button or blank screen for 2 seconds.
- **Cross-Platform Notes:** Combine with `ui-ux-polish` skeleton ergonomics and optimistic mutation patterns; always provide clean rollback feedback if an optimistic write fails.
- **Do:** Acknowledge every tap within `<= 100ms` visually even when backend confirmation takes `800ms`.
- **Don't:** Wait for a network round-trip before depressing a toggle, opening a detail shell, or showing item removal feedback.

---

### 7. Anticipation (*Antecipação*)

**Principle:** In physics, objects gather energy slightly opposite their travel direction before launching forward (a brief wind-up). A micro-recoil of `2–4px` lasting `40–60ms` before directional launches (sending a message, launching a paper plane, throwing an item into a cart, committing a swipe action) guides the user's eye along the upcoming trajectory.

- **Canonical Recipe:** `0 → -3px` over `40–60ms` (`--anticipation-duration: 50ms`, `--ease-in-out`), immediately transitioning into the primary forward trajectory (`--duration-normal: 220ms`, `--ease-out`). Total combined duration MUST stay `<= 300ms` (`--duration-emphasis`).
- **Do:** Use sparingly for expressive directional actions (send, archive launch, add-to-cart toss, pull-to-release trigger).
- **Don't:** Add recoil to high-frequency buttons, dropdowns, or navigation links — there, backward movement feels like input lag.

---

### 8. Slow In, Slow Out (*Entrada e saída suaves*)

**Principle:** Nothing with physical mass starts or stops instantaneously at constant velocity. **Linear easing (`linear`) feels robotic, cheap, and abrupt** on interactive UI transitions because velocity jumps discontinuously from `0` to `v` and back to `0`.

```text
Velocity
  ▲   --ease-out (Fast departure, smooth settle)
  │ ╭──╮
  │ │   ╰───╮
  │ │        ╰──────╮
  └─┴──────────────────► Time (150ms–220ms)

  ▲   linear (Robotic — FORBIDDEN for UI transitions)
  │ ┌────────────────┐
  │ │                │
  └─┴────────────────┴──► Time
```

- **Canonical Recipe:**
  - **Entering / settling onto screen:** `--ease-out` (`cubic-bezier(0.22, 1, 0.36, 1)`) — fast initial reaction signals responsiveness immediately, then settles softly.
  - **Moving / morphing already on screen:** `--ease-in-out` (`cubic-bezier(0.45, 0, 0.55, 1)`) — balanced acceleration and deceleration.
  - **High-frequency crisp responses:** `--ease-snappy` (`cubic-bezier(0.2, 0, 0, 1)`).
  - **Strict `linear` exceptions ONLY:** Continuous infinite loaders/spinners, video/audio scrubbers, deterministic progress bars tracking exact percentage, and 1:1 direct-manipulation pointer dragging.
- **Audit Guardrail:** Automated checks (`motion-linear-ui`) flag `linear` on interactive transitions across CSS, Tailwind, Framer Motion, Flutter, and React Native.

---

### 9. Follow-Through (*Continuidade*)

**Principle:** Composite objects do not freeze as rigid monolithic blocks; secondary parts carry slight residual inertia and settle `30–60ms` after the parent body comes to rest. Applying subtle follow-through to inner elements (card labels, action buttons, metadata badges, expanded descriptions) makes expanding cards, sheets, and panels feel genuinely crafted.

- **Canonical Recipe:** Parent container transitions over `--duration-normal` (`220ms`, `--ease-out` or `gentle` spring); inner secondary group enters with `--follow-through-delay` (`40ms`, valid range `30–60ms`) and minimal spatial drift (`6–8px` `translateY` + `opacity` over `--duration-fast: 150ms`).
- **Do:** Keep total visual completion crisp (`<= 300ms` perceived settle) and never block interaction on the inner button while it finishes settling.
- **Don't:** Delay primary focusable controls by `200ms+` after a modal opens — the user should be able to tap immediately.

---

### 10. Arcs (*Arcos*)

**Principle:** Objects traveling across two axes simultaneously in the physical world (throwing an item into a basket, moving a card diagonally to a corner badge, expanding a thumbnail from a grid corner into a header) follow **curved arcs**, never rigid straight diagonal lines.

```text
Item Card [🥐] ───╮
                   ╲  Natural quadratic / offset arc
                    ╰─► Cart Badge (3)
```

- **Canonical Recipe:**
  - **Web (Dual-Axis Easing Technique):** Animate X on `--ease-out` and Y on `--ease-in-out` (or subtle vertical lift + drop) on nested compositor wrappers (`translateX` outer, `translateY` inner), OR use CSS `offset-path: path("M ... Q ... ...")` with compositor-accelerated `offset-distance`.
  - **Flutter:** Use built-in `MaterialRectArcTween` inside `Hero(createRectTween: ...)`.
  - **Duration:** `--duration-normal` (`220ms`) to `--duration-emphasis` (`300ms`).
- **Do:** Use arcs for diagonal spatial transfers across a viewport (add-to-cart fly, thumbnail-to-hero shared element, floating chip docking).
- **Don't:** Curve strictly 1D horizontal/vertical motions (tabs, drawers, vertical list reorders must move cleanly along their single track).

---

### 11. Timing (*Tempo `< 300ms`*)

**Principle:** Duration defines perceived weight and responsiveness. Too slow (`> 300ms`), and the interface feels wading through syrup; too fast on large spatial shifts, and the user loses context. Standard interactive UI transitions must stay strictly between **`100ms` and `300ms`**, with `200–220ms` as the workhorse sweet spot for menus, dropdowns, tabs, and cards.

- **Canonical Recipe & Asymmetry Rule:**
  - **Button press:** `--duration-press` (`100ms`).
  - **Tooltips, toggles, icon morphs, exits:** `--duration-fast` (`150ms`).
  - **Dropdowns, tabs, sheets, cards, FLIP sort:** `--duration-normal` (`220ms`).
  - **Hard standard ceiling (celebrations, large shared elements):** `--duration-emphasis` (`300ms`).
  - **Exits beat Entrances (`20–30%` faster):** Opening a popover takes `220ms` so the eye can absorb new information; closing it takes `150ms` so dismissed chrome leaves the user's path immediately.
- **Audit Guardrail:** Interactive transitions at `301–500ms` emit a warning (`motion-duration-budget`), and `> 500ms` fail audit unless explicitly exempt (such as the `--duration-undo: 6000ms` functional timer or continuous ambient loaders).

---

### 12. Interruptible Motion (*Movimento interrompível*)

**Principle:** Humans change their minds mid-gesture. If a user taps a drawer open and immediately taps again at 40% progress, the drawer must **reverse smoothly from its exact current position and velocity** — never snap back to `0%`, never finish opening before reversing, and never swallow the second tap behind an `isAnimating` lock.

- **Canonical Recipe:**
  - **Web CSS:** Prefer CSS `transition` over `@keyframes` for two-state interactive UI; browsers automatically reverse mid-flight transitions from the live interpolated value.
  - **Web JS:** Prefer Web Animations API (`animation.reverse()` / `commitStyles()`) or spring solvers (`motion/react` `useSpring`).
  - **Native / Mobile:** Use physics-driven springs (`snappy` `500/35/0.8`, `gentle` `300/30/1.0`) via Flutter `AnimationController.animateWith(SpringSimulation(...))`, RN Reanimated `withSpring`, SwiftUI `.spring`, or Compose `Animatable.animateTo` — springs inherit live velocity automatically on interruption.
- **Hard Rule:** Never set `pointer-events: none` on a toggle trigger or guard handlers with `if (isAnimating) return;`.

---

### 13. Secondary Action (*Ação secundária*)

**Principle:** A subtle, lightweight supporting motion reinforces the primary action without competing for attention. Primary action tells you *what happened*; secondary action confirms *the outcome* cleanly in context.

- **Canonical Recipe:** Example — clicking **Copy**:
  1. **Primary action:** Button depresses (`--scale-press: 0.97`, `100ms`) and icon morphs `Copy → ✓` (`--duration-fast: 150ms`, `--ease-in-out`).
  2. **Secondary action:** A compact floating `"Copied"` pill drifts subtly upward (`6–8px`) and fades in (`--duration-fast: 150ms`, `--ease-out`), holding briefly (`1200–1600ms`) before fading out cleanly.
- **Do:** Keep secondary actions compact, non-blocking (`pointer-events: none` on floating confirmation pills), and aligned with semantic screen-reader live announcements (`aria-live="polite"`).
- **Don't:** Let secondary flourishes shift surrounding layout, cover nearby controls, or outlast the user's next interaction.

---

### 14. Frequency of Use (*Frequência de uso*)

**Principle:** The novelty of an animation decays inversely with repetition. An expressive `280ms` flourish feels delightful on a once-a-week checkout completion and infuriating on a `⌘K` command palette opened 80 times a day. **Scale duration inversely with interaction frequency.**

| Usage Frequency | Representative Interactions | Target Duration | Token / Physics |
| :--- | :--- | :--- | :--- |
| **Ultra-High** (dozens–hundreds/hour) | `⌘K` command palette, search typing, live autocomplete, keyboard list navigation, frequent filter toggles | `0ms – 100ms` | `--duration-instant` (`0ms`) or `--duration-press` (`100ms`) + `--ease-snappy` |
| **High** (repeated per flow) | Button presses, tooltips, icon toggles (`Copy → ✓`), hover reveals, dismiss exits | `100ms – 150ms` | `--duration-press` (`100ms`) / `--duration-fast` (`150ms`) + `snappy` spring |
| **Medium** (deliberate context shifts) | Dropdown menus, sliding tab indicators, expanding cards, bottom sheets, FLIP sorting, step slides | `180ms – 220ms` | `--duration-normal` (`220ms`) + `--ease-out` / `gentle` spring |
| **Low / Milestone** (rare peaks) | Order confirmation checkmark, onboarding reveal, milestone completion, first-run delight | `250ms – 300ms` | `--duration-emphasis` (`300ms`) + `--ease-overshoot` / `bouncy` spring |

- **Hard Rule:** Power-user command palettes (`⌘K`), keyboard focus moves, and live search results should open at `0ms` (`--duration-instant`) or `<= 80ms` fade — zero slide-in ceremony.

---

### 15. Peak-End Rule (*Regra do pico e fim*)

**Principle:** Cognitive psychology (Kahneman) shows people remember an interaction primarily by its **emotional peak** and its **final completion state**, not the sum of routine transitions. Spend your motion craft budget strategically: keep routine utility clicks fast and quiet (`100–150ms`), and craft a memorable, crisp resolution at the moment of value delivery.

- **Canonical Recipe:** Order confirmed / payment succeeded / upload completed:
  1. Primary confirmation circle scales cleanly (`0.9 → 1.0`, `--duration-normal: 220ms`, `--ease-out`).
  2. Checkmark SVG stroke draws smoothly (`stroke-dashoffset` over `--duration-emphasis: 300ms`, `--ease-out`) followed by a crisp micro-exaggeration settle (`--scale-emphasis: 1.2` peak on icon badge or `bouncy` spring `420/22/0.9`).
  3. Supporting confirmation summary settles with subtle `40ms` follow-through.
- **Do:** Pair visual completion craft with clear next-step affordances and non-jarring reduced-motion parity (static crisp green checkmark + clear confirmation copy).
- **Don't:** Launch loud infinite confetti loops over error-prone workflows or delay navigation buttons while a long celebration plays.

---

## 60/120fps Compositor Performance Budget

Modern phones and laptops run at **60Hz (`16.67ms/frame`)** and **120Hz ProMotion / LTPO (`8.33ms/frame`)**. To hit zero dropped frames across mobile PWAs, React, Flutter, and React Native, animations must stay off the layout engine and inside the GPU compositor thread.

### Compositor-Safe vs. Layout-Thrashing Properties

| Category | CSS / Layout Properties | Pipeline Stage Triggered | Verdict |
| :--- | :--- | :--- | :--- |
| **Compositor-Only (Safe)** | `transform` (`translate3d`, `scale`, `rotate`), `opacity`, `clip-path` (simple polygons/insets) | Composite only (GPU) | **ALWAYS USE** — sustains 60/120fps |
| **Paint-Heavy (Use Sparingly)** | `color`, `background-color`, `box-shadow`, `border-color`, `filter`, `backdrop-filter` | Paint + Composite | Only on small bounded surfaces; prefer animating an opacity-layered pseudo-element instead of transitioning `box-shadow` directly |
| **Layout-Thrashing (Forbidden)** | `width`, `height`, `top`, `left`, `right`, `bottom`, `margin`, `padding`, `border-width`, `font-size`, `flex-basis`, **`transition: all`** | Layout → Paint → Composite (CPU bottleneck) | **FORBIDDEN** — replace with `transform` / FLIP (`First, Last, Invert, Play`) |

### Frame-Budget Engineering Discipline

1. **Batch DOM Reads Before Writes:** In FLIP animations (`Expanding Cards`, `Animated Sorting`, `Animated Undo`), read all `getBoundingClientRect()` coordinates in one loop *before* mutating any `style.transform`. Interleaving reads and writes forces synchronous reflows ("layout thrashing").
2. **Surgical `will-change` Only:** Never put `will-change: transform` globally or on dozens of static cards (it exhausts GPU VRAM on mobile browsers). Apply `will-change: transform` only immediately before a drag/gesture begins and remove it on `transitionend` / drop.
3. **Coalesce High-Frequency Pointer Events:** For `Magnetic Buttons` and `Mouse Spotlight`, capture pointer coordinates and write CSS custom properties (`--magnetic-x`, `--spotlight-x`) at most once per `requestAnimationFrame`.
4. **Never Animate `transition: all`:** Explicitly enumerate properties (e.g., `transition: transform var(--duration-normal) var(--ease-out), opacity var(--duration-fast) var(--ease-out)`).

---

## `prefers-reduced-motion` Accessibility Matrix

Roughly 35%+ of adults over 40 experience vestibular sensitivity; large translations, zooming, bouncing springs, and parallax can trigger nausea, migraines, or disorientation. **Reduced motion does NOT mean removing all feedback — it means removing vestibular motion while keeping instant, crystal-clear state communication.**

### Platform Detection APIs

| Platform | Detection API | Enforcement Pattern |
| :--- | :--- | :--- |
| **Web CSS** | `@media (prefers-reduced-motion: reduce)` | Zero out spatial durations, scales (`1`), stagger (`0ms`), slide distance (`0px`), and magnetic pull (`0px`); preserve `--duration-undo: 6000ms` |
| **Web JS / PWA** | `window.matchMedia('(prefers-reduced-motion: reduce)')` | Listen to `change` event; bypass FLIP travel, spotlight tracking, and spring loops |
| **React (`motion/react`)** | `<MotionConfig reducedMotion="user">` + `useReducedMotion()` | Automatically strips transform/layout motion while preserving opacity & state transitions |
| **Flutter** | `MediaQuery.disableAnimationsOf(context)` | Swap `Duration.zero` or instant opacity fade; disable `Hero` flight arcs and bounce springs |
| **React Native / Expo** | `useReducedMotion()` (Reanimated) / `AccessibilityInfo.isReduceMotionEnabled()` | Replace `withSpring` / `withTiming` displacement with direct assignment or `120ms` opacity fade |
| **SwiftUI / Compose** | `@Environment(\.accessibilityReduceMotion)` / `ANIMATOR_DURATION_SCALE` | Wrap animations in reduced-motion check; prefer `.opacity` crossfade or instant state update |

### Pattern-by-Pattern Reduced-Motion Substitution Matrix

| Motion Category | Standard Experience | Reduced-Motion Behavior (`prefers-reduced-motion: reduce`) |
| :--- | :--- | :--- |
| **Button Press** | `scale(0.97)` over `100ms` + spring return | `scale(1)` (no shrink); preserve immediate background/border contrast change |
| **Sliding Tab Indicator** | Glides horizontally (`220ms`, `snappy` spring) | Snaps immediately (`0ms`) to active tab; keep crisp active fill & `aria-selected` |
| **Rolling Number Counter** | Vertical digit reel (`220ms`, `tabular-nums`) | Instant value update (`0ms`) while retaining `tabular-nums` alignment & `aria-live="polite"` |
| **Expanding Cards / Popovers** | Origin-aware scale/FLIP expansion (`220ms`) | Instant reveal (`0ms`) or subtle `<= 120ms` opacity crossfade with `transform: none` |
| **Magnetic Buttons & Mouse Spotlight** | Pointer-tracked pull (`<= 6px`) & radial glow | **Completely disabled** (`--magnetic-max: 0px`, spotlight layer hidden) |
| **Icon Morphing** | Smooth SVG path interpolation (`150–220ms`) | Instant crisp icon swap (`0ms`) + immediate semantic color & `aria-label` update |
| **Directional Slide (`Next`/`Back`)** | Horizontal slide (`±32px`, RTL-aware, `220ms`) | Zero horizontal translation (`--slide-distance: 0px`); instant swap or subtle `120ms` opacity fade |
| **Animated Sorting / Drag & Drop** | FLIP sibling glide (`220ms`), lift & subtle tilt | Instant deterministic reorder (`0ms`), crisp border/elevation highlight, full keyboard controls preserved |
| **Staggered Lists** | Sequential `35ms` cascade (capped `240ms`) | Zero stagger (`--stagger-step: 0ms`, `--stagger-max: 0ms`); entire list appears cleanly together |
| **Peak-End Celebration** | Animated checkmark draw + `1.2x` bounce | Immediate static crisp checkmark icon + semantic positive color & text confirmation |
| **Animated Undo** | Smooth row collapse + FLIP restore into exact slot | Instant removal & instant restoration **into the exact original slot**; **KEEP `--duration-undo: 6000ms` FULL 6-SECOND TIMER UNCHANGED!** |
