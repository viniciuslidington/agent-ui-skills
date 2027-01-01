# Performance, Accessibility Guardrails & 100-Point Audit Rubric

Page transitions sit on the critical path of every navigation. A single
mistake—a stuck overlay, a 1.5s curtain, abandoned keyboard focus, or an
unthrottled SVG displacement filter—turns a creative flourish into a broken
site. Enforce these non-negotiables before shipping.

---

## 1. Forbidden Page Transition Anti-Patterns

| # | Anti-Pattern | Why It Breaks UX / Perf | Exact Fix & Rule ID |
| :-: | :--- | :--- | :--- |
| 1 | **Trapped Behind a Slow Curtain (`> 950ms`)** | Users wait over a second on every click just to read content, destroying perceived speed and conversion. | Keep total cover + swap + reveal `<= 900ms` (`480ms–650ms` for SaaS/marketing). (`pt-duration-budget`) |
| 2 | **Missing `prefers-reduced-motion` Guard** | Full-screen wipes, arcs, and liquid warps trigger vestibular discomfort for motion-sensitive users. | Wrap `@view-transition` in `@media (prefers-reduced-motion: no-preference)`, disable overlays/filters on `reduce`, and fall back to instant swap or `120ms` opacity fade. (`pt-reduced-motion`) |
| 3 | **Unguarded `document.startViewTransition()`** | Throws `TypeError` in unsupported browsers or WebViews, breaking navigation entirely! | Always feature-detect `if (!document.startViewTransition)` and fall back cleanly to immediate DOM update. (`pt-vt-fallback`) |
| 4 | **Abandoned Keyboard Focus in SPAs** | Screen reader and keyboard users stay stranded on a removed link or stale header after route swap. | Shift focus programmatically to incoming `main h1` or `<main tabindex="-1">` after `transition.finished` / reveal. (`pt-focus-routing`) |
| 5 | **Stuck Overlay / Deadlocked Rapid Clicks** | Double-clicking links or a rejected route promise leaves `.pt-overlay` with `pointer-events: auto`, freezing the entire site! | Use `AbortController` + `try / finally` teardown + safety timeout so `data-state="idle"` and `pointer-events: none` ALWAYS restore. (`pt-overlay-cleanup`) |
| 6 | **Layout-Thrashing Curtain Animations** | Animating `top`, `left`, `width`, `height`, or `transition: all` drops mobile frames below 30fps. | Animate strictly `transform`, `opacity`, `clip-path`, or `mask-image`. (`pt-layout-thrash`) |
| 7 | **Permanent SVG Displacement Filters (`Liquid Type`)** | Leaving `filter: url(#pt-liquid-filter)` on headings or applying it to `<body>` causes blurry text and severe GPU raster stalls. | Scope strictly to the display headline container during active swap only, reset `scale="0"` and `filter: none` on finish, and skip under reduced motion. (`pt-svg-filter-guard`) |
| 8 | **Hijacking Native Link Modifiers** | Blocking `Cmd+Click`, `Ctrl+Click`, middle-click, `target="_blank"`, or `#hash` links breaks core browser habits. | Early-return on modifier keys, non-primary button, external origin, `download`, or same-page hash anchors. |
| 9 | **Duplicate `view-transition-name` Values** | Having 2+ elements share a `view-transition-name` simultaneously aborts the entire View Transition silently. | Assign dynamic `view-transition-name` only to the clicked source element and clear it in `transition.finished.finally(...)`. |
| 10 | **High-Contrast Strobe Flashing** | Rapid alternating pure-white/pure-black curtains (`> 3` flashes/second) violate **WCAG 2.3.1** seizure safety. | Use smooth single-pass covers (`<= 1` polarity change per click) with moderated luminance contrast. |
| 11 | **Animationend-Only Teardown Deadlock** | Waiting solely on `animationend` / `transitionend` hangs forever when reduced motion disables animations. | Check `element.getAnimations().length === 0` or pair with a deterministic timeout fallback. |
| 12 | **Random Unmatched Transition Style** | Putting `Torn Paper` on a sleek fintech dashboard or `Liquid Type` on a checkout form creates visual dissonance. | Always inspect Site DNA first and validate via the 3-option interactive prototype ([02-site-matching-and-prototyping.md](02-site-matching-and-prototyping.md)). |

---

## 2. 100-Point Page Transition Scoring Rubric

Evaluate production implementations across **6 weighted dimensions** (weights
sum to **100**; ship threshold: **`>= 85/100`** with **0 Hard-Fail blockers**):

| Dimension | Weight | Criteria for Full Points |
| :--- | :---: | :--- |
| **1. Timing & Pacing** | **20** | Total transition `<= 900ms` (`<= 650ms` for SaaS); non-linear cinematic easing; route swaps cleanly at peak cover/morph with zero flash of unstyled content. |
| **2. Reduced-Motion & Seizure Safety** | **20** | `@media (prefers-reduced-motion: no-preference)` or `reduce` cleanly collapses spatial movement to instant/`120ms` opacity fade; zero strobe flashing (WCAG 2.3.1). |
| **3. Focus, Scroll & Link Integrity** | **15** | Incoming `h1`/`<main tabindex="-1">` receives focus after swap; Cmd/Ctrl/middle-click & external links untouched; scroll resets cleanly on forward nav. |
| **4. Compositor & GPU Performance** | **15** | Strictly `transform`/`opacity`/`clip-path`/`mask-image`; zero `transition: all` or layout thrash; SVG filters (`Liquid Type`) detached at rest; pre-feathered blobs (`Gradient Melt`). |
| **5. Fallback & Interruption Safety** | **15** | Feature-detected `document.startViewTransition`; rapid clicks abort/recover cleanly; `try/finally` guarantees `.pt-overlay` returns to `pointer-events: none`. |
| **6. Brand Fit & Prototype Validation** | **15** | Transition skin matches site palette/typography/polarity and was validated against the 3-option prototype (or explicitly chosen by the user). |
| **Total** | **100** | **Pass: `>= 85/100` · Hard-Fail Blockers below automatically cap score at Fail.** |

### Hard-Fail Blockers (Must Fix Before Shipping)
1. Unguarded `document.startViewTransition()` crashing unsupported browsers.
2. Complete absence of `prefers-reduced-motion` handling on full-viewport transitions.
3. Curtain/overlay remaining `pointer-events: auto` after navigation or rapid click abort.
4. Full-page curtain duration `> 1200ms` trapping every click.
5. Hijacking `Cmd/Ctrl+click`, middle-click, or external URLs.
6. Permanent `feDisplacementMap` left active on `<body>` or resting typography.

---

## 3. Automated CLI Verification (`scripts/audit_transitions.py`)

Run the zero-dependency Python 3 auditor before and after implementing a page
transition:

```bash
python3 scripts/audit_transitions.py <target_path> --platform auto --format markdown
```

### Exact Rule IDs Enforced

| Rule ID | Severity | What It Checks |
| :--- | :---: | :--- |
| `pt-reduced-motion` | ERROR | Verifies `prefers-reduced-motion` (or `useReducedMotion`) is present whenever `@view-transition`, `::view-transition`, `startViewTransition`, or `.pt-overlay` transition code exists. |
| `pt-vt-fallback` | ERROR | Verifies `document.startViewTransition` is feature-detected (`if (!document.startViewTransition)`, `?.`, or `'startViewTransition' in document`). |
| `pt-focus-routing` | WARN | When SPA `startViewTransition` or route curtain transitions exist in JS/TS/TSX/Astro/Svelte/Vue, checks for programmatic focus routing (`focus(` / `tabindex="-1"` / `tabIndex={-1}`). |
| `pt-duration-budget` | WARN / ERROR | Flags transition durations `> 950ms` (WARN) or `> 1200ms` (ERROR) inside page-transition CSS/JS rules (ignores non-transition timers or `transition-ignore`). |
| `pt-layout-thrash` | ERROR / WARN | Flags `transition: all` / `transition-all` (WARN) and animating `width`, `height`, `top`, `left`, `right`, `bottom`, `margin`, or `padding` inside transition keyframes/rules (ERROR). |
| `pt-overlay-cleanup` | WARN | When `.pt-overlay` / curtain `pointer-events: auto` or active overlay state is managed, checks for `pointer-events: none` rest state or `finally` / `idle` cleanup. |
| `pt-svg-filter-guard` | WARN | When `feDisplacementMap` or `feTurbulence` (`Liquid Type`) is present, checks for `prefers-reduced-motion` bypass and `filter: none` / `scale` reset cleanup. |

- **Escape Hatch:** Exclude intentional prototype/demo blocks with inline
  `/* transition-ignore */` / `// transition-ignore`, or wrap multi-line blocks
  with `/* transition-ignore-start */ ... /* transition-ignore-end */` (also
  supported with `//` and `<!-- ... -->` comments).
- **Exit Codes:** `0` (clean, or warnings without `--strict`), `1` (errors, or
  warnings under `--strict`), `2` (missing path / invalid CLI args).
