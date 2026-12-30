# High-Craft Micro-Interaction Patterns Specification (13 Patterns)

This specification defines the exact trigger, physical choreography, canonical numeric defaults, usage discipline, and accessibility guardrails for the **13 high-craft interactive patterns** of `ui-motion-craft`.

**Core Doctrine ("Fast, Quiet, Physical"):** Improve interactions that *already exist* in the product — never invent a UI feature solely to showcase an animation. Every token referenced below maps 1:1 to [`../assets/motion-tokens.css`](../assets/motion-tokens.css) and [`../assets/motion-tokens.json`](../assets/motion-tokens.json). For the underlying physics laws, see [`01-physics-and-ux-laws.md`](./01-physics-and-ux-laws.md); for framework code recipes, see [`03-platform-adapters.md`](./03-platform-adapters.md).

---

## Quick-Reference Pattern Matrix

| # | Pattern | Primary Law(s) | Default Timing / Physics | Mandatory Guardrail |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Button Press** | Doherty Threshold, Timing | `--scale-press: 0.97`, `--duration-press: 100ms`, `snappy` return | `touch-action: manipulation`; disabled buttons never depress |
| 2 | **Tab Indicator** | Origin Awareness, Slow In/Out | `--duration-normal: 220ms`, `--ease-out` / `snappy` spring | Single shared compositor-only pill (`transform`); never animate `left`/`width` |
| 3 | **Number Counter** | Timing, Secondary Action | `--duration-normal: 220ms`, `--ease-out`, `15–25ms` digit cascade | **Strictly `tabular-nums`** + fixed `1ch` width; roll ONLY on real value change |
| 4 | **Expanding Cards** | Origin Awareness, Follow-Through | `--duration-normal: 220ms`–`300ms` enter (`gentle`), `150ms` exit | FLIP / shared-element from exact trigger origin and back; never stretch text |
| 5 | **Magnetic Buttons** | Slow In/Out, Frequency of Use | `<= 6px` (`--magnetic-max`), `snappy` spring snap-back | **Main hero CTA only**; strictly `@media (hover: hover) and (pointer: fine)` |
| 6 | **Mouse Spotlight** | Secondary Action, Slow In/Out | Opacity `--duration-fast: 150ms` (`--ease-out`), `6–14%` tint | **One focused dark section only**; strictly `@media (hover: hover) and (pointer: fine)` |
| 7 | **Icon Morphing** | Secondary Action, Timing | `--duration-fast: 150ms`–`220ms`, `--ease-in-out` | Matched SVG geometry/strokes; sync `aria-label` / `aria-pressed` |
| 8 | **Expanding Buttons** | Origin Awareness, Stagger | `--duration-normal: 220ms`, `--ease-out`, `30–40ms` label follow-through | Never hide essential mobile labels behind hover-only triggers |
| 9 | **Slide Direction** | Origin Awareness, Timing | `--duration-normal: 220ms`, `--ease-out`, `24–48px` offset | **MANDATORY RTL inversion (`dir="rtl"`)** for Arabic, Hebrew, Persian, Urdu |
| 10 | **Animated Sorting** | Slow In/Out, Timing | FLIP `--duration-normal: 220ms`, `--ease-in-out` / `gentle` spring | Batch DOM reads before writes; cap visible animated rows for 60/120fps |
| 11 | **Drag and Drop** | Rubber Banding, Interruptible | `scale: 1.02`, `1–2deg` tilt, `snappy`/`gentle` sibling displacement | **Mandatory non-drag keyboard/button alternative** + confirmation if move notifies others |
| 12 | **Interruptible Animations** | Interruptible Motion | Transition / WAAPI / Spring (velocity-preserving) | **Zero `isAnimating` locks**; second tap reverses cleanly from live position |
| 13 | **Animated Undo** | Origin Awareness, Peak-End | `220ms` collapse, `--duration-undo: 6000ms` bar, `gentle` restore | Restore into **EXACT original slot**; permanent deletes keep explicit confirmation |

---

## Pattern 1: Button Press

A crisp micro-compression under the finger or cursor confirms contact instantaneously (`< 100ms`), satisfying the Doherty Threshold before any network or state result arrives.

- **Exact Trigger:** `pointerdown` / `:active` (or keyboard `Space`/`Enter` press state) initiates compression; `pointerup`, `pointercancel`, `pointerleave`, or `keyup` triggers spring release.
- **Motion Recipe:**
  1. On press: scale smoothly from `1.0` to `0.97` (`--scale-press`) over `--duration-press` (`100ms`) with `--ease-snappy`.
  2. On release: return to `1.0` over `--duration-fast` (`150ms`) with `--ease-spring` (CSS) or `snappy` spring (`stiffness: 500, damping: 35, mass: 0.8`) in JS/Flutter/RN/SwiftUI.
  3. Keep `transform-origin: center` so buttons compress symmetrically without shifting hit geometry.
- **Numeric Defaults:** `--scale-press: 0.97` (`0.96–0.98` acceptable for tiny/large buttons), `--duration-press: 100ms`, `--ease-snappy` (down), `--ease-spring` / `snappy` spring (up).
- **When to Use vs. Skip:**
  - *Use:* Primary CTAs, icon action buttons, interactive pills, card-level buttons, tactile chips.
  - *Skip:* Disabled controls (`:disabled` / `aria-disabled="true"`), inline prose text links, full-width static containers, and dense spreadsheet cells.
- **Platform & Accessibility Guardrails:**
  - Set `touch-action: manipulation` on Web/PWA to eliminate legacy double-tap zoom delay.
  - Under `prefers-reduced-motion: reduce`, set `--scale-press: 1` and rely on immediate tonal/contrast press feedback.
  - Ensure minimum `44×44px` (`48×48dp` Android) hit target per `ui-ux-polish`.

---

## Pattern 2: Tab Indicator

Instead of switching active borders abruptly on individual tabs, a **single shared pill or underline indicator** glides across the track, preserving spatial continuity and showing where focus traveled.

- **Exact Trigger:** User clicks, taps, or arrow-keys to a different tab, segmented filter, or navigation item.
- **Motion Recipe:**
  1. Render one dedicated `.tab-indicator` element behind (or beneath) the tab buttons inside a shared positioned track.
  2. Measure the active tab's offset and width relative to the track (`offsetLeft` / `getBoundingClientRect()`).
  3. Drive ONLY compositor `transform: translate3d(x, 0, 0) scaleX(widthRatio)` (with `transform-origin: left center` in LTR and `right center` in RTL) — OR use framework shared-element primitives (`motion/react` `layoutId`, Flutter `TabBar` / `AnimatedAlign`, RN Reanimated `useAnimatedStyle` with `withSpring`).
  4. Never animate `left`, `right`, or `width` directly in CSS.
- **Numeric Defaults:** `--duration-normal: 220ms` with `--ease-out` (CSS), or `snappy` spring (`stiffness: 500, damping: 35, mass: 0.8`) for interruptible rapid tab hopping.
- **When to Use vs. Skip:**
  - *Use:* Segmented controls (`Coffee | Bakery | Lunch | Juice`), filter bars, top/bottom view switchers, settings sub-nav.
  - *Skip:* Multi-line wrapping tag clouds where indicators would jump diagonally across wrapped rows, or standalone links that navigate to separate full pages.
- **Platform & Accessibility Guardrails:**
  - Maintain full WAI-ARIA Tabs semantics (`role="tablist"`, `role="tab"`, `aria-selected`, roving `tabindex`, ArrowLeft/ArrowRight navigation).
  - Recalculate indicator transform on container `ResizeObserver` and font load so alignment never drifts.
  - Under `prefers-reduced-motion: reduce`, jump indicator instantaneously (`0ms`).

---

## Pattern 3: Number Counter

Rolling vertical digit reels turn live metric updates (prices, totals, balances, inventory counts, live telemetry) into calm, legible physical motion — **without horizontal layout jitter**.

- **Exact Trigger:** Fires **exclusively when a numeric value genuinely changes** (e.g., adding an item updates `$12,480 → $12,494`). Never fire gratuitous `0 → 12,480` count-ups on static page load or unrelated re-renders.
- **Motion Recipe:**
  1. Apply `font-variant-numeric: tabular-nums` (`.tabular-counter`) and allocate each numeric character a fixed `1ch` clipped vertical slot (`overflow: clip`).
  2. Format numbers consistently (grouping separators `,` / `.` and currency symbols stay static outside digit reels).
  3. Only animate the digits that actually changed; roll ascending increments upward and descending decrements downward using `transform: translate3d(0, calc(var(--digit) * -10%), 0)`.
  4. Apply a micro-cascade of `15–25ms` from least-significant to most-significant digit (still capped strictly under `--duration-emphasis: 300ms` total).
- **Numeric Defaults:** `--duration-normal: 220ms`, `--ease-out`, `15–25ms` per changed digit, fixed `1ch` digit slot width.
- **When to Use vs. Skip:**
  - *Use:* Cart subtotals, live KPIs, financial balances, countdowns, step counters, real-time analytics deltas.
  - *Skip:* Static marketing vanity numbers on initial scroll, phone numbers, dates, order IDs, or rapidly ticking sub-100ms telemetry where rolling would blur readability.
- **Platform & Accessibility Guardrails:**
  - **Mandatory tabular numerals:** CSS `font-variant-numeric: tabular-nums; font-feature-settings: "tnum" 1;`, Flutter `FontFeature.tabularFigures()`, RN `fontVariant: ['tabular-nums']`, SwiftUI `.monospacedDigit()`. (Enforced by `audit_motion.py` rule `motion-tabular-counter`.)
  - Expose a single clean `aria-live="polite"` value (marking the visual 0–9 digit reel stack `aria-hidden="true"`) so screen readers announce `"$12,494"` once instead of reading `"0 1 2 3 4 5 6 7 8 9"`.
  - Under `prefers-reduced-motion: reduce`, update digits instantaneously (`0ms`) while preserving `tabular-nums`.

---

## Pattern 4: Expanding Cards

Clicking a compact summary card expands it smoothly into its full detail view **from its exact origin on screen**, and closing collapses it right back into the exact same slot — eliminating spatial disorientation.

- **Exact Trigger:** Tap/click or keyboard `Enter`/`Space` on a summary card opens detail state; close button, backdrop tap, or `Escape` collapses back to the source card.
- **Motion Recipe (FLIP / Shared Element):**
  1. **First:** Measure the collapsed card's `DOMRect` (`top, left, width, height`).
  2. **Last:** Mount/commit the expanded card geometry (or invoke `document.startViewTransition()` / `motion/react` `layoutId` / Flutter `Hero`).
  3. **Invert:** Compute $\Delta x$, $\Delta y$, $s_x$, $s_y$ and place the expanded card over the source card via `transform: translate3d(dx, dy, 0) scale(sx, sy)` with `transform-origin: top left` (no transition).
  4. **Play:** Animate transform to `none` over `--duration-normal` (`220ms`) to `--duration-emphasis` (`300ms`) using `--ease-out` or `gentle` spring (`stiffness: 300, damping: 30, mass: 1.0`).
  5. **Follow-Through:** Fade/slide newly revealed secondary details (full description, ingredients, CTA bar) in `40ms` (`30–60ms`) after the shell begins settling (`--duration-fast: 150ms`).
  6. **Collapse:** Reverse back to the source card's live rect slightly faster (`--duration-fast: 150ms`–`200ms`).
- **Numeric Defaults:** Enter `220ms–300ms` (`gentle` spring `300/30/1.0` or `--ease-out`), inner follow-through `40ms`, exit `150ms–200ms`.
- **When to Use vs. Skip:**
  - *Use:* Product/menu item detail previews, photo cards, calendar event previews, expandable dashboard widgets.
  - *Skip:* Deep multi-screen workflows with complex URL routing where a clean route transition is simpler, or cards containing heavy embedded iframes/maps that reflow awkwardly during scale.
- **Platform & Accessibility Guardrails:**
  - **Never distort text or corner radii:** Crossfade title/body or counter-scale inner content so typography never squashes horizontally during FLIP scaling.
  - Trap or move focus cleanly into the expanded dialog (`role="dialog"`, `aria-modal="true"`), close on `Escape`, and restore keyboard focus to the originating card on collapse.
  - Under `prefers-reduced-motion: reduce`, open/close immediately (`0ms`) or via a gentle `120ms` opacity crossfade without spatial zoom.

---

## Pattern 5: Magnetic Buttons

A subtle, tactile gravitational pull draws a single focal hero button slightly toward the approaching desktop cursor, signaling affordance and craft without making the target hard to click.

- **Exact Trigger:** Desktop fine pointer (`mouse`) enters the hero CTA's proximity/hit box (`pointermove`); leaving (`pointerleave`) snaps the button softly back to rest.
- **Motion Recipe:**
  1. Compute pointer offset relative to button center: `(dx, dy) = (clientX - centerX, clientY - centerY)`.
  2. Multiply by a gentle damping factor (`0.18–0.25`) and **strictly clamp** both axes to `[-6px, +6px]` (`--magnetic-max: 6px`).
  3. Apply via compositor-only `transform: translate3d(clampedX, clampedY, 0)` inside `requestAnimationFrame` (`--duration-press: 100ms` `--ease-snappy` tracking).
  4. On `pointerleave`, reset `--magnetic-x: 0px; --magnetic-y: 0px` so the button returns with `--duration-normal: 220ms` `--ease-spring` (or `snappy` spring `500/35/0.8`).
  5. Preserve `:active` press scale (`--scale-press: 0.97`) cleanly on top of the magnetic translation.
- **Numeric Defaults:** Max displacement `--magnetic-max: 6px` (hard cap!), damping ratio `0.2`, return `--duration-normal: 220ms` / `--ease-spring`.
- **When to Use vs. Skip:**
  - *Use:* **EXCLUSIVELY on the single main Hero CTA** (maximum 1 per page/hero).
  - *Skip:* Every secondary button, navbar links, dense form submit buttons, icon toolbars, table actions, or any mobile/touch interface.
- **Platform & Accessibility Guardrails:**
  - **MANDATORY Fine-Pointer Guard:** Wrap CSS inside `@media (hover: hover) and (pointer: fine)` AND verify in JS `window.matchMedia('(hover: hover) and (pointer: fine)').matches && e.pointerType === 'mouse'`. (Enforced by `audit_motion.py` rule `motion-pointer-guard`.)
  - Never exceed `6px` — larger pulls feel slippery and actively hurt Fitts's Law target acquisition.
  - Completely disabled under `prefers-reduced-motion: reduce` (`--magnetic-max: 0px`).

---

## Pattern 6: Mouse Spotlight

A soft, brand-tinted radial ambient glow follows the desktop pointer across a focused dark surface, lending subtle physical depth to bento cards or feature tiles without adding visual noise.

- **Exact Trigger:** Desktop fine pointer moves inside a designated dark container (`.mouse-spotlight`), fading the radial glow in on hover and fading it cleanly out on leave.
- **Motion Recipe:**
  1. Gate the entire effect inside `@media (hover: hover) and (pointer: fine)`.
  2. Track pointer position relative to the container (`x = clientX - rect.left`, `y = clientY - rect.top`) via coalesced `requestAnimationFrame`, updating `--spotlight-x` and `--spotlight-y`.
  3. Render the glow on a `pointer-events: none` `::before` pseudo-element using `radial-gradient(260px circle at var(--spotlight-x) var(--spotlight-y), var(--spotlight-color) 0%, transparent 72%)` with calibrated low opacity (`6%–14%`, matching `ui-ux-polish` ambient discipline).
  4. Transition ONLY `opacity` (`0 → 1` and `1 → 0`) over `--duration-fast: 150ms` (`--ease-out`).
- **Numeric Defaults:** Radius `220px–280px` (`260px` default), tint opacity `6%–14%` (e.g., `rgba(77, 163, 255, 0.14)`), opacity fade `--duration-fast: 150ms` (`--ease-out`).
- **When to Use vs. Skip:**
  - *Use:* **One focused dark section only** (e.g., a 3-card feature strip, pricing showcase, or hero bento panel).
  - *Skip:* Light-mode white pages (looks muddy), full-document global cursor followers, dense text/data tables, forms, or touch devices.
- **Platform & Accessibility Guardrails:**
  - **MANDATORY Fine-Pointer Guard:** Strictly `@media (hover: hover) and (pointer: fine)` + `pointerType === 'mouse'` check so taps on mobile/PWA never leave frozen glowing blobs on cards.
  - Disable completely under `prefers-reduced-motion: reduce` and `@media (forced-colors: active)`.
  - Ensure text over the spotlight surface retains WCAG AA contrast (`>= 4.5:1`) with or without the glow active.

---

## Pattern 7: Icon Morphing

Smooth geometric interpolation between paired binary icon states makes state transitions self-explanatory and tactile without flashing disconnected SVGs.

- **Exact Trigger:** User toggles a binary control or completes an inline action:
  - **`Copy ↔ ✓`** (copy to clipboard confirmation; pair with Secondary Action `"Copied"` pill)
  - **`Menu ↔ Close`** (navigation drawer toggle; 3 lines smoothly transform into `×`)
  - **`Play ↔ Pause`** (media transport control)
  - **`Plus ↔ Check`** (`+` adds item and morphs into `✓` saved state)
  - **`Sun ↔ Moon`** (light/dark theme switcher via eclipse mask + ray scale/rotate)
- **Motion Recipe:**
  1. **Prefer transformable SVG primitives (`<line>`, `<rect>`, `<circle>`, `<path>` strokes):**
     - `Menu ↔ Close`: top & bottom lines translate to center and rotate `±45deg`; middle line scales X to `0` + `opacity: 0`.
     - `Copy ↔ ✓`: clipboard fades/scales down (`0.8`) while checkmark draws via `stroke-dashoffset` (`--duration-fast: 150ms` to `--duration-normal: 220ms`, `--ease-in-out`).
     - `Play ↔ Pause`: two matched 4-point `<path>` polygons (left half & right half of triangle morphing cleanly into two vertical bars) OR smooth `clip-path`/SVG `d` interpolation with equal vertex counts.
     - `Plus ↔ Check`: horizontal & vertical bars rotate/reposition or draw checkmark stroke with brief `--scale-emphasis` (`1.2`) pop only if celebratory.
     - `Sun ↔ Moon`: central circle scales slightly while an offset cutout circle slides in to carve the crescent, and outer sun rays rotate `45deg` while scaling to `0`.
  2. Keep total morph duration crisp: `--duration-fast` (`150ms`) to `--duration-normal` (`220ms`) with `--ease-in-out` or `--ease-snappy`.
- **Numeric Defaults:** `--duration-fast: 150ms` (Copy/Plus/Play) to `--duration-normal: 220ms` (Menu/Sun-Moon), `--ease-in-out` or `--ease-snappy`.
- **When to Use vs. Skip:**
  - *Use:* Persistent toggle buttons with clear binary semantics (`Copy ↔ ✓`, `Menu ↔ Close`, `Play ↔ Pause`, `Plus ↔ Check`, `Sun ↔ Moon`).
  - *Skip:* Unrelated icon pairs with mismatched geometry (forcing an arbitrary morph between a calendar and a gear turns into muddy visual soup — use a clean `150ms` crossfade instead).
- **Platform & Accessibility Guardrails:**
  - Update `aria-label` or `aria-pressed` synchronously on toggle (e.g., `"Open menu"` → `"Close menu"`).
  - Mark decorative SVG internals `aria-hidden="true"`.
  - Under `prefers-reduced-motion: reduce`, swap icon geometry immediately (`0ms`) while preserving color and accessible state changes.

---

## Pattern 8: Expanding Buttons

Compact controls reveal descriptive labels or related sub-actions on demand, keeping toolbars calm while eliminating icon-only ambiguity.

- **Exact Trigger:**
  - **Variant A (Inline Toolbar / Action Pill):** Pointer hover or keyboard `:focus-visible` expands an icon button smoothly into a labeled pill (`+` → `+ Add`, `↓` → `↓ Save`), gliding sibling buttons smoothly aside.
  - **Variant B (Primary `+` FAB Speed-Dial):** Clicking/tapping a primary `+` floating action button morphs `+ → ×` and expands `3–5` directly related actions (respecting Hick's Law) out from the FAB's exact origin.
- **Motion Recipe:**
  - **Variant A:** Use FLIP / `motion/react` `layout` (or CSS grid column / `clip-path` + compositor sibling translation — never raw jittery `transition: width` on heavy toolbars!). Expand container over `--duration-normal` (`220ms`, `--ease-out`); fade the text label in with `30–40ms` follow-through (`--duration-fast: 150ms`).
  - **Variant B:** Morph `+ → ×` (`150ms`, `--ease-snappy`); fan out `3–5` action chips from the FAB origin using capped stagger (`--stagger-step: 35ms`, total `<= 140ms`) and `snappy` spring (`500/35/0.8`). Collapse together in `--duration-fast` (`150ms`) on close.
- **Numeric Defaults:** `--duration-normal: 220ms`, `--ease-out`, label follow-through `30–40ms`, FAB stagger `--stagger-step: 35ms` (max `3–5` items).
- **When to Use vs. Skip:**
  - *Use:* Compact secondary toolbars where icons are familiar (`+ Add`, `↓ Save`, `↗ Share`) or mobile primary creation FABs grouping `3–5` sibling creation actions.
  - *Skip:* Primary navigation links that must always display visible labels, or crowded rows where widening pushes buttons onto a second line.
- **Platform & Accessibility Guardrails:**
  - **Touch / Mobile Safety:** On touch devices (`pointer: coarse`), never trap required labels behind hover-only expansion — render labels visibly or trigger Variant B via explicit tap with `aria-expanded`.
  - Support keyboard `:focus-visible` identically to `:hover` for Variant A, and `Escape` dismissal for Variant B.
  - Keep every collapsed icon button `>= 44×44px` (`48×48dp` Android) and include `aria-label` when label text is visually collapsed.

---

## Pattern 9: Slide Direction

Directional sliding communicates mental-model progression across sequential views: moving forward advances along the reading axis, and moving backward rewinds along it.

- **Exact Trigger:** User advances (`Next`, swipe forward, next month, next slide) or retreats (`Back`, swipe backward, previous month, previous slide) in a multi-step form, wizard, onboarding carousel, image gallery, or calendar.
- **Motion Recipe:**
  1. Compute logical direction factor:
     - **LTR (`dir="ltr"`):** `slideDir = +1` → `Next` enters from **right** (`+32px → 0`) while outgoing exits **left** (`0 → -32px`); `Back` enters from **left** (`-32px → 0`) while outgoing exits **right** (`0 → +32px`).
     - **RTL (`dir="rtl"` — Arabic, Hebrew, Persian, Urdu):** `slideDir = -1` → **MUST INVERT!** `Next` enters from **left** (`-32px → 0`) and exits **right** (`0 → +32px`); `Back` enters from **right** (`+32px → 0`) and exits **left** (`0 → -32px`).
  2. Formula: `enterX = (action === 'next' ? 1 : -1) * slideDir * travelPx`.
  3. Animate `transform: translate3d(enterX, 0, 0)` + `opacity: 0 → 1` over `--duration-normal` (`220ms`, `--ease-out`); exit outgoing step over `--duration-fast` (`150ms`, `--ease-out`).
- **Numeric Defaults:** Travel distance `24–48px` (`32px` default for step forms/calendars; `100%` only for gesture-driven full-bleed carousels), `--duration-normal: 220ms` enter / `--duration-fast: 150ms` exit, `--ease-out`.
- **When to Use vs. Skip:**
  - *Use:* Multi-step checkout/onboarding forms, calendar month/week pagination, image galleries, sequential wizards.
  - *Skip:* Unordered peer tabs with no linear progression (use Pattern 2 Tab Indicator + crisp crossfade) or unrelated route jumps.
- **Platform & Accessibility Guardrails:**
  - **MANDATORY RTL Support:** Read `[dir="rtl"]` / `getComputedStyle(el).direction === 'rtl'` on Web (`--slide-dir: -1` in `motion-tokens.css`), `Directionality.of(context) == TextDirection.rtl` in Flutter, `I18nManager.isRTL` in React Native, and `LocalLayoutDirection` in Compose. (Checked by `audit_motion.py` rule `motion-rtl-slide`.)
  - Manage focus cleanly onto the new step heading (`tabindex="-1"`) when advancing form steps.
  - Under `prefers-reduced-motion: reduce`, set `--slide-distance: 0px` and swap steps cleanly with instant transition or `<= 120ms` opacity crossfade.

---

## Pattern 10: Animated Sorting

When a list, menu, or grid is re-sorted (`Price ↑ / ↓`, `Newest`, `Rating`) or filtered, gliding items smoothly into their new slots lets the user track *where* specific items moved instead of visually blinking into a brand-new list.

- **Exact Trigger:** User changes a sort key/order, toggles a filter chip, or receives a live ranking update.
- **Motion Recipe (FLIP — First, Last, Invert, Play):**
  1. **First:** Before updating DOM/list order, snapshot `getBoundingClientRect()` for every visible item keyed by stable ID.
  2. **Last:** Commit the new sorted/filtered order in state/DOM.
  3. **Invert:** Snapshot new rects in a single read pass; for each surviving item with `dx !== 0 || dy !== 0`, immediately apply `transform: translate3d(dx, dy, 0)` with `transition: none`.
  4. **Play:** Force one style flush (`requestAnimationFrame`), then clear transform to `translate3d(0, 0, 0)` over `--duration-normal` (`220ms`, `--ease-in-out` or `gentle` spring `300/30/1.0`).
  5. Newly filtered-in items fade/scale smoothly (`scale(0.96) → 1`, `opacity: 0 → 1`, `--duration-fast: 150ms`); filtered-out items collapse cleanly (`150ms`).
- **Numeric Defaults:** `--duration-normal: 220ms`, `--ease-in-out` (CSS FLIP) or `gentle` spring (`stiffness: 300, damping: 30, mass: 1.0`), filter fade `--duration-fast: 150ms`.
- **When to Use vs. Skip:**
  - *Use:* Product/menu catalogs, priority task lists, leaderboards, filterable card grids, saved playlists.
  - *Skip:* Giant unvirtualized tables (`> 50` visible rows moving simultaneously causes visual chaos and GPU pressure — animate only the visible viewport window or snap cleanly).
- **Platform & Accessibility Guardrails:**
  - Always key list items by stable domain ID (never array index!).
  - Announce sort change politely (`aria-live="polite"`, e.g., `"Sorted by price, low to high"`).
  - Under `prefers-reduced-motion: reduce`, reorder instantaneously (`0ms`) without FLIP glides.

---

## Pattern 11: Drag and Drop

Physical direct manipulation makes manual prioritization effortless — **only where manual reordering already serves a genuine user workflow**.

- **Exact Trigger:** Pointer drag on a handle or draggable item (plus mandatory keyboard/button reorder triggers).
- **Motion Recipe:**
  1. **Lift (Pickup):** Immediately elevate the grabbed item (`scale: 1.02`, subtle tilt `1–2deg` max based on horizontal velocity or gentle pick-up angle, elevated shadow, `z-index` lift) over `--duration-press` (`100ms`, `--ease-snappy`).
  2. **Direct Tracking:** Track pointer `1:1` (`0ms` lag, compositor `transform: translate3d(dx, dy, 0)`).
  3. **Real-Time Sibling Displacement:** As the dragged item crosses another slot's midpoint, displace neighboring siblings immediately in real time via compositor `transform` (`--duration-fast: 150ms` to `--duration-normal: 220ms`, `gentle` or `snappy` spring) so the target drop slot opens visibly ahead of drop.
  4. **Drop Settle:** On release, animate the item smoothly into the exact vacated slot coordinates (`snappy` spring `500/35/0.8`, `scale → 1.0`, `rotate → 0deg`, shadow returns to rest).
- **Numeric Defaults:** Lift `scale: 1.02`, tilt `1–2deg` max, pickup `100ms`, sibling displacement `150–220ms`, drop settle `snappy` spring (`500/35/0.8`).
- **When to Use vs. Skip:**
  - *Use:* Kanban columns, playlist queues, custom dashboard widgets, prioritized checklists — **ONLY where reordering already exists as a core product capability**.
  - *Skip:* Static navigation menus, chronologically fixed logs, or cards where users have no reason to manually reorder items.
- **Platform & Accessibility Guardrails (NON-NEGOTIABLE):**
  - **MANDATORY Non-Drag Alternative:** Every draggable list or board MUST provide accessible keyboard and/or explicit button controls (`Move Up ↑` / `Move Down ↓` buttons, `Space`/`Enter` pick-up + Arrow keys + `Enter` drop + `Escape` cancel, or column selector menu) with `aria-live="assertive"` announcements (`"Moved Croissant to position 2 of 5"`).
  - **Consequential / Shared Move Confirmation:** Before persisting a drag move that **affects, reassigns, or triggers notifications to other users** (e.g., moving a shared ticket to `"Published"`, reassigning an owner, or changing a live customer schedule), prompt for explicit confirmation (or buffer before dispatching external notifications).
  - Under `prefers-reduced-motion: reduce`, remove pickup tilt/scale bounce and displace siblings instantaneously while keeping crisp drop-slot indicators and full keyboard reordering.

---

## Pattern 12: Interruptible Animations

Interruptibility is the defining boundary between amateur scripted animations and native-feeling interactive software. Users must never have to wait for an animation to finish before acting again.

- **Exact Trigger:** A second tap, click, keypress, or opposing gesture arrives while a transition is still mid-flight (e.g., rapidly toggling a drawer, expanding card, tab bar, or accordion).
- **Motion Recipe:**
  1. **Use stateful transitions or physics springs, NEVER blocking keyframe locks:**
     - Web CSS: Use `transition` on `transform` / `opacity` / `clip-path` (`.interruptible`). Changing state mid-flight reverses smoothly from the browser's live interpolated value.
     - Web JS: Use Web Animations API (`anim.reverse()`) or spring engines (`motion/react` `useSpring` / `animate` with spring physics).
     - Flutter / RN / SwiftUI / Compose: Use velocity-preserving springs (`snappy` `500/35/0.8`, `gentle` `300/30/1.0`) that inject the current velocity into the reversed target trajectory so there is zero kink in the motion curve.
  2. **Never lock input:** Never add `if (isAnimating) return;` guards or toggle `pointer-events: none` on the control while moving.
  3. **Cleanly cancel pending timers:** Cancel stale `setTimeout` cleanup callbacks (e.g., DOM unmount timers) whenever a reverse trigger fires so an element never vanishes mid-reopen!
- **Numeric Defaults:** `snappy` (`500/35/0.8`) for toggles/tabs/buttons; `gentle` (`300/30/1.0`) for drawers/cards/sheets; CSS fallback `--duration-normal: 220ms` `--ease-out`.
- **When to Use vs. Skip:**
  - *Use:* **ALWAYS** — every interactive drawer, modal, accordion, tab indicator, toggle, sheet, and expanding card must be interruptible.
  - *Skip:* Never skip on interactive controls. (Only non-interactive passive state indicators have no reversal trigger.)
- **Platform & Accessibility Guardrails:**
  - Ensure rapid double-tapping leaves ARIA attributes (`aria-expanded`, `aria-selected`) and final DOM state 100% deterministic with zero race conditions.
  - Under `prefers-reduced-motion: reduce`, instant `0ms` switches are inherently interruptible.

---

## Pattern 13: Animated Undo

For **reversible** deletions (removing a cart item, archiving an email, deleting a draft, clearing a task), replacing nagging `"Are you sure?"` modals with a smooth collapse + `6s` Undo bar removes friction while protecting users against mistakes — **provided Undo restores the item cleanly to its exact original slot**.

- **Exact Trigger:** User clicks Delete/Remove/Archive on a reversible item → collapses row and opens Undo bar; clicking **Undo** (or pressing `⌘Z`/`Ctrl+Z`) within `6s` reverses the removal into its exact slot.
- **Motion Recipe:**
  1. **Snapshot Origin:** Immediately store `{ item, originalIndex }` before removing from live state.
  2. **Smooth Collapse:** Fade and compress the removed item (`opacity: 1 → 0`, subtle `scale: 0.96` or `translateX`, `--duration-fast: 150ms`), while lower sibling rows glide smoothly upward via FLIP (`--duration-normal: 220ms`, `--ease-out`) to close the gap without abrupt jumps.
  3. **Undo Bar Entrance:** Present an Undo toast/snackbar from bottom origin (`--duration-fast: 150ms`, `--ease-out`) displaying the action (`"Removed Croissant"` + high-contrast **`Undo`** button) with a **`6s` window (`--duration-undo: 6000ms`, within the `5–6s` sweet spot)**. Pause the countdown if the user hovers or focuses the Undo bar!
  4. **Exact-Slot Restoration:** If Undo is triggered, re-insert the item at `originalIndex` (NOT appended to the bottom of the list!), glide lower siblings downward via FLIP (`--duration-normal: 220ms`, `gentle` spring `300/30/1.0`), and fade/expand the restored item right back into its exact original row with a subtle positive flash.
  5. **Deferred Commit:** Dispatch the final server delete only after the `6000ms` window expires (or immediately soft-delete with a server restore endpoint).
- **Numeric Defaults:** Row collapse `--duration-normal: 220ms` (`--ease-out`), Undo window `--duration-undo: 6000ms` (`5–6s`), restore `gentle` spring (`300/30/1.0`) / `--duration-normal: 220ms`.
- **When to Use vs. Skip:**
  - *Use:* **Reversible** removals (basket/cart items, archiving notes/emails, deleting drafts, dismissing notifications, removing list tasks).
  - *Skip (MANDATORY GUARDRAIL):* **Permanent, irreversible, or high-impact deletions** (deleting an account, purging a database, revoking live production API keys, cancelling non-refundable bookings, actions that immediately email/notify external parties) MUST keep an explicit confirmation dialog — never rely solely on a transient Undo bar!
- **Platform & Accessibility Guardrails:**
  - Announce removal and undo availability via `role="status"` / `aria-live="polite"` without stealing active focus destructively; keep the `Undo` button keyboard-accessible (`>= 44×44px`) and pause expiry on focus/hover.
  - **CRITICAL Reduced-Motion Rule:** Under `prefers-reduced-motion: reduce`, remove spatial collapse/FLIP motion (instant remove and instant **exact-slot** re-insertion), but **PRESERVE `--duration-undo: 6000ms` IN FULL** — users with reduced motion still need the entire 6 seconds to undo!
