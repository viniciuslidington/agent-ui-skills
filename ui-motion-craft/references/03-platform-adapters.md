# Cross-Platform Motion Adapters (Web CSS/WAAPI, React, PWA, Flutter, React Native, Native)

Production-ready, 60/120fps implementation recipes mapping all **Motion Physics & UX Timing Laws** (Exaggeration, Origin Awareness, Stagger, Squash & Stretch, Rubber Banding, Doherty Threshold, Anticipation, Slow In/Slow Out, Follow-Through, Arcs, Timing `< 300ms`, Interruptible Motion, Secondary Action, Frequency of Use, Peak-End Rule) and all **13 High-Craft Micro-Interaction Patterns** to every major application target while preserving the canonical contract from [motion-tokens.css](../assets/motion-tokens.css) and [motion-tokens.json](../assets/motion-tokens.json).

> Read [01-physics-and-ux-laws.md](./01-physics-and-ux-laws.md) for physics theory, [02-micro-interaction-patterns.md](./02-micro-interaction-patterns.md) for the 13 pattern specifications, and [04-anti-patterns-and-audit.md](./04-anti-patterns-and-audit.md) for the 100-point audit rubric before adapting code.

---

## Quick Platform Routing Matrix

| Target | Physics & Springs | Shared Element & Layout | Interruptibility & Gestures | RTL & Tabular Guards | Reduced-Motion API | Primary Pitfall |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Web (CSS, WAAPI, View Transitions & FLIP)** | `--ease-out`, `--ease-snappy`, `--ease-spring` + WAAPI | `document.startViewTransition()` + manual FLIP | CSS transitions & `el.getAnimations()` reversal | `[dir="rtl"]` / `getComputedStyle(el).direction` + `tabular-nums` | `@media (prefers-reduced-motion: reduce)` | Animating `width`/`height`/`top`/`left` or `transition: all` |
| **React / Next.js (`motion/react` + Tailwind)** | `snappy`, `gentle`, `bouncy` spring objects | `layoutId` + `layout` + `<AnimatePresence mode="popLayout">` | `useMotionValue` + `useSpring` (zero re-renders) | `document.dir` / `isRtl` custom variants + `tabular-nums` | `<MotionConfig reducedMotion="user">` + `useReducedMotion()` + `motion-reduce:` | Animating unguarded `hover` on touch or re-rendering on `mousemove` |
| **PWA (Standalone Mobile Web)** | Compositor `transform`/`opacity` + WAAPI velocity | `100dvh` safe sheets + `offset-path` arcs | `PointerEvents` + `overscroll-behavior-y: contain` | `dir="rtl"` logical offsets + `touch-action: manipulation` | `matchMedia('(prefers-reduced-motion: reduce)')` | Ghost hover / magnetic leaks on `pointer: coarse`; `100vh` jump |
| **Flutter (iOS / Android / Web)** | `SpringDescription` + `SpringSimulation` | `Hero` + `MaterialRectArcTween`, `AnimatedList` | `AnimationController.animateWith(simulation)` | `Directionality.of(context) == TextDirection.rtl` + `FontFeature.tabularFigures()` | `MediaQuery.disableAnimationsOf(context)` | Uninterruptible `forward()` without velocity; drag without `Semantics` |
| **React Native / Expo (Reanimated + RNGH)** | `withSpring(val, { stiffness, damping, mass })` | `LinearTransition.springify()` | UI-thread worklets + `Gesture.Pan()` + `runOnJS` | `I18nManager.isRTL` + `fontVariant: ['tabular-nums']` | `useReducedMotion()` / `AccessibilityInfo.isReduceMotionEnabled()` | JS-thread `Animated` drops frames; missing keyboard/a11y drag fallback |
| **Native iOS (SwiftUI) & Android (Compose)** | `Spring(mass:stiffness:damping:)` / `spring(stiffness, dampingRatio)` | `.matchedGeometryEffect` / `SharedTransitionLayout` | Built-in interruptible `withAnimation` / `Animatable` | `\.layoutDirection` / `LocalLayoutDirection` + `.monospacedDigit()` / `"tnum"` | `\.accessibilityReduceMotion` / `ANIMATOR_DURATION_SCALE` | Ignoring system animator scale or hardcoding left/right offsets |

---

## Canonical Motion Contract (Shared Across Every Adapter)

Every code recipe below enforces these exact tokens and physics presets:

- **Durations:**
  - `--duration-instant`: `0ms` (high-frequency tools like `⌘K`, reduced-motion snaps)
  - `--duration-press`: `100ms` (tactile button press dip)
  - `--duration-fast`: `150ms` (micro state changes, tooltips, icon toggles, exit fades)
  - `--duration-normal`: `220ms` (dropdowns, tabs, sheets, card expansions, FLIP sorts)
  - `--duration-emphasis`: `300ms` (maximum standard interactive UI transition budget; celebratory checkmarks, major spatial shifts)
  - `--duration-undo`: `6000ms` (reversible delete undo toast window — non-transition timer)
- **Easings (never `linear` for interactive UI):**
  - `--ease-out`: `cubic-bezier(0.22, 1, 0.36, 1)` (entrances & settling)
  - `--ease-in-out`: `cubic-bezier(0.45, 0, 0.55, 1)` (on-screen morphs & spatial shifts)
  - `--ease-spring`: `cubic-bezier(0.34, 1.56, 0.64, 1)` (CSS tactile overshoot approximation)
  - `--ease-overshoot`: `cubic-bezier(0.175, 0.885, 0.32, 1.275)` (Peak-End emphasis / celebratory pop)
  - `--ease-snappy`: `cubic-bezier(0.2, 0, 0, 1)` (crisp high-frequency responses)
- **Spring Physics Presets (JS / Flutter / RN / Native):**
  - `snappy`: `{ stiffness: 500, damping: 35, mass: 0.8 }` ($\zeta = 0.875$, $T \approx 0.25\text{s}$ — button press, tab indicator, interruptible toggles)
  - `gentle`: `{ stiffness: 300, damping: 30, mass: 1.0 }` ($\zeta = 0.866$, $T \approx 0.36\text{s}$ — expanding cards, FLIP sorting, bottom sheets)
  - `bouncy`: `{ stiffness: 420, damping: 22, mass: 0.9 }` ($\zeta = 0.566$, $T \approx 0.29\text{s}$ — rubber-banding recovery, celebration checkmark, exaggeration)
- **Choreography & Ergonomic Bounds:**
  - `--stagger-step`: `35ms`, `--stagger-max`: `240ms` (cap total cascade so long lists never stall)
  - `--scale-press`: `0.97`, `--scale-emphasis`: `1.2`, `--magnetic-max`: `6px`
- **Compositor Budget:** Animate only `transform` (`translate`, `scale`, `rotate`), `opacity`, `clip-path`, and `offset-distance` to stay on the GPU compositor thread (`<= 16.6ms` @ 60Hz, `<= 8.3ms` @ 120Hz).

---

## 1. Web — Modern CSS, WAAPI, View Transitions API & FLIP

Import [assets/motion-tokens.css](../assets/motion-tokens.css) first. All patterns below stay strictly on the GPU compositor, degrade gracefully in older browsers, and adapt cleanly to RTL locales and `prefers-reduced-motion`.

### 1A. Compositor-Only Core CSS, `@starting-style`, Arcs, Fine-Pointer & RTL Guards

```css
/* Import canonical durations, easings, stagger, and scale tokens */
@import "../assets/motion-tokens.css";

:root {
  --slide-dir: 1;
}

/* Pattern 9: Flip horizontal slide vector automatically for RTL languages (Arabic, Hebrew) */
[dir="rtl"],
:dir(rtl) {
  --slide-dir: -1;
}

/* Pattern 1 & 12: Interruptible Tactile Button Press (scale 0.97 / 100ms) */
.pressable {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  touch-action: manipulation;
  transition: transform var(--duration-press) var(--ease-snappy);
}

.pressable:active {
  transform: scale(var(--scale-press)); /* 0.97 */
}

/* Law 2 (Origin Awareness) + Modern @starting-style Entry/Exit for Popovers & Dialogs */
.origin-popover {
  opacity: 1;
  transform: scale(1) translateY(0);
  transform-origin: var(--origin-x, 100%) var(--origin-y, 0%);
  transition:
    opacity var(--duration-normal) var(--ease-out),
    transform var(--duration-normal) var(--ease-out),
    display var(--duration-fast),
    overlay var(--duration-fast);
  /* Declare separately after shorthand so older browsers keep opacity/transform transitions */
  transition-behavior: allow-discrete;
}

@starting-style {
  .origin-popover {
    opacity: 0;
    transform: scale(0.94) translateY(-6px);
  }
}

.origin-popover:where([hidden], [data-closing]) {
  opacity: 0;
  transform: scale(0.96) translateY(-4px);
}

.origin-popover[hidden] {
  display: none;
}

/* Law 3 (Stagger) — Mathematically capped at --stagger-max (240ms) regardless of list length */
.stagger-item {
  opacity: 1;
  transform: translateY(0);
  transition:
    opacity var(--duration-normal) var(--ease-out),
    transform var(--duration-normal) var(--ease-out);
  transition-delay: min(calc(var(--stagger-index, 0) * var(--stagger-step)), var(--stagger-max));
}

@starting-style {
  .stagger-item {
    opacity: 0;
    transform: translateY(10px);
  }
}

/* Pattern 3: Rolling Number Counter — strict tabular numerals eliminate horizontal jitter */
.tabular-counter {
  font-variant-numeric: tabular-nums;
  font-feature-settings: "tnum" 1;
}

/* Law 10 (Arcs): Curved 2D flight trajectory (e.g., item added to cart) via CSS Motion Path */
.arc-flyer {
  offset-path: path("M 0 0 Q 84 -92 176 -24");
  offset-rotate: 0deg;
  offset-distance: 0%;
  opacity: 1;
  transition:
    offset-distance var(--duration-emphasis) var(--ease-out),
    transform var(--duration-emphasis) var(--ease-out),
    opacity var(--duration-fast) var(--ease-out);
}

.arc-flyer[data-launched="true"] {
  offset-distance: 100%;
  transform: scale(0.45);
  opacity: 0;
}

/* Pattern 9: RTL-Aware Logical Slide Direction (Next vs Back) */
.slide-step {
  opacity: 1;
  transform: translateX(0);
  transition:
    transform var(--duration-normal) var(--ease-out),
    opacity var(--duration-fast) var(--ease-out);
}

.slide-step[data-enter="next"] {
  opacity: 0;
  transform: translateX(calc(var(--slide-dir, 1) * 28px));
}

.slide-step[data-enter="prev"] {
  opacity: 0;
  transform: translateX(calc(var(--slide-dir, 1) * -28px));
}

/* Patterns 5 & 6: Fine-Pointer ONLY (Desktop Mouse/Trackpad) — never leaks to touch devices */
@media (hover: hover) and (pointer: fine) {
  .magnetic-cta {
    transform: translate3d(
      clamp(calc(var(--magnetic-max) * -1), var(--magnetic-x, 0px), var(--magnetic-max)),
      clamp(calc(var(--magnetic-max) * -1), var(--magnetic-y, 0px), var(--magnetic-max)),
      0
    );
    transition: transform var(--duration-fast) var(--ease-snappy);
  }

  .mouse-spotlight {
    position: relative;
    overflow: hidden;
  }

  .mouse-spotlight::before {
    content: "";
    position: absolute;
    inset: 0;
    pointer-events: none;
    opacity: 0;
    background: radial-gradient(
      var(--spotlight-radius, 260px) circle at var(--spotlight-x, 50%) var(--spotlight-y, 50%),
      var(--spotlight-color, color-mix(in oklch, var(--accent-primary, #38bdf8) 14%, transparent)),
      transparent 70%
    );
    transition: opacity var(--duration-fast) var(--ease-out);
  }

  .mouse-spotlight:hover::before {
    opacity: 1;
  }
}

/* View Transitions Group Styling (Pattern 10 Animated Sorting & Pattern 4 Expanding Cards) */
:root {
  /* Keep non-transitioned UI interactive during scoped card/list transitions */
  view-transition-name: none;
}

::view-transition {
  pointer-events: none;
}

::view-transition-group(.sortable-card) {
  animation-duration: var(--duration-normal); /* 220ms */
  animation-timing-function: var(--ease-in-out);
}

::view-transition-old(expanded-card),
::view-transition-new(expanded-card) {
  animation-duration: var(--duration-normal);
  animation-timing-function: var(--ease-out);
  height: 100%;
}

/* Targeted Reduced-Motion Override: remove spatial travel while keeping quiet opacity cues & --duration-undo (6000ms) */
@media (prefers-reduced-motion: reduce) {
  .pressable,
  .origin-popover,
  .stagger-item,
  .slide-step,
  .arc-flyer,
  .magnetic-cta {
    transform: none !important;
    offset-distance: 100%;
    transition-property: opacity, background-color, border-color;
    transition-duration: var(--duration-fast);
    transition-delay: 0ms;
  }

  @starting-style {
    .origin-popover,
    .stagger-item {
      transform: none;
    }
  }

  ::view-transition-group(*),
  ::view-transition-old(*),
  ::view-transition-new(*) {
    animation: none !important;
  }
}
```

### 1B. View Transitions API (Shared-Element Card Expansion & Animated Sorting with Fallback)

Always feature-detect `document.startViewTransition`, respect `prefers-reduced-motion`, clean up temporary `view-transition-name` assignments after `transition.finished`, and route programmatic focus so keyboard and screen-reader users keep spatial context.

```js
const prefersReducedMotion = () =>
  window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/**
 * Pattern 4: Origin-aware Expanding Card via View Transitions API
 * Falls back cleanly to immediate DOM swap when unsupported or reduced motion is enabled.
 */
export function expandCardWithViewTransition(cardEl, detailHeadingEl, updateDOM) {
  if (!document.startViewTransition || prefersReducedMotion()) {
    updateDOM();
    detailHeadingEl?.focus();
    return;
  }

  // Assign shared name right before snapshot (strictly unique in DOM)
  cardEl.style.viewTransitionName = "expanded-card";

  const transition = document.startViewTransition(() => {
    cardEl.style.viewTransitionName = "";
    updateDOM();
  });

  transition.finished.finally(() => {
    cardEl.style.viewTransitionName = "";
    // Mandatory accessibility focus routing after visual morph completes
    detailHeadingEl?.focus();
  });
}

/**
 * Pattern 10: Animated Sorting via View Transitions (with view-transition-class)
 * Assign unique `style="view-transition-name: item-<id>"` + CSS `view-transition-class: sortable-card`.
 */
export function sortListWithViewTransition(reorderDOM) {
  if (!document.startViewTransition || prefersReducedMotion()) {
    reorderDOM();
    return;
  }
  document.startViewTransition(() => {
    reorderDOM();
  });
}

/**
 * Firefox-safe exit helper for @starting-style / display: none toggles.
 * Continues immediately when reduced motion results in zero active animations.
 */
export async function hidePopoverGracefully(el) {
  el.setAttribute("data-closing", "");
  const running = el.getAnimations();
  if (running.length > 0 && !prefersReducedMotion()) {
    await Promise.race([
      Promise.allSettled(running.map((anim) => anim.finished)),
      new Promise((resolve) => setTimeout(resolve, 300)),
    ]);
  }
  if (el.hasAttribute("data-closing")) {
    el.removeAttribute("data-closing");
    el.hidden = true;
  }
}
```

### 1C. Manual FLIP (`First, Last, Invert, Play`), Interruptible WAAPI & Fine-Pointer Helpers

When you need universal browser support, mid-flight interruptibility on rapid re-sorts, or custom origin expansion without freezing page snapshots, use manual FLIP powered by the Web Animations API (`element.animate()`).

```js
const EASE_OUT = "cubic-bezier(0.22, 1, 0.36, 1)";
const MAGNETIC_MAX = 6; // canonical --magnetic-max (6px)

const isReducedMotion = () =>
  window.matchMedia("(prefers-reduced-motion: reduce)").matches;

const hasFinePointer = () =>
  window.matchMedia("(hover: hover) and (pointer: fine)").matches;

/** Pattern 9: Runtime RTL direction helper (returns -1 in RTL, +1 in LTR) */
export function getDirectionSign(el = document.documentElement) {
  return getComputedStyle(el).direction === "rtl" ? -1 : 1;
}

/**
 * Pattern 10 & 12: Interruptible Manual FLIP (First -> Last -> Invert -> Play)
 * Cancels any in-flight WAAPI animations before measuring so rapid clicks never stutter.
 */
export function flipAnimate(elements, mutateDOM, durationMs = 220) {
  const list = Array.from(elements);
  if (isReducedMotion()) {
    mutateDOM();
    return;
  }

  // FIRST: capture current visual rects (including mid-flight positions)
  const firstRects = new Map();
  for (const el of list) {
    firstRects.set(el, el.getBoundingClientRect());
  }

  // Mutate DOM to final layout state
  mutateDOM();

  // LAST -> INVERT -> PLAY on compositor-only transform
  for (const el of list) {
    const first = firstRects.get(el);
    if (!first) continue;

    // Cancel stale animations cleanly before reading final resting rect
    for (const anim of el.getAnimations()) anim.cancel();
    const last = el.getBoundingClientRect();

    const dx = first.left - last.left;
    const dy = first.top - last.top;
    const sx = last.width ? first.width / last.width : 1;
    const sy = last.height ? first.height / last.height : 1;

    if (Math.abs(dx) < 0.5 && Math.abs(dy) < 0.5 && Math.abs(sx - 1) < 0.01 && Math.abs(sy - 1) < 0.01) {
      continue;
    }

    el.animate(
      [
        { transformOrigin: "top left", transform: `translate3d(${dx}px, ${dy}px, 0) scale(${sx}, ${sy})` },
        { transformOrigin: "top left", transform: "translate3d(0, 0, 0) scale(1, 1)" },
      ],
      { duration: durationMs, easing: EASE_OUT }
    );
  }
}

/**
 * Pattern 5: Fine-pointer Magnetic CTA (hero primary CTA only, strictly <= 6px)
 */
export function attachMagneticCTA(buttonEl) {
  if (!hasFinePointer() || isReducedMotion()) return () => {};

  const onPointerMove = (e) => {
    if (e.pointerType !== "mouse") return;
    const rect = buttonEl.getBoundingClientRect();
    const relX = (e.clientX - (rect.left + rect.width / 2)) / (rect.width / 2);
    const relY = (e.clientY - (rect.top + rect.height / 2)) / (rect.height / 2);
    const x = Math.max(-MAGNETIC_MAX, Math.min(MAGNETIC_MAX, relX * MAGNETIC_MAX));
    const y = Math.max(-MAGNETIC_MAX, Math.min(MAGNETIC_MAX, relY * MAGNETIC_MAX));
    buttonEl.style.setProperty("--magnetic-x", `${x.toFixed(2)}px`);
    buttonEl.style.setProperty("--magnetic-y", `${y.toFixed(2)}px`);
  };

  const onPointerLeave = () => {
    buttonEl.style.setProperty("--magnetic-x", "0px");
    buttonEl.style.setProperty("--magnetic-y", "0px");
  };

  buttonEl.addEventListener("pointermove", onPointerMove);
  buttonEl.addEventListener("pointerleave", onPointerLeave);
  return () => {
    buttonEl.removeEventListener("pointermove", onPointerMove);
    buttonEl.removeEventListener("pointerleave", onPointerLeave);
  };
}

/**
 * Pattern 6: Fine-pointer Mouse Spotlight (single dark focal section only)
 */
export function attachMouseSpotlight(sectionEl) {
  if (!hasFinePointer() || isReducedMotion()) return () => {};

  const onPointerMove = (e) => {
    if (e.pointerType !== "mouse") return;
    const rect = sectionEl.getBoundingClientRect();
    sectionEl.style.setProperty("--spotlight-x", `${(e.clientX - rect.left).toFixed(1)}px`);
    sectionEl.style.setProperty("--spotlight-y", `${(e.clientY - rect.top).toFixed(1)}px`);
  };

  sectionEl.addEventListener("pointermove", onPointerMove);
  return () => sectionEl.removeEventListener("pointermove", onPointerMove);
}
```

> See [examples/web-pwa-motion-playground.html](../examples/web-pwa-motion-playground.html) for a live offline playground demonstrating all 13 patterns with With/Without, LTR/RTL, and Reduced-Motion toggles.

---

## 2. Web — React / Next.js + `motion/react` (Framer Motion) + Tailwind CSS

Use `motion/react` (Framer Motion v11+/v12+) wrapped in `<MotionConfig reducedMotion="user">` so OS reduced-motion preferences propagate automatically across all spring and layout animations.

### 2A. Canonical Spring & Duration Presets (`motionPresets.ts`)

```ts
import type { Transition } from "motion/react";

export const MOTION_DURATIONS = {
  instant: 0,
  press: 0.1,     // 100ms
  fast: 0.15,     // 150ms
  normal: 0.22,   // 220ms
  emphasis: 0.3,  // 300ms ceiling for standard UI transitions
  undoMs: 6000,   // 6000ms undo window (non-animation timer)
} as const;

export const MOTION_EASINGS = {
  out: [0.22, 1, 0.36, 1],
  inOut: [0.45, 0, 0.55, 1],
  spring: [0.34, 1.56, 0.64, 1],
  overshoot: [0.175, 0.885, 0.32, 1.275],
  snappy: [0.2, 0, 0, 1],
} as const;

export const MOTION_SPRINGS: Record<"snappy" | "gentle" | "bouncy", Transition> = {
  snappy: { type: "spring", stiffness: 500, damping: 35, mass: 0.8 },
  gentle: { type: "spring", stiffness: 300, damping: 30, mass: 1.0 },
  bouncy: { type: "spring", stiffness: 420, damping: 22, mass: 0.9 },
};

export const MOTION_LIMITS = {
  staggerStep: 0.035, // 35ms
  staggerMax: 0.24,   // 240ms total cap
  scalePress: 0.97,
  scaleEmphasis: 1.2,
  magneticMaxPx: 6,
} as const;
```

### 2B. Core Interactive Primitives (`MotionPrimitives.tsx`)

```tsx
"use client";

import React, { useEffect, useRef, useState } from "react";
import {
  AnimatePresence,
  LayoutGroup,
  MotionConfig,
  motion,
  useMotionValue,
  useReducedMotion,
  useSpring,
} from "motion/react";
import {
  MOTION_DURATIONS,
  MOTION_EASINGS,
  MOTION_LIMITS,
  MOTION_SPRINGS,
} from "./motionPresets";

/** Root wrapper: automatically converts spatial transforms to opacity under OS reduced motion */
export function MotionRoot({ children }: { children: React.ReactNode }) {
  return (
    <MotionConfig reducedMotion="user" transition={MOTION_SPRINGS.gentle}>
      {children}
    </MotionConfig>
  );
}

/** Pattern 1 & 12: Tactile Interruptible Button Press (scale 0.97, snappy spring) */
export function TactileButton({
  children,
  onClick,
  className = "",
}: {
  children: React.ReactNode;
  onClick?: () => void;
  className?: string;
}) {
  return (
    <motion.button
      type="button"
      onClick={onClick}
      whileTap={{ scale: MOTION_LIMITS.scalePress }}
      transition={MOTION_SPRINGS.snappy}
      className={`touch-manipulation select-none motion-reduce:transform-none ${className}`}
    >
      {children}
    </motion.button>
  );
}

/** Pattern 2: Sliding Tab Indicator via shared layoutId */
export function SlidingTabs({
  tabs,
  activeId,
  onChange,
}: {
  tabs: { id: string; label: string }[];
  activeId: string;
  onChange: (id: string) => void;
}) {
  return (
    <LayoutGroup id="primary-tabs">
      <div role="tablist" className="relative inline-flex rounded-full bg-slate-900/10 p-1">
        {tabs.map((tab) => {
          const selected = tab.id === activeId;
          return (
            <button
              key={tab.id}
              type="button"
              role="tab"
              aria-selected={selected}
              onClick={() => onChange(tab.id)}
              className="relative z-10 px-4 py-2 text-sm font-medium"
            >
              {selected && (
                <motion.span
                  layoutId="sliding-tab-pill"
                  transition={MOTION_SPRINGS.snappy}
                  className="absolute inset-0 -z-10 rounded-full bg-white shadow-sm"
                />
              )}
              {tab.label}
            </button>
          );
        })}
      </div>
    </LayoutGroup>
  );
}

/** Pattern 4 (Expanding Cards) & Pattern 8 (Expanding Buttons) via layout / layoutId */
export function ExpandingActionChip({
  icon,
  label,
  onClick,
}: {
  icon: React.ReactNode;
  label: string;
  onClick: () => void;
}) {
  const [expanded, setExpanded] = useState(false);

  return (
    <motion.button
      layout
      type="button"
      onClick={onClick}
      onHoverStart={() => setExpanded(true)}
      onHoverEnd={() => setExpanded(false)}
      onFocus={() => setExpanded(true)}
      onBlur={() => setExpanded(false)}
      whileTap={{ scale: MOTION_LIMITS.scalePress }}
      transition={MOTION_SPRINGS.gentle}
      className="inline-flex h-11 items-center gap-2 overflow-hidden rounded-full bg-slate-900 px-3 text-white"
    >
      <motion.span layout="position" aria-hidden="true">
        {icon}
      </motion.span>
      <AnimatePresence initial={false} mode="popLayout">
        {expanded && (
          <motion.span
            key="label"
            initial={{ opacity: 0, x: -6 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -6 }}
            transition={{ duration: MOTION_DURATIONS.fast, ease: MOTION_EASINGS.out }}
            className="whitespace-nowrap pr-1 text-sm font-medium"
          >
            {label}
          </motion.span>
        )}
      </AnimatePresence>
    </motion.button>
  );
}

/** Pattern 9: RTL-Aware Slide Direction Stepper (inverts horizontal vector in Arabic/Hebrew) */
export function DirectionalStepPanel({
  stepKey,
  direction,
  isRtl,
  children,
}: {
  stepKey: string | number;
  direction: 1 | -1; // +1 Next, -1 Back
  isRtl?: boolean;
  children: React.ReactNode;
}) {
  const reduceMotion = useReducedMotion();
  const resolvedRtl =
    isRtl ?? (typeof document !== "undefined" && document.dir === "rtl");
  const vector = reduceMotion ? 0 : direction * (resolvedRtl ? -1 : 1) * 32;

  return (
    <AnimatePresence mode="popLayout" initial={false} custom={vector}>
      <motion.div
        key={stepKey}
        custom={vector}
        initial={{ opacity: 0, x: vector }}
        animate={{ opacity: 1, x: 0 }}
        exit={{ opacity: 0, x: -vector }}
        transition={{ duration: MOTION_DURATIONS.normal, ease: MOTION_EASINGS.out }}
      >
        {children}
      </motion.div>
    </AnimatePresence>
  );
}

/** Pattern 10 (Animated Sorting) + Pattern 13 (Animated Undo restoring to EXACT original index) */
export function UndoableSortableList({
  initialItems,
}: {
  initialItems: { id: string; title: string; price: number }[];
}) {
  const [items, setItems] = useState(initialItems);
  const [undoEntry, setUndoEntry] = useState<{
    item: { id: string; title: string; price: number };
    originalIndex: number;
  } | null>(null);
  const undoTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    return () => {
      if (undoTimerRef.current) clearTimeout(undoTimerRef.current);
    };
  }, []);

  const handleDelete = (id: string) => {
    const idx = items.findIndex((entry) => entry.id === id);
    if (idx === -1) return;
    const removed = items[idx];

    setItems((prev) => prev.filter((entry) => entry.id !== id));
    setUndoEntry({ item: removed, originalIndex: idx });

    if (undoTimerRef.current) clearTimeout(undoTimerRef.current);
    undoTimerRef.current = setTimeout(() => {
      setUndoEntry(null);
    }, MOTION_DURATIONS.undoMs); // 6000ms undo window
  };

  const handleUndo = () => {
    if (!undoEntry) return;
    if (undoTimerRef.current) clearTimeout(undoTimerRef.current);
    const { item, originalIndex } = undoEntry;

    // Restore into EXACT original slot (never append blindly to bottom)
    setItems((prev) => {
      const next = [...prev];
      next.splice(Math.min(originalIndex, next.length), 0, item);
      return next;
    });
    setUndoEntry(null);
  };

  return (
    <div className="space-y-2">
      <ul className="space-y-2">
        <AnimatePresence mode="popLayout" initial={false}>
          {items.map((item) => (
            <motion.li
              key={item.id}
              layout
              initial={{ opacity: 0, scale: 0.96 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.96 }}
              transition={MOTION_SPRINGS.gentle}
              className="flex items-center justify-between rounded-2xl bg-white p-4 shadow-sm"
            >
              <span>{item.title}</span>
              <div className="flex items-center gap-4">
                <span className="tabular-nums font-medium">${item.price.toFixed(2)}</span>
                <button type="button" onClick={() => handleDelete(item.id)} className="text-sm text-rose-600">
                  Remove
                </button>
              </div>
            </motion.li>
          ))}
        </AnimatePresence>
      </ul>

      <AnimatePresence>
        {undoEntry && (
          <motion.div
            role="status"
            aria-live="polite"
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 12 }}
            transition={{ duration: MOTION_DURATIONS.fast, ease: MOTION_EASINGS.out }}
            className="flex items-center justify-between rounded-xl bg-slate-900 px-4 py-3 text-white"
          >
            <span>Removed {undoEntry.item.title}</span>
            <button type="button" onClick={handleUndo} className="font-semibold text-sky-400">
              Undo
            </button>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

/**
 * Pattern 5 & 12: Interruptible Magnetic Hero CTA via useMotionValue + useSpring
 * Zero React re-renders per frame; strictly gated to desktop fine pointers and <= 6px pull.
 */
export function MagneticHeroCTA({
  children,
  onClick,
}: {
  children: React.ReactNode;
  onClick?: () => void;
}) {
  const reduceMotion = useReducedMotion();
  const rawX = useMotionValue(0);
  const rawY = useMotionValue(0);
  const x = useSpring(rawX, { stiffness: 500, damping: 35, mass: 0.8 });
  const y = useSpring(rawY, { stiffness: 500, damping: 35, mass: 0.8 });

  const handlePointerMove = (e: React.PointerEvent<HTMLButtonElement>) => {
    if (reduceMotion || e.pointerType !== "mouse") return;
    if (!window.matchMedia("(hover: hover) and (pointer: fine)").matches) return;

    const rect = e.currentTarget.getBoundingClientRect();
    const dx = ((e.clientX - (rect.left + rect.width / 2)) / (rect.width / 2)) * MOTION_LIMITS.magneticMaxPx;
    const dy = ((e.clientY - (rect.top + rect.height / 2)) / (rect.height / 2)) * MOTION_LIMITS.magneticMaxPx;
    rawX.set(Math.max(-MOTION_LIMITS.magneticMaxPx, Math.min(MOTION_LIMITS.magneticMaxPx, dx)));
    rawY.set(Math.max(-MOTION_LIMITS.magneticMaxPx, Math.min(MOTION_LIMITS.magneticMaxPx, dy)));
  };

  const handlePointerLeave = () => {
    rawX.set(0);
    rawY.set(0);
  };

  return (
    <motion.button
      type="button"
      onClick={onClick}
      onPointerMove={handlePointerMove}
      onPointerLeave={handlePointerLeave}
      style={reduceMotion ? undefined : { x, y }}
      whileTap={{ scale: MOTION_LIMITS.scalePress }}
      transition={MOTION_SPRINGS.snappy}
      className="rounded-full bg-slate-900 px-6 py-3 font-semibold text-white touch-manipulation"
    >
      {children}
    </motion.button>
  );
}
```

### 2C. Tailwind CSS v4 Motion Tokens & Safe Utilities

Bind canonical easings directly in `@theme` and pair `motion-safe:` with `motion-reduce:` on utility-animated controls.

```css
/* app/globals.css (Tailwind CSS v4) */
@import "tailwindcss";
@import "../assets/motion-tokens.css";

@theme {
  --ease-out: cubic-bezier(0.22, 1, 0.36, 1);
  --ease-in-out: cubic-bezier(0.45, 0, 0.55, 1);
  --ease-spring: cubic-bezier(0.34, 1.56, 0.64, 1);
  --ease-overshoot: cubic-bezier(0.175, 0.885, 0.32, 1.275);
  --ease-snappy: cubic-bezier(0.2, 0, 0, 1);
}

@media (prefers-reduced-motion: reduce) {
  .motion-guarded {
    transition-property: opacity, color, background-color;
    transition-duration: var(--duration-fast);
  }
}
```

```tsx
/* Safe Tailwind button & counter utilities (never transition-all, never ease-linear, never > 300ms) */
export function TailwindMotionExample({ count }: { count: number }) {
  return (
    <div className="flex items-center gap-4">
      <button
        type="button"
        className="touch-manipulation rounded-full bg-slate-900 px-5 py-2.5 text-white motion-safe:transition-transform motion-safe:duration-100 motion-safe:ease-snappy motion-safe:active:scale-[0.97] motion-reduce:transition-none motion-reduce:transform-none"
      >
        Confirm
      </button>
      <span className="tabular-nums text-2xl font-bold">{count.toLocaleString()}</span>
    </div>
  );
}
```

| Forbidden Tailwind Class | Why It Violates Motion Craft | Canonical Replacement |
| :--- | :--- | :--- |
| `transition-all` | Triggers accidental layout/paint transitions (`motion-layout-thrash`) | `transition-transform`, `transition-opacity`, or `transition-[transform,opacity]` |
| `ease-linear` on buttons/menus | Robotic constant velocity (`motion-linear-ui`) | `ease-out`, `ease-snappy`, `ease-in-out`, or `ease-spring` |
| `duration-500`, `duration-700`, `duration-1000` | Exceeds `300ms` UI timing budget (`motion-duration-budget`) | `duration-100`, `duration-150`, `duration-200`, or `duration-300` |
| Unguarded `animate-bounce` / `animate-pulse` on static CTAs | Motion for motion's sake; ignores reduced motion | Remove decorative loops; wrap essential motion in `motion-safe:` / `motion-reduce:animate-none` |

> See [examples/react-motion-patterns.tsx](../examples/react-motion-patterns.tsx) for the full reusable React + TypeScript + `motion/react` component library.

---

## 3. PWA — Standalone Mobile Web Ergonomics

Mobile standalone PWAs run on battery-constrained GPUs with touch-first ergonomics. Prioritize zero-latency touch response, native overscroll feel, interruptible drag sheets, `100dvh` stability, and strict thermal discipline.

### 3A. Touch-Safe CSS, `100dvh` Sheet Geometry & Coarse-Pointer Protection

```css
@import "../assets/motion-tokens.css";

html,
body {
  /* Eliminate 300ms double-tap zoom delay & iOS gray flash */
  touch-action: manipulation;
  -webkit-tap-highlight-color: transparent;
  overscroll-behavior-y: none;
}

/* Full-viewport PWA shell using dynamic viewport height (never bare 100vh) */
.pwa-viewport {
  min-block-size: 100svh;
  min-block-size: 100dvh;
  padding-block-end: env(safe-area-inset-bottom, 0px);
}

/* Tactile touch press without sticky ghost hovers */
.pwa-touch-button {
  min-inline-size: 44px;
  min-block-size: 44px;
  touch-action: manipulation;
  transition: transform var(--duration-press) var(--ease-snappy);
}

.pwa-touch-button:active {
  transform: scale(var(--scale-press)); /* 0.97 */
}

/* Gate hover/pointer illusions strictly to desktop fine pointers, and hard-reset on touch hardware */
@media (hover: hover) and (pointer: fine) {
  .magnetic-cta {
    transition: transform var(--duration-fast) var(--ease-snappy);
  }
}

@media (hover: none), (pointer: coarse) {
  .magnetic-cta {
    transform: none !important;
  }

  .mouse-spotlight::before {
    display: none;
  }
}

/* Interruptible Gesture Bottom Sheet: compositor-only translateY + safe-area inset */
.pwa-sheet {
  position: fixed;
  inset-inline: 0;
  inset-block-end: 0;
  max-block-size: calc(92dvh - env(safe-area-inset-top, 0px));
  padding-block-end: calc(16px + env(safe-area-inset-bottom, 0px));
  overscroll-behavior-y: contain; /* isolate inner scroll; prevent page rubber-band bleed */
  transform: translate3d(0, 0, 0);
}

.pwa-sheet-grabber {
  touch-action: none; /* delegate drag gesture exclusively to PointerEvents */
}

@media (prefers-reduced-motion: reduce) {
  .pwa-touch-button,
  .pwa-sheet {
    transform: none !important;
    transition-property: opacity;
    transition-duration: var(--duration-fast);
  }
}
```

### 3B. Interruptible Gesture-Driven Bottom Sheet (Velocity-Aware, Rubber-Banded & Thermal-Safe)

```js
const EASE_OUT = "cubic-bezier(0.22, 1, 0.36, 1)";
const EASE_SPRING = "cubic-bezier(0.34, 1.56, 0.64, 1)";

const prefersReducedMotion = () =>
  window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/**
 * Pattern 12 & Law 5 (Rubber Banding): Interruptible PWA Bottom Sheet
 * - Re-grabbing mid-animation cancels the active WAAPI snap cleanly from current position.
 * - Upward over-drag applies logarithmic rubber-band damping (never rigid wall stop).
 * - Promotes will-change ONLY during active drag/snap and clears it on settle to save mobile VRAM.
 */
export function attachInterruptibleSheet(sheetEl, grabberEl, onDismiss) {
  let startY = 0;
  let currentY = 0;
  let lastY = 0;
  let lastTime = 0;
  let velocityY = 0;
  let activeAnim = null;

  const readLiveY = () => {
    const matrix = new DOMMatrixReadOnly(getComputedStyle(sheetEl).transform);
    return matrix.m42 || 0;
  };

  const applyRubberBand = (delta) => {
    if (delta >= 0) return delta;
    // Soft damped resistance past top boundary (Law 5)
    return -Math.min(28, Math.sqrt(Math.abs(delta)) * 3.2);
  };

  const onPointerDown = (e) => {
    grabberEl.setPointerCapture(e.pointerId);
    // Interrupt any in-flight snap animation seamlessly at its live rendered Y
    if (activeAnim) {
      currentY = readLiveY();
      activeAnim.cancel();
      activeAnim = null;
      sheetEl.style.transform = `translate3d(0, ${currentY}px, 0)`;
    }
    startY = e.clientY - currentY;
    lastY = e.clientY;
    lastTime = performance.now();
    velocityY = 0;
    sheetEl.style.willChange = "transform";
  };

  // Active pointer-captured sheet drag intentionally supports both touch and mouse input
  const onSheetDragMove = (e) => {
    if (!grabberEl.hasPointerCapture(e.pointerId)) return;
    const now = performance.now();
    const dt = Math.max(1, now - lastTime);
    velocityY = (e.clientY - lastY) / dt; // px per ms
    lastY = e.clientY;
    lastTime = now;

    currentY = applyRubberBand(e.clientY - startY);
    sheetEl.style.transform = `translate3d(0, ${currentY.toFixed(1)}px, 0)`;
  };

  const onPointerUp = (e) => {
    if (!grabberEl.hasPointerCapture(e.pointerId)) return;
    grabberEl.releasePointerCapture(e.pointerId);

    const sheetHeight = sheetEl.getBoundingClientRect().height || 320;
    const shouldDismiss = currentY > sheetHeight * 0.35 || velocityY > 0.65;
    const targetY = shouldDismiss ? sheetHeight : 0;

    if (prefersReducedMotion()) {
      sheetEl.style.transform = `translate3d(0, ${targetY}px, 0)`;
      sheetEl.style.willChange = "auto";
      currentY = targetY;
      if (shouldDismiss) onDismiss();
      return;
    }

    activeAnim = sheetEl.animate(
      [
        { transform: `translate3d(0, ${currentY}px, 0)` },
        { transform: `translate3d(0, ${targetY}px, 0)` },
      ],
      {
        duration: shouldDismiss ? 180 : 240,
        easing: shouldDismiss ? EASE_OUT : EASE_SPRING,
      }
    );

    activeAnim.finished
      .then(() => {
        sheetEl.style.transform = `translate3d(0, ${targetY}px, 0)`;
        currentY = targetY;
        if (shouldDismiss) onDismiss();
      })
      .catch(() => {
        /* Animation intentionally interrupted by next touch */
      })
      .finally(() => {
        sheetEl.style.willChange = "auto";
        activeAnim = null;
      });
  };

  grabberEl.addEventListener("pointerdown", onPointerDown);
  grabberEl.addEventListener("pointermove", onSheetDragMove); // motion-ignore (active captured drag)
  grabberEl.addEventListener("pointerup", onPointerUp);
  grabberEl.addEventListener("pointercancel", onPointerUp);

  return () => {
    grabberEl.removeEventListener("pointerdown", onPointerDown);
    grabberEl.removeEventListener("pointermove", onSheetDragMove); // motion-ignore (cleanup)
    grabberEl.removeEventListener("pointerup", onPointerUp);
    grabberEl.removeEventListener("pointercancel", onPointerUp);
  };
}
```

### 3C. 60fps Mobile CPU, Battery & Thermal Discipline Checklist

- **Zero layout thrash on mobile CPUs:** Never read `offsetHeight` inside a `pointermove`/`scroll` loop after writing styles; batch DOM reads before writes and animate `transform`/`opacity` exclusively.
- **Scoped `will-change`:** Set `will-change: transform` right on `pointerdown` and clear back to `auto` on `finished` — permanent `will-change` on dozens of cards exhausts mobile GPU texture memory.
- **Pause background motion:** Observe `document.visibilityState === "hidden"` and `IntersectionObserver` to pause any active loading indicators or canvas progress arcs when off-screen.
- **No permanent idle loops:** Never animate resting hero cards or floating badges continuously; idle animations drain mobile battery even when the user is simply reading.

---

## 4. Flutter (iOS / Android / Web)

Flutter runs on Impeller/Skia at 60/120fps. Use `SpringSimulation` + `AnimationController.animateWith` for genuinely interruptible velocity-preserving motion, `MediaQuery.disableAnimationsOf(context)` for reduced motion, `Directionality.of(context)` for RTL, and `FontFeature.tabularFigures()` for rolling counters.

### 4A. Canonical Motion Tokens & Physics Presets (`motion_tokens.dart`)

```dart
import 'package:flutter/material.dart';
import 'package:flutter/physics.dart';

abstract final class MotionDurations {
  static const instant = Duration.zero;
  static const press = Duration(milliseconds: 100);
  static const fast = Duration(milliseconds: 150);
  static const normal = Duration(milliseconds: 220);
  static const emphasis = Duration(milliseconds: 300);
  static const undo = Duration(milliseconds: 6000); // Reversible delete SnackBar window

  /// Collapses transitions cleanly when OS reduced-motion / disableAnimations is enabled.
  static Duration resolve(BuildContext context, Duration target) =>
      MediaQuery.disableAnimationsOf(context) ? Duration.zero : target;
}

abstract final class MotionCurves {
  static const easeOut = Cubic(0.22, 1.0, 0.36, 1.0);
  static const easeInOut = Cubic(0.45, 0.0, 0.55, 1.0);
  static const easeSpring = Cubic(0.34, 1.56, 0.64, 1.0);
  static const easeOvershoot = Cubic(0.175, 0.885, 0.32, 1.275);
  static const easeSnappy = Cubic(0.2, 0.0, 0.0, 1.0);
}

/// Exact SpringDescription presets matching the canonical stiffness / damping / mass contract
abstract final class MotionSprings {
  static const snappy = SpringDescription(mass: 0.8, stiffness: 500, damping: 35);
  static const gentle = SpringDescription(mass: 1.0, stiffness: 300, damping: 30);
  static const bouncy = SpringDescription(mass: 0.9, stiffness: 420, damping: 22);
}

abstract final class MotionScales {
  static const double press = 0.97;
  static const double emphasis = 1.2;
}
```

### 4B. Interruptible Spring Controller, Tactile Press, Sliding Tabs, Curved Arcs (`Hero`) & Icon Morphing

```dart
import 'dart:ui' show FontFeature;
import 'package:flutter/material.dart';
import 'package:flutter/physics.dart';
import 'motion_tokens.dart';

/// Pattern 1: Tactile Button Press (scale 0.97 / 100ms, reduced-motion safe)
class TactilePressable extends StatefulWidget {
  const TactilePressable({super.key, required this.onTap, required this.child});
  final VoidCallback onTap;
  final Widget child;

  @override
  State<TactilePressable> createState() => _TactilePressableState();
}

class _TactilePressableState extends State<TactilePressable> {
  bool _pressed = false;

  @override
  Widget build(BuildContext context) {
    final disableAnimations = MediaQuery.disableAnimationsOf(context);
    return GestureDetector(
      behavior: HitTestBehavior.opaque,
      onTapDown: (_) => setState(() => _pressed = true),
      onTapUp: (_) {
        setState(() => _pressed = false);
        widget.onTap();
      },
      onTapCancel: () => setState(() => _pressed = false),
      child: AnimatedScale(
        scale: (_pressed && !disableAnimations) ? MotionScales.press : 1.0,
        duration: MotionDurations.resolve(context, MotionDurations.press),
        curve: MotionCurves.easeSnappy,
        child: widget.child,
      ),
    );
  }
}

/// Pattern 12: Interruptible Spring Panel using AnimationController.animateWith(SpringSimulation)
/// Re-tapping mid-flight inherits live position and velocity with zero snaps or input locks.
class InterruptibleSpringDrawer extends StatefulWidget {
  const InterruptibleSpringDrawer({super.key, required this.isOpen, required this.child});
  final bool isOpen;
  final Widget child;

  @override
  State<InterruptibleSpringDrawer> createState() => _InterruptibleSpringDrawerState();
}

class _InterruptibleSpringDrawerState extends State<InterruptibleSpringDrawer>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController.unbounded(
    vsync: this,
    value: widget.isOpen ? 1.0 : 0.0,
  );

  @override
  void didUpdateWidget(covariant InterruptibleSpringDrawer oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.isOpen != widget.isOpen) {
      final target = widget.isOpen ? 1.0 : 0.0;
      if (MediaQuery.disableAnimationsOf(context)) {
        _controller.value = target;
      } else {
        final simulation = SpringSimulation(
          MotionSprings.snappy,
          _controller.value,
          target,
          _controller.velocity, // Preserves live momentum on rapid reversal
        );
        _controller.animateWith(simulation);
      }
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: _controller,
      child: widget.child,
      builder: (context, child) {
        final t = _controller.value.clamp(0.0, 1.0);
        return Opacity(
          opacity: t,
          child: Transform.translate(
            offset: Offset(0, (1 - _controller.value) * 28),
            child: child,
          ),
        );
      },
    );
  }
}

/// Pattern 2: RTL-Safe Sliding Tab Indicator via AnimatedAlign
class SlidingTabStrip extends StatelessWidget {
  const SlidingTabStrip({
    super.key,
    required this.labels,
    required this.selectedIndex,
    required this.onSelect,
  });

  final List<String> labels;
  final int selectedIndex;
  final ValueChanged<int> onSelect;

  @override
  Widget build(BuildContext context) {
    final isRtl = Directionality.of(context) == TextDirection.rtl;
    final rawAlign = labels.length <= 1
        ? 0.0
        : -1.0 + (2.0 * selectedIndex / (labels.length - 1));
    final alignX = isRtl ? -rawAlign : rawAlign;

    return Container(
      height: 44,
      padding: const EdgeInsets.all(4),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surfaceContainerHighest,
        borderRadius: BorderRadius.circular(999),
      ),
      child: Stack(
        children: [
          AnimatedAlign(
            alignment: Alignment(alignX, 0),
            duration: MotionDurations.resolve(context, MotionDurations.normal),
            curve: MotionCurves.easeOut,
            child: FractionallySizedBox(
              widthFactor: 1 / labels.length,
              heightFactor: 1,
              child: DecoratedBox(
                decoration: BoxDecoration(
                  color: Theme.of(context).colorScheme.surface,
                  borderRadius: BorderRadius.circular(999),
                ),
              ),
            ),
          ),
          Row(
            children: [
              for (int i = 0; i < labels.length; i++)
                Expanded(
                  child: GestureDetector(
                    behavior: HitTestBehavior.opaque,
                    onTap: () => onSelect(i),
                    child: Center(child: Text(labels[i])),
                  ),
                ),
            ],
          ),
        ],
      ),
    );
  }
}

/// Law 10 (Arcs) + Pattern 4 (Expanding Cards): Built-in Curved Hero Arc
class ArcHeroCard extends StatelessWidget {
  const ArcHeroCard({super.key, required this.tag, required this.child});
  final Object tag;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final disableAnimations = MediaQuery.disableAnimationsOf(context);
    return Hero(
      tag: tag,
      createRectTween: disableAnimations
          ? null
          : (begin, end) => MaterialRectArcTween(begin: begin, end: end),
      child: child,
    );
  }
}

/// Pattern 7: Icon Morphing — Built-in AnimatedIcon (Menu <-> Close)
class MorphingMenuButton extends StatefulWidget {
  const MorphingMenuButton({super.key, required this.isOpen, required this.onToggle});
  final bool isOpen;
  final VoidCallback onToggle;

  @override
  State<MorphingMenuButton> createState() => _MorphingMenuButtonState();
}

class _MorphingMenuButtonState extends State<MorphingMenuButton>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: MotionDurations.fast,
    value: widget.isOpen ? 1.0 : 0.0,
  );

  @override
  void didUpdateWidget(covariant MorphingMenuButton oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.isOpen != widget.isOpen) {
      final duration = MotionDurations.resolve(context, MotionDurations.fast);
      _controller.animateTo(
        widget.isOpen ? 1.0 : 0.0,
        duration: duration,
        curve: MotionCurves.easeOut,
      );
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return IconButton(
      tooltip: widget.isOpen ? 'Close menu' : 'Open menu',
      onPressed: widget.onToggle,
      icon: AnimatedIcon(icon: AnimatedIcons.menu_close, progress: _controller),
    );
  }
}

/// Pattern 7: CustomPainter Stroke/Path Morphing (Plus <-> Check)
class PlusToCheckPainter extends CustomPainter {
  const PlusToCheckPainter({required this.progress, required this.color});
  final double progress; // 0.0 = Plus, 1.0 = Check
  final Color color;

  @override
  void paint(Canvas canvas, Size size) {
    final paint = Paint()
      ..color = color
      ..strokeWidth = 2.4
      ..strokeCap = StrokeCap.round
      ..style = PaintingStyle.stroke;

    // Smoothly interpolate two strokes from "+" into "✓"
    final p1Start = Offset.lerp(Offset(size.width * 0.2, size.height * 0.5), Offset(size.width * 0.2, size.height * 0.54), progress)!;
    final p1End = Offset.lerp(Offset(size.width * 0.8, size.height * 0.5), Offset(size.width * 0.42, size.height * 0.76), progress)!;
    final p2Start = Offset.lerp(Offset(size.width * 0.5, size.height * 0.2), Offset(size.width * 0.42, size.height * 0.76), progress)!;
    final p2End = Offset.lerp(Offset(size.width * 0.5, size.height * 0.8), Offset(size.width * 0.82, size.height * 0.28), progress)!;

    canvas.drawLine(p1Start, p1End, paint);
    canvas.drawLine(p2Start, p2End, paint);
  }

  @override
  bool shouldRepaint(covariant PlusToCheckPainter oldDelegate) =>
      oldDelegate.progress != progress || oldDelegate.color != color;
}

/// Pattern 3: Rolling Number Counter with FontFeature.tabularFigures()
class TabularRollingCounter extends StatelessWidget {
  const TabularRollingCounter({super.key, required this.value});
  final int value;

  @override
  Widget build(BuildContext context) {
    final disableAnimations = MediaQuery.disableAnimationsOf(context);
    return AnimatedSwitcher(
      duration: MotionDurations.resolve(context, MotionDurations.fast),
      switchInCurve: MotionCurves.easeOut,
      switchOutCurve: MotionCurves.easeOut,
      transitionBuilder: (child, animation) {
        if (disableAnimations) return child;
        final slide = Tween<Offset>(begin: const Offset(0, 0.35), end: Offset.zero).animate(animation);
        return FadeTransition(opacity: animation, child: SlideTransition(position: slide, child: child));
      },
      child: Text(
        '$value',
        key: ValueKey(value),
        style: Theme.of(context).textTheme.displaySmall?.copyWith(
          fontFeatures: const [FontFeature.tabularFigures()],
        ),
      ),
    );
  }
}
```

### 4C. RTL Slide Direction, Exact-Index Animated Undo & Accessible Drag-and-Drop

```dart
import 'package:flutter/material.dart';
import 'package:flutter/semantics.dart';
import 'motion_tokens.dart';

/// Pattern 9: RTL-Aware Slide Direction (flips horizontal vector when Directionality is RTL)
class RtlDirectionalSlide extends StatelessWidget {
  const RtlDirectionalSlide({
    super.key,
    required this.stepKey,
    required this.forward,
    required this.child,
  });

  final Object stepKey;
  final bool forward;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final disableAnimations = MediaQuery.disableAnimationsOf(context);
    final isRtl = Directionality.of(context) == TextDirection.rtl;
    final dirSign = (forward ? 1.0 : -1.0) * (isRtl ? -1.0 : 1.0);

    return AnimatedSwitcher(
      duration: MotionDurations.resolve(context, MotionDurations.normal),
      switchInCurve: MotionCurves.easeOut,
      switchOutCurve: MotionCurves.easeOut,
      transitionBuilder: (widget, animation) {
        if (disableAnimations) return widget;
        final offset = Tween<Offset>(
          begin: Offset(dirSign * 0.14, 0),
          end: Offset.zero,
        ).animate(animation);
        return FadeTransition(
          opacity: animation,
          child: SlideTransition(position: offset, child: widget),
        );
      },
      child: KeyedSubtree(key: ValueKey(stepKey), child: child),
    );
  }
}

/// Pattern 13: Animated Undo — Collapses deleted row & restores to EXACT originalIndex (6s window)
class UndoableAnimatedList extends StatefulWidget {
  const UndoableAnimatedList({super.key});

  @override
  State<UndoableAnimatedList> createState() => _UndoableAnimatedListState();
}

class _UndoableAnimatedListState extends State<UndoableAnimatedList> {
  final _listKey = GlobalKey<AnimatedListState>();
  final List<String> _items = ['Espresso', 'Croissant', 'Matcha Latte', 'Brioche'];

  void _removeByLabel(String label) {
    final originalIndex = _items.indexOf(label);
    if (originalIndex == -1) return;
    final removed = _items.removeAt(originalIndex);
    final animDuration = MotionDurations.resolve(context, MotionDurations.normal);

    _listKey.currentState?.removeItem(
      originalIndex,
      (context, animation) => SizeTransition(
        sizeFactor: CurvedAnimation(parent: animation, curve: MotionCurves.easeOut),
        child: FadeTransition(opacity: animation, child: ListTile(title: Text(removed))),
      ),
      duration: animDuration,
    );

    ScaffoldMessenger.of(context)
      ..clearSnackBars()
      ..showSnackBar(
        SnackBar(
          duration: MotionDurations.undo, // 6000ms undo window
          content: Text('Removed $removed'),
          action: SnackBarAction(
            label: 'Undo',
            onPressed: () {
              if (_items.contains(removed)) return;
              final restoreIndex = originalIndex.clamp(0, _items.length);
              _items.insert(restoreIndex, removed);
              _listKey.currentState?.insertItem(restoreIndex, duration: animDuration);
            },
          ),
        ),
      );
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedList(
      key: _listKey,
      initialItemCount: _items.length,
      itemBuilder: (context, index, animation) {
        final label = _items[index];
        return SizeTransition(
          sizeFactor: CurvedAnimation(parent: animation, curve: MotionCurves.easeOut),
          child: FadeTransition(
            opacity: animation,
            child: ListTile(
              title: Text(label),
              trailing: IconButton(
                icon: const Icon(Icons.delete_outline),
                tooltip: 'Remove $label',
                onPressed: () => _removeByLabel(label),
              ),
            ),
          ),
        );
      },
    );
  }
}

/// Pattern 11: Accessible Drag-and-Drop with ReorderableListView + Semantics non-drag fallback
class AccessibleSortableTasks extends StatefulWidget {
  const AccessibleSortableTasks({super.key});

  @override
  State<AccessibleSortableTasks> createState() => _AccessibleSortableTasksState();
}

class _AccessibleSortableTasksState extends State<AccessibleSortableTasks> {
  final List<String> _tasks = ['Roast beans', 'Prep pastry tray', 'Open register'];

  void _moveItem(int from, int to) {
    if (to < 0 || to >= _tasks.length) return;
    setState(() {
      final item = _tasks.removeAt(from);
      _tasks.insert(to, item);
    });
  }

  @override
  Widget build(BuildContext context) {
    final disableAnimations = MediaQuery.disableAnimationsOf(context);
    return ReorderableListView.builder(
      shrinkWrap: true,
      itemCount: _tasks.length,
      onReorder: (oldIndex, newIndex) {
        final target = newIndex > oldIndex ? newIndex - 1 : newIndex;
        _moveItem(oldIndex, target);
      },
      proxyDecorator: (child, index, animation) {
        if (disableAnimations) return child;
        return AnimatedBuilder(
          animation: animation,
          builder: (_, inner) => Transform.scale(
            scale: 1.0 + (animation.value * 0.02),
            child: Material(elevation: 6 * animation.value, borderRadius: BorderRadius.circular(12), child: inner),
          ),
          child: child,
        );
      },
      itemBuilder: (context, index) {
        final task = _tasks[index];
        return Semantics(
          key: ValueKey(task),
          customSemanticsActions: {
            if (index > 0)
              const CustomSemanticsAction(label: 'Move up'): () => _moveItem(index, index - 1),
            if (index < _tasks.length - 1)
              const CustomSemanticsAction(label: 'Move down'): () => _moveItem(index, index + 1),
          },
          child: ListTile(
            title: Text(task),
            trailing: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                IconButton(
                  icon: const Icon(Icons.arrow_upward),
                  tooltip: 'Move up',
                  onPressed: index > 0 ? () => _moveItem(index, index - 1) : null,
                ),
                IconButton(
                  icon: const Icon(Icons.arrow_downward),
                  tooltip: 'Move down',
                  onPressed: index < _tasks.length - 1 ? () => _moveItem(index, index + 1) : null,
                ),
              ],
            ),
          ),
        );
      },
    );
  }
}
```

> See [examples/mobile-flutter-rn-motion.md](../examples/mobile-flutter-rn-motion.md) for the complete Flutter motion screen.

---

## 5. React Native / Expo (`react-native-reanimated` + `react-native-gesture-handler`)

Run all interactive motion on the native UI thread using Reanimated worklets (`useSharedValue`, `useAnimatedStyle`, `withSpring`). `withSpring` is interruptible by default—starting a new spring mid-flight preserves live velocity automatically.

### 5A. Canonical Motion Tokens & Reduced-Motion Hook (`motionTokens.ts`)

```ts
import { useEffect, useState } from "react";
import { AccessibilityInfo, Platform, type TextStyle } from "react-native";
import { Easing, useReducedMotion } from "react-native-reanimated";

export const MOTION_DURATIONS = {
  instant: 0,
  press: 100,
  fast: 150,
  normal: 220,
  emphasis: 300,
  undo: 6000, // Reversible undo bar timeout
} as const;

export const MOTION_EASINGS = {
  out: Easing.bezier(0.22, 1, 0.36, 1),
  inOut: Easing.bezier(0.45, 0, 0.55, 1),
  spring: Easing.bezier(0.34, 1.56, 0.64, 1),
  overshoot: Easing.bezier(0.175, 0.885, 0.32, 1.275),
  snappy: Easing.bezier(0.2, 0, 0, 1),
} as const;

export const MOTION_SPRINGS = {
  snappy: { stiffness: 500, damping: 35, mass: 0.8 },
  gentle: { stiffness: 300, damping: 30, mass: 1.0 },
  bouncy: { stiffness: 420, damping: 22, mass: 0.9 },
} as const;

export const TABULAR_NUMBER_STYLE: TextStyle = {
  fontVariant: ["tabular-nums"],
  ...(Platform.OS === "android" ? { includeFontPadding: false } : null),
};

/** Combines Reanimated UI-thread reduced-motion hook with RN AccessibilityInfo listener */
export function useMotionSafety(): boolean {
  const reanimatedReduced = useReducedMotion();
  const [a11yReduced, setA11yReduced] = useState(false);

  useEffect(() => {
    let mounted = true;
    AccessibilityInfo.isReduceMotionEnabled().then((enabled) => {
      if (mounted) setA11yReduced(enabled);
    });
    const sub = AccessibilityInfo.addEventListener("reduceMotionChanged", setA11yReduced);
    return () => {
      mounted = false;
      sub.remove();
    };
  }, []);

  return reanimatedReduced || a11yReduced;
}
```

### 5B. Interruptible UI-Thread Press, Layout Transitions, RTL Slide, Accessible Gesture Drag & Tabular Counter

```tsx
import React, { useEffect } from "react";
import { I18nManager, Pressable, StyleSheet, Text, View } from "react-native";
import { Gesture, GestureDetector } from "react-native-gesture-handler";
import Animated, {
  FadeIn,
  FadeOut,
  LinearTransition,
  runOnJS,
  useAnimatedStyle,
  useReducedMotion,
  useSharedValue,
  withSpring,
  withTiming,
} from "react-native-reanimated";
import {
  MOTION_DURATIONS,
  MOTION_EASINGS,
  MOTION_SPRINGS,
  TABULAR_NUMBER_STYLE,
} from "./motionTokens";

const AnimatedPressable = Animated.createAnimatedComponent(Pressable);

/** Pattern 1 & 12: UI-Thread Interruptible Tactile Button (scale 0.97, snappy spring) */
export function TactilePressButton({
  label,
  onPress,
}: {
  label: string;
  onPress: () => void;
}) {
  const reduceMotion = useReducedMotion();
  const scale = useSharedValue(1);

  const animatedStyle = useAnimatedStyle(() => ({
    transform: [{ scale: scale.value }],
  }));

  return (
    <AnimatedPressable
      onPress={onPress}
      onPressIn={() => {
        scale.value = reduceMotion ? 1 : withSpring(0.97, MOTION_SPRINGS.snappy);
      }}
      onPressOut={() => {
        scale.value = reduceMotion ? 1 : withSpring(1, MOTION_SPRINGS.snappy);
      }}
      style={[styles.button, animatedStyle]}
      accessibilityRole="button"
    >
      <Text style={styles.buttonText}>{label}</Text>
    </AnimatedPressable>
  );
}

/** Pattern 10 (Animated Sorting) & Pattern 4 (Expanding Cards) via LinearTransition.springify() */
export function SortableCardRow({
  title,
  metric,
  expanded,
  onToggle,
}: {
  title: string;
  metric: string;
  expanded: boolean;
  onToggle: () => void;
}) {
  const reduceMotion = useReducedMotion();
  const layoutAnim = reduceMotion
    ? undefined
    : LinearTransition.springify()
        .stiffness(MOTION_SPRINGS.gentle.stiffness)
        .damping(MOTION_SPRINGS.gentle.damping)
        .mass(MOTION_SPRINGS.gentle.mass);

  return (
    <Animated.View layout={layoutAnim} style={styles.card}>
      <Pressable onPress={onToggle} style={styles.rowBetween}>
        <Text style={styles.cardTitle}>{title}</Text>
        {/* Pattern 3: Strictly tabular-nums for live/rolling metrics */}
        <Text style={[styles.metricText, TABULAR_NUMBER_STYLE]}>{metric}</Text>
      </Pressable>
      {expanded && (
        <Animated.View
          entering={reduceMotion ? undefined : FadeIn.duration(MOTION_DURATIONS.fast)}
          exiting={reduceMotion ? undefined : FadeOut.duration(MOTION_DURATIONS.fast)}
          style={styles.expandedBody}
        >
          <Text style={styles.caption}>Origin-anchored expansion details settle calmly.</Text>
        </Animated.View>
      )}
    </Animated.View>
  );
}

/** Pattern 9: RTL-Aware Slide Direction (I18nManager.isRTL flips horizontal slide vector) */
export function RtlSlideStep({
  step,
  direction,
  children,
}: {
  step: number;
  direction: 1 | -1;
  children: React.ReactNode;
}) {
  const reduceMotion = useReducedMotion();
  const dirSign = I18nManager.isRTL ? -1 : 1;
  const offsetX = useSharedValue(0);
  const opacity = useSharedValue(1);

  useEffect(() => {
    if (reduceMotion) {
      offsetX.value = 0;
      opacity.value = 1;
      return;
    }
    offsetX.value = direction * dirSign * 28;
    opacity.value = 0;
    offsetX.value = withTiming(0, { duration: MOTION_DURATIONS.normal, easing: MOTION_EASINGS.out });
    opacity.value = withTiming(1, { duration: MOTION_DURATIONS.fast, easing: MOTION_EASINGS.out });
  }, [step, direction, dirSign, reduceMotion, offsetX, opacity]);

  const animatedStyle = useAnimatedStyle(() => ({
    opacity: opacity.value,
    transform: [{ translateX: offsetX.value }],
  }));

  return <Animated.View style={animatedStyle}>{children}</Animated.View>;
}

/**
 * Pattern 11: Gesture.Pan() UI-Thread Drag Row + Mandatory Non-Drag Accessibility Fallback
 */
export function AccessibleDraggableRow({
  label,
  rowHeight = 56,
  canMoveUp,
  canMoveDown,
  onMoveByDelta,
}: {
  label: string;
  rowHeight?: number;
  canMoveUp: boolean;
  canMoveDown: boolean;
  onMoveByDelta: (deltaSlots: number) => void;
}) {
  const reduceMotion = useReducedMotion();
  const translateY = useSharedValue(0);
  const isDragging = useSharedValue(false);

  const panGesture = Gesture.Pan()
    .onBegin(() => {
      isDragging.value = true;
    })
    .onUpdate((e) => {
      translateY.value = e.translationY;
    })
    .onEnd((e) => {
      const slotDelta = Math.round(e.translationY / rowHeight);
      if (slotDelta !== 0) {
        runOnJS(onMoveByDelta)(slotDelta);
      }
      translateY.value = reduceMotion
        ? 0
        : withSpring(0, { ...MOTION_SPRINGS.gentle, velocity: e.velocityY });
      isDragging.value = false;
    })
    .onFinalize(() => {
      isDragging.value = false;
    });

  const dragStyle = useAnimatedStyle(() => ({
    zIndex: isDragging.value ? 20 : 1,
    transform: [
      { translateY: translateY.value },
      { scale: isDragging.value && !reduceMotion ? 1.02 : 1 },
    ],
  }));

  return (
    <GestureDetector gesture={panGesture}>
      <Animated.View
        style={[styles.card, styles.rowBetween, dragStyle]}
        accessible
        accessibilityLabel={label}
        accessibilityActions={[
          ...(canMoveUp ? [{ name: "moveUp", label: "Move item up" }] : []),
          ...(canMoveDown ? [{ name: "moveDown", label: "Move item down" }] : []),
        ]}
        onAccessibilityAction={(event) => {
          if (event.nativeEvent.actionName === "moveUp") onMoveByDelta(-1);
          if (event.nativeEvent.actionName === "moveDown") onMoveByDelta(1);
        }}
      >
        <Text style={styles.cardTitle}>{label}</Text>
        <View style={styles.a11yControls}>
          <Pressable
            disabled={!canMoveUp}
            onPress={() => onMoveByDelta(-1)}
            accessibilityLabel={`Move ${label} up`}
            style={styles.reorderBtn}
          >
            <Text>↑</Text>
          </Pressable>
          <Pressable
            disabled={!canMoveDown}
            onPress={() => onMoveByDelta(1)}
            accessibilityLabel={`Move ${label} down`}
            style={styles.reorderBtn}
          >
            <Text>↓</Text>
          </Pressable>
        </View>
      </Animated.View>
    </GestureDetector>
  );
}

const styles = StyleSheet.create({
  button: {
    minHeight: 44,
    paddingHorizontal: 20,
    borderRadius: 999,
    backgroundColor: "#0F172A",
    alignItems: "center",
    justifyContent: "center",
  },
  buttonText: { color: "#FFFFFF", fontWeight: "600", fontSize: 15 },
  card: { backgroundColor: "#FFFFFF", borderRadius: 16, padding: 16 },
  rowBetween: { flexDirection: "row", alignItems: "center", justifyContent: "space-between" },
  cardTitle: { fontSize: 15, fontWeight: "600", color: "#0F172A" },
  metricText: { fontSize: 16, fontWeight: "700", color: "#0F172A" },
  expandedBody: { marginTop: 8 },
  caption: { fontSize: 12, color: "#475569" },
  a11yControls: { flexDirection: "row", gap: 8 },
  reorderBtn: { minWidth: 44, minHeight: 44, alignItems: "center", justifyContent: "center" },
});
```

> See [examples/mobile-flutter-rn-motion.md](../examples/mobile-flutter-rn-motion.md) for the full React Native / Expo motion screen including exact-index Animated Undo.

---

## 6. Native iOS (SwiftUI) & Android (Jetpack Compose) — 1-Page Quick Reference

| Motion Law / Pattern | Native iOS — SwiftUI (iOS 17+) | Native Android — Jetpack Compose (Material 3) |
| :--- | :--- | :--- |
| **Canonical Springs** (`snappy` / `gentle` / `bouncy`) | `Spring(mass: 0.8, stiffness: 500, damping: 35)` or `.spring(response: 0.25, dampingFraction: 0.875)` (`gentle`: `0.36 / 0.866`; `bouncy`: `0.29 / 0.566`) | `spring(stiffness = 500f, dampingRatio = 0.875f)` (`gentle`: `300f / 0.866f`; `bouncy`: `420f / 0.566f`) |
| **Timing Budget (`<= 300ms`)** | `.easeOut(duration: 0.22)` / `.timingCurve(0.22, 1, 0.36, 1, duration: 0.22)` | `tween(durationMillis = 220, easing = CubicBezierEasing(0.22f, 1f, 0.36f, 1f))` |
| **Button Press (`0.97 / 100ms`)** | Custom `ButtonStyle`: `.scaleEffect(configuration.isPressed ? 0.97 : 1.0)` + `.animation(.spring(response: 0.2, dampingFraction: 0.88), value: isPressed)` | `interactionSource.collectIsPressedAsState()` + `animateFloatAsState(if (pressed) 0.97f else 1f, spring(500f, 0.875f))` + `Modifier.graphicsLayer { scaleX = s; scaleY = s }` |
| **Sliding Tab Indicator & Expanding Cards** | `.matchedGeometryEffect(id: "tabPill", in: namespace)` inside `withAnimation(.spring(...))` | `SharedTransitionLayout` + `Modifier.sharedElement(...)` / `Modifier.sharedBounds(...)` |
| **Expanding Buttons & Size Morph** | `withAnimation(.spring(response: 0.36, dampingFraction: 0.866)) { expanded.toggle() }` | `Modifier.animateContentSize(animationSpec = spring(stiffness = 300f, dampingRatio = 0.866f))` |
| **Rolling Number Counter (`tabular-nums`)** | `Text("\(count)").monospacedDigit().contentTransition(.numericText())` inside `withAnimation` | `AnimatedContent(targetState = count)` + `TextStyle(fontFeatureSettings = "tnum")` |
| **Icon Morphing** | `Image(systemName: icon).contentTransition(.symbolEffect(.replace))` / `.symbolEffect(.bounce, value: trigger)` | `AnimatedImageVector.animatedVectorResource(...)` + `rememberAnimatedVectorPainter(...)` |
| **Animated Sorting & Undo (Exact Slot)** | `withAnimation(.spring(...)) { items.insert(removed, at: originalIndex) }` inside `ForEach` | `LazyColumn` + `Modifier.animateItem(placementSpec = spring(stiffness = 300f, dampingRatio = 0.866f))` + `list.add(originalIndex, removed)` |
| **RTL-Aware Slide Direction** | `@Environment(\.layoutDirection) var dir` (`let sign: CGFloat = dir == .rightToLeft ? -1 : 1`) + `.transition(.asymmetric(...))` | `val isRtl = LocalLayoutDirection.current == LayoutDirection.Rtl` + `AnimatedContent(transitionSpec = { slideInHorizontally { it * dirSign } togetherWith slideOutHorizontally { -it * dirSign } })` |
| **Interruptible Motion** | Native by default in `withAnimation` & `Animatable` (in-flight velocity retargeted automatically) | Native by default in `animate*AsState` & `Animatable.animateTo` (suspends/cancels cleanly on new target) |
| **Reduced-Motion Guard** | `@Environment(\.accessibilityReduceMotion) var reduceMotion` (swap spatial moves for `.opacity` or `nil`) | Read `Settings.Global.getFloat(context.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) == 0f` (swap spatial transitions for `fadeIn`/`snap()`) |

### Minimal Native Idiom Snippets

```swift
// SwiftUI — Shared Tab Pill + Numeric Counter + RTL + Reduced Motion
struct MotionQuickRefView: View {
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Environment(\.layoutDirection) private var layoutDirection
    @Namespace private var tabNS
    @State private var selectedTab = 0
    @State private var total = 12480

    var body: some View {
        VStack(spacing: 16) {
            Text("$\(total)")
                .font(.system(size: 36, weight: .bold))
                .monospacedDigit()
                .contentTransition(reduceMotion ? .identity : .numericText())

            HStack(spacing: 4) {
                ForEach(0..<3, id: \.self) { idx in
                    Button("Tab \(idx + 1)") {
                        withAnimation(reduceMotion ? .none : .spring(response: 0.25, dampingFraction: 0.875)) {
                            selectedTab = idx
                        }
                    }
                    .padding(.horizontal, 14).padding(.vertical, 8)
                    .background {
                        if selectedTab == idx {
                            Capsule().fill(.tint.opacity(0.18))
                                .matchedGeometryEffect(id: "tabPill", in: tabNS)
                        }
                    }
                }
            }
        }
    }
}
```

```kotlin
// Jetpack Compose — Expanding Chip + Tabular Counter + RTL-Aware AnimatedContent + Reduced Motion
@Composable
fun MotionQuickRef(step: Int, count: Int, reducedMotion: Boolean) {
    val isRtl = LocalLayoutDirection.current == LayoutDirection.Rtl
    val dirSign = if (isRtl) -1 else 1
    val gentleSpring = spring<IntOffset>(stiffness = 300f, dampingRatio = 0.866f)

    Column(modifier = Modifier.animateContentSize(spring(stiffness = 300f, dampingRatio = 0.866f))) {
        Text(
            text = "$$count",
            style = MaterialTheme.typography.displaySmall.copy(fontFeatureSettings = "tnum"),
        )
        AnimatedContent(
            targetState = step,
            transitionSpec = {
                if (reducedMotion) {
                    fadeIn(tween(150)) togetherWith fadeOut(tween(150))
                } else {
                    (slideInHorizontally(gentleSpring) { it / 4 * dirSign } + fadeIn(tween(150))) togetherWith
                        (slideOutHorizontally(gentleSpring) { -it / 4 * dirSign } + fadeOut(tween(150)))
                }
            },
            label = "rtl-step",
        ) { target ->
            Text("Step $target")
        }
    }
}
```
