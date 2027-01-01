# 10 Page Transitions — Complete Engineering Specification

This catalog encodes all **10 creative page transitions** with exact motion
mechanics, compositor-safe web implementation patterns, timing budgets, best
site archetypes, avoid-when guardrails, and reduced-motion fallbacks.

All timings honor the route-transition ceiling (`450ms–900ms` total cover +
swap + reveal). Route swap happens at the visual peak (full cover or mid-morph)
so users never see unstyled flashes or half-mounted layouts.

---

## Quick Comparison Matrix

| # | Slug | Visual Family | Total Budget | Implementation Primitive | Reduced-Motion Strategy |
| :-: | :--- | :--- | :---: | :--- | :--- |
| 1 | `curved-wipe` | Architectural Curtain | `680ms–820ms` | Fixed SVG `<path>` arc curtain (`transform: translateY` + curve flatten) | `120ms` opacity cross-fade |
| 2 | `torn-paper` | Editorial Craft | `720ms–860ms` | SVG jagged paper-edge silhouette mask (`translateY(100% -> 0 -> -100%)`) | `120ms` opacity cross-fade |
| 3 | `block-wipe` | Geometric Grid | `560ms–720ms` | 4–6 staggered rectangular tiles (`transform: scaleY` / `translate3d`) | Instant swap / `120ms` fade |
| 4 | `gradient-melt` | Organic Atmosphere | `700ms–860ms` | Layered blurred radial gradient blobs (`transform` + `opacity` + `scale`) | `150ms` quiet tonal fade |
| 5 | `label-curtain` | Branded Interstitial | `680ms–840ms` | Solid tinted curtain + centered uppercase route label (`WORK`, `ABOUT`) | `120ms` opacity cross-fade |
| 6 | `panel-slide` | Structural Split | `520ms–660ms` | Crisp vertical panel slide + incoming content clip reveal (`::view-transition`) | Instant swap / `120ms` fade |
| 7 | `image-slide` | Media Portal | `540ms–700ms` | Shared `view-transition-name` or inset `clip-path: inset(...)` portal expand | `120ms` cross-fade on image |
| 8 | `stretch-type` | Kinetic Typography | `620ms–780ms` | Condensed display heading slit reveal (`scaleX`/`scaleY` + `clip-path`) | Fade headline in without warp |
| 9 | `soft-wipe` | Atmospheric Gradient | `480ms–640ms` | Wide feathered CSS `mask-image` / luminous gradient sweep upward | `120ms` soft cross-fade |
| 10 | `liquid-type` | Experimental Distortion | `680ms–840ms` | Transient SVG `<feTurbulence>` + `<feDisplacementMap>` horizontal wave warp | Disable SVG filter; `120ms` fade |

---

## 1. Curved Wipe (`curved-wipe`)

- **Visual Family:** Architectural Curtain
- **Motion Mechanics:** A solid dark (or brand-deep) curtain sweeps upward from
  the bottom edge with a smooth convex upward-bowing arc along its leading edge.
  As the curtain fills the viewport, the arc flattens smoothly into a full
  cover, displays an optional minimal route bullet (`• Work`), swaps the route,
  and sweeps upward off the top edge with a subtle trailing curve to unveil the
  incoming page.
- **Timing & Easing:** Cover `340ms` (`--pt-ease-expo-in-out`), hold `80ms`,
  reveal `360ms` (`--pt-ease-out-quart`). Total: `~780ms`.
- **Technical Recipe:**
  - Render a fixed full-viewport overlay (`pointer-events: none` at rest)
    containing an `<svg viewBox="0 0 100 100" preserveAspectRatio="none">` whose
    top `<path>` morphs from `M0,100 Q50,72 100,100 L100,100 L0,100 Z` to
    `M0,0 Q50,0 100,0 L100,100 L0,100 Z` (or translate an overshot curved SVG
    cap with pure GPU `transform: translate3d(0, ..., 0)` for guaranteed 60/120fps
    on mobile Safari).
- **Best Site Fit:** Personal portfolios, freelance designer/developer sites,
  boutique product studios, light-to-dark and dark-to-light transitions.
- **Avoid When:** High-frequency utility dashboards, search results, or
  e-commerce pagination where users click rapidly.

---

## 2. Torn Paper (`torn-paper`)

- **Visual Family:** Editorial Craft
- **Motion Mechanics:** A matte charcoal or warm paper-toned curtain featuring
  an organic, hand-torn jagged upper edge rises vertically from the bottom
  across the layout until the screen is solidly covered, performs the route
  swap, and lifts away cleanly to unveil the next editorial spread.
- **Timing & Easing:** Cover `360ms` (`--pt-ease-expo-in-out`), hold `80ms`,
  reveal `380ms` (`--pt-ease-out-quart`). Total: `~820ms`.
- **Technical Recipe:**
  - Build a fixed container (`height: 118dvh`) with an inline `<svg>` ragged
    top silhouette (`height: 12dvh`, seamless fill into the solid lower body)
    and animate strictly with `transform: translate3d(0, 100%, 0)` →
    `translate3d(0, -6%, 0)` → `translate3d(0, -118%, 0)`.
  - Optional subtle SVG noise texture (`opacity: 0.04`) on the curtain body for
    tactile print feel without heavy blur cost.
- **Best Site Fit:** Editorial magazines, print-inspired portfolios, book/art
  showcases, artisan coffee/food/craft brands, serif-heavy layouts.
- **Avoid When:** Minimalist tech SaaS, fintech, or clinical/precision tools
  where jagged organic shapes clash with the brand voice.

---

## 3. Block Wipe (`block-wipe`)

- **Visual Family:** Geometric Grid
- **Motion Mechanics:** 4–6 crisp rectangular blocks (matching the incoming
  canvas or brand contrast color) sweep across the viewport in staggered
  horizontal/vertical segments—optionally with one offset or angled lead block—
  slicing away the outgoing page and retracting to expose a structured grid or
  header layout underneath.
- **Timing & Easing:** Cover `300ms` (`--pt-ease-expo-in-out`, `30ms–45ms`
  per-block stagger capped at `<= 160ms`), swap, reveal `320ms`
  (`--pt-ease-out-quart`). Total: `~660ms`.
- **Technical Recipe:**
  - CSS Grid overlay (`grid-template-columns: repeat(5, 1fr)` or asymmetric
    mosaic) with child `.pt-block` elements animated exclusively via
    `transform: scaleY(0) -> scaleY(1)` (changing `transform-origin` from
    `bottom` on cover to `top` on reveal) or `translate3d`.
- **Best Site Fit:** Swiss/brutalist design systems, animation/film studios,
  media grids, architecture firms, bold high-contrast black/white/red sites.
- **Avoid When:** Soft wellness brands, delicate romantic/luxury typography, or
  sites with heavy rounded glass aesthetics.

---

## 4. Gradient Melt (`gradient-melt`)

- **Visual Family:** Organic Atmosphere
- **Motion Mechanics:** Layered multi-tone organic color blobs (pulled directly
  from the site's palette—never generic rainbow neon) bloom and drift smoothly
  across the viewport, melting over the outgoing dark/light scene into a soft
  atmospheric veil before dissolving outward to reveal the incoming page.
- **Timing & Easing:** Cover `380ms` (`--pt-ease-soft`), hold `60ms`, reveal
  `400ms` (`--pt-ease-out-quart`). Total: `~840ms`.
- **Technical Recipe:**
  - Compose 3 pre-feathered `radial-gradient` layers (avoiding live
    `filter: blur(80px)` on full-viewport layers, which wrecks mobile GPU fill
    rate!) and animate `transform: translate3d(...) scale(...)` + `opacity` with
    smooth overlapping alpha fades.
- **Best Site Fit:** Creative agencies, AI & music/audio products, brand
  storytelling microsites, modern dark-mode experiential sites.
- **Avoid When:** Ultra-minimal monochrome grids, dense B2B tables, or sites
  that require crisp architectural edges.

---

## 5. Label Curtain (`label-curtain`)

- **Visual Family:** Branded Interstitial
- **Motion Mechanics:** A calm, full-screen solid tinted curtain (soft
  periwinkle, warm stone, or signature brand tint) glides cleanly over the page,
  centers an uppercase destination route label (`WORK`, `STUDIO`, `CONTACT`)
  with a tight upward text reveal, holds briefly so the user registers the
  destination, and slides away to expose the incoming page.
- **Timing & Easing:** Cover `320ms`, label pop `120ms` (`--pt-ease-out-quart`),
  reveal `340ms` (`--pt-ease-expo-in-out`). Total: `~780ms`.
- **Technical Recipe:**
  - Curtain layer translates with `translate3d(0, 100%, 0) -> 0 -> -100%`; the
    centered route label (`aria-hidden="true"`, since actual focus & route
    announcement happen on incoming `<h1>`) animates via `translateY(16px) -> 0`
    and `opacity: 0 -> 1` inside an `overflow: hidden` mask.
- **Best Site Fit:** Digital agencies, clear multi-section brand websites
  (`Home / Work / About / Contact`), narrative case-study sites.
- **Avoid When:** Sites with long, cryptic URLs or deep nested sub-pages where
  a 1–2 word uppercase route label does not make sense.

---

## 6. Panel Slide (`panel-slide`)

- **Visual Family:** Structural Split
- **Motion Mechanics:** A crisp opaque panel matching the incoming page canvas
  slides vertically upward from the bottom edge over a dimmed/receding outgoing
  hero, overtaking the viewport and smoothly unmasking the incoming index
  heading, metadata rows, or catalog table.
- **Timing & Easing:** `520ms–640ms` single continuous motion
  (`--pt-ease-expo-in-out`)—no separate cover/reveal pause needed!
- **Technical Recipe:**
  - Ideal native **View Transitions API** candidate:
    - `::view-transition-old(root)`: subtle scale-down (`1 -> 0.96`) + dim
      (`opacity: 1 -> 0.45`) + gentle upward drift (`-4%`).
    - `::view-transition-new(root)`: slides in cleanly from `translateY(100%)`
      to `translateY(0)` with a crisp subtle top shadow (`z-index` above old).
- **Best Site Fit:** Industrial/hardware design studios, index/archive sites,
  minimalist SaaS marketing pages, product catalogs, case-study lists.
- **Avoid When:** Peer horizontal tab flows where horizontal `Slide Direction`
  (`ui-motion-craft`) communicates spatial order better.

---

## 7. Image Slide (`image-slide`)

- **Visual Family:** Media Portal
- **Motion Mechanics:** An inset rectangular image frame slides horizontally and
  expands across the hero canvas, acting as a seamless visual portal that swaps
  full-bleed photography or architectural imagery while the headline and caption
  cross-fade crisply over the image.
- **Timing & Easing:** `560ms–680ms` (`--pt-ease-expo-in-out`).
- **Technical Recipe:**
  - **Best native path (SPA View Transitions):** Give the clicked card/hero
    image and incoming full-bleed hero the same unique `view-transition-name:
    hero-media` (cleaned up on `transition.finished`), paired with
    `::view-transition-old(hero-media), ::view-transition-new(hero-media) { height: 100%; object-fit: cover; }`.
  - **Fallback / Route-level portal:** Animate `clip-path: inset(14% 20% 14% 20% round 12px)`
    expanding to `inset(0% 0% 0% 0% round 0px)` combined with `translate3d`
    horizontal glide.
- **Best Site Fit:** Architecture studios, photography portfolios, luxury
  hospitality/real estate, editorial fashion, visual case-study hubs.
- **Avoid When:** Text-only documentation, dashboards, or routes that do not
  feature strong hero imagery on both outgoing and incoming views.

---

## 8. Stretch Type (`stretch-type`)

- **Visual Family:** Kinetic Typography
- **Motion Mechanics:** Heavy condensed display typography unmasks from narrow
  vertical slit-like slivers and stretches cleanly into bold letterforms against
  a high-contrast matte backdrop, while secondary columns (clients, awards,
  metadata) fade in `60ms` later (*follow-through*).
- **Timing & Easing:** Cover/backdrop settle `260ms`, headline slit-to-full
  reveal `380ms` (`--pt-ease-out-quart`), metadata follow-through `180ms`.
  Total: `~700ms`.
- **Technical Recipe:**
  - Wrap each headline line/word in `overflow: hidden` (or use `clip-path:
    inset(0 100% 0 0)` -> `inset(0 0 0 0)`) combined with compositor-only
    `transform: scaleX(0.28) scaleY(1.35) translateY(24%)` -> `scaleX(1) scaleY(1) translateY(0)`
    using `transform-origin: left bottom`. Never animate `font-stretch` or
    `letter-spacing` on every frame if it triggers line re-wrapping!
- **Best Site Fit:** Type foundries, avant-garde fashion, brutalist/dark
  portfolios, cultural exhibitions, bold poster-driven homepages.
- **Avoid When:** Conventional B2B SaaS, accessibility-first government/health
  portals, or sites using light, delicate body-dominant layouts.

---

## 9. Soft Wipe (`soft-wipe`)

- **Visual Family:** Atmospheric Gradient
- **Motion Mechanics:** A wide, softly feathered luminous gradient edge washes
  upward from the bottom of the frame, dissolving a dark navy/colored hero into
  a bright light page (or vice versa) with zero hard geometric line.
- **Timing & Easing:** `480ms–620ms` single fluid pass (`--pt-ease-soft`).
- **Technical Recipe:**
  - Animate a CSS `mask-image` gradient sweep on `::view-transition-new(root)`
    or an incoming route wrapper using a registered `@property --pt-wipe-pos`
    (with a simple `transform: translateY` feathered overlay gradient fallback
    so even browsers without `@property` animation stay 60fps!):
    - Gradient edge has a generous `25%–32%` transparent-to-opaque feather band
      (`--pt-wipe-feather: 28%`).
- **Best Site Fit:** Modern SaaS & AI studios, design-technology consultancies,
  product launches, sites alternating between dark heroes and light content
  pages.
- **Avoid When:** Brands seeking punchy geometric energy (prefer `Block Wipe`
  or `Curved Wipe`).

---

## 10. Liquid Type (`liquid-type`)

- **Visual Family:** Experimental Distortion
- **Motion Mechanics:** Flared serif or display headlines warp through brief
  horizontal liquid-wave displacement ripples during the handoff between a
  cream/light editorial view and a dark showcase list, snapping crisply back to
  razor-sharp typography as the incoming view settles.
- **Timing & Easing:** Warp ramp-up `260ms`, route swap at peak ripple, settle
  to `scale=0` in `380ms` (`--pt-ease-out-quart`). Total: `~740ms`.
- **Technical Recipe:**
  - Define an off-screen SVG `<filter id="pt-liquid-filter">` containing
    `<feTurbulence type="fractalNoise" baseFrequency="0.012 0.08" numOctaves="1">`
    and `<feDisplacementMap in="SourceGraphic" scale="0" xChannelSelector="R" yChannelSelector="G">`.
  - **Critical GPU Guardrail:** Apply `filter: url(#pt-liquid-filter)` ONLY to
    the headline/hero container (never `<body>` full-page scroll trees!),
    animate `scale` from `0 -> 32 -> 0` via `requestAnimationFrame`, and **set
    `filter: none` immediately on finish** so text stays crisp and GPU memory
    is freed.
  - Under `prefers-reduced-motion: reduce`, skip the SVG filter completely and
    run a clean `120ms` opacity fade.
- **Best Site Fit:** Experimental creative studios, music/culture publications,
  luxury editorial showcases, award-style agency reels.
- **Avoid When:** Low-powered mobile utility apps, text-heavy docs, e-commerce
  checkout flows, or sites requiring strict subtle restraint.
