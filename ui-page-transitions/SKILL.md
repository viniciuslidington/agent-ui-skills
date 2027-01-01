---
name: ui-page-transitions
description: >-
  Audits a website's brand, layout, typography, and routing architecture to
  recommend the 3 best-fitting page transitions from a curated 10-transition
  creative toolkit (Curved Wipe, Torn Paper, Block Wipe, Gradient Melt, Label
  Curtain, Panel Slide, Image Slide, Stretch Type, Soft Wipe, Liquid Type),
  builds an interactive live prototype of those 3 transitions using the site's
  real palette and routes so the user can preview and choose—with an explicit
  option to generate 3 more alternatives from other transition families—and then
  implements the chosen transition in production (View Transitions API, MPA,
  React/Next.js, Astro, Vue/Nuxt, SvelteKit) with reduced-motion and focus
  accessibility. Use when asked to add, suggest, prototype, compare, or refine
  page/route transitions on websites, portfolios, landing sites, or web apps.
  Don't use for component-level micro-interactions (use ui-motion-craft), static
  layout/typography/UX redesign (use ui-ux-polish), native mobile apps, backend
  APIs, or CI/CD scripts.
---

# UI Page Transitions — Site Matcher, 3-Option Prototype & Production Implementer

Never guess a page transition in the dark or bolt a random full-screen wipe onto a
website. Follow a **5-stage consultative workflow**: inspect the real site, score
and propose the **3 best-fitting transitions**, build an **interactive live
prototype of those 3** styled with the site's own palette and routes, let the
user **pick one or request 3 more alternatives from other types**, and only then
implement the selected transition into production with View Transitions API,
reduced-motion, and focus routing.

> **Companion Skills:** Pair with **`ui-ux-polish`** for page structure, 20 UX
> laws, typography, and surface craft, and with **`ui-motion-craft`** for
> component-level micro-interactions (`<= 300ms` button presses, tabs, sorting,
> drag-and-drop, animated undo). `ui-page-transitions` specifically governs
> **route-to-route and page-level transitions** (`450ms–900ms` full-viewport
> choreography).

---

## Quick Routing (Progressive Disclosure)

Read **only** the companion files needed for the current stage and stack:

| Stage / Need | Reference / Asset to Read | Example / Tool |
| :--- | :--- | :--- |
| **All 10 Transitions Technical Spec** | [references/01-transition-catalog.md](references/01-transition-catalog.md) | [examples/transition-prototype-studio.html](examples/transition-prototype-studio.html) |
| **Site Matching & 3-Option Prototype Workflow** | [references/02-site-matching-and-prototyping.md](references/02-site-matching-and-prototyping.md) | [examples/transition-prototype-studio.html](examples/transition-prototype-studio.html) |
| **Framework & View Transitions API Adapters** | [references/03-framework-adapters.md](references/03-framework-adapters.md) · [assets/transition-tokens.css](assets/transition-tokens.css) | [examples/nextjs-react-transition-provider.tsx](examples/nextjs-react-transition-provider.tsx) |
| **Performance, Accessibility & 100pt Rubric** | [references/04-performance-a11y-and-audit.md](references/04-performance-a11y-and-audit.md) · [assets/transition-tokens.json](assets/transition-tokens.json) | [scripts/audit_transitions.py](scripts/audit_transitions.py) |

---

## The 10-Transition Creative Toolkit

Every transition belongs to a distinct visual family so the **Top 3** (and any
**+3 More** batch) always give the user genuinely different creative directions:

| # | Slug / Name | Visual Family | Motion Mechanics | Best Site Fit |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `curved-wipe` **Curved Wipe** | Architectural Curtain | Solid dark/brand curtain rises from bottom with a convex curved top arc, optional brief route dot/label, sweeps up to reveal next page | Creative portfolios, personal studios, product designers |
| 2 | `torn-paper` **Torn Paper** | Editorial Craft | Jagged torn-paper silhouette rises edge-to-edge covering the viewport, then lifts away into the incoming editorial spread | Print/editorial sites, magazines, tactile craft brands, zines |
| 3 | `block-wipe` **Block Wipe** | Geometric Grid | Crisp rectangular blocks sweep across in staggered horizontal/vertical or angled segments, masking old page into grid layout | Brutalist/Swiss grids, studios, architecture, high-contrast media |
| 4 | `gradient-melt` **Gradient Melt** | Organic Atmosphere | Fluid multi-tone color blobs bloom and melt seamlessly across the screen before dissolving into the incoming scene | Creative agencies, audio/music, AI/brand storytelling, vibrant apps |
| 5 | `label-curtain` **Label Curtain** | Branded Interstitial | Full-screen calm tinted curtain glides in, centers an uppercase destination route label (`WORK`, `ABOUT`), then slides away | Agency showcases, multi-section brand sites, clear narrative pacing |
| 6 | `panel-slide` **Panel Slide** | Structural Split | Crisp opaque panel slides vertically upward over a split hero/media canvas, unmasking the incoming index or table view | Design indices, hardware/industrial design, minimal SaaS, catalogs |
| 7 | `image-slide` **Image Slide** | Media Portal | Inset rectangular image frame slides/expands across the hero canvas, acting as a shared photo portal between full-bleed visuals | Architecture, photography, real estate, luxury e-commerce, case studies |
| 8 | `stretch-type` **Stretch Type** | Kinetic Typography | Heavy condensed display letterforms unmask and stretch from narrow vertical slits into bold headings on dark/high-contrast canvas | Type foundries, fashion, avant-garde portfolios, exhibition sites |
| 9 | `soft-wipe` **Soft Wipe** | Atmospheric Gradient | Wide feathered luminous gradient edge washes gently upward with zero hard geometric seam between dark/light scenes | Modern tech/SaaS, AI studios, wellness, sleek light-to-dark transitions |
| 10 | `liquid-type` **Liquid Type** | Experimental Distortion | Flared serif/display typography ripples through horizontal liquid-wave displacement (`feTurbulence`/`feDisplacementMap` or shader) before snapping into the new list | Experimental studios, music/culture, luxury editorial, showcase reels |

---

## Mandatory 5-Stage Interactive Workflow

### Stage 1: Inspect the Target Site (Do Not Skip)
Before suggesting any transition, inspect the user's actual website files (HTML,
CSS/Tailwind tokens, layout/router, and at least 2 real pages/routes):
1. **Extract Real Brand DNA:** Primary canvas light/dark polarity, surface/accent
   colors, display & body font families, headline style, and hero media density.
2. **Identify Routing Architecture:** MPA (`<a>` full page loads), Vanilla SPA,
   Next.js App Router, React Router, Astro (`<ClientRouter />`), Vue/Nuxt, or
   SvelteKit.
3. **Evaluate Brand Tone & Utility Speed:** Fast SaaS/marketing pages need
   crisp `450ms–650ms` wipes (`Soft Wipe`, `Panel Slide`, `Image Slide`);
   editorial/creative portfolios can support expressive `650ms–900ms` curtains
   (`Curved Wipe`, `Torn Paper`, `Label Curtain`, `Gradient Melt`, `Stretch Type`,
   `Liquid Type`).

### Stage 2: Recommend the Top 3 Best-Fitting Transitions
Use the scoring rubric in [references/02-site-matching-and-prototyping.md](references/02-site-matching-and-prototyping.md):
- Select **exactly 3 transitions** from **3 different visual families** (e.g.,
  never propose 3 curtains together—contrast a Curtain/Wipe, a Media/Structural
  Slide, and an Atmospheric or Typographic option when the site allows).
- For each of the 3 recommendations, give a concise **1–2 sentence rationale**
  tied directly to the user's real site (colors, media, typography, route speed).

### Stage 3: Build an Interactive Live Prototype of the Top 3
**Always build a runnable interactive prototype before modifying production
routing** (unless the user explicitly says *"skip prototype and implement X"*):
- Generate a self-contained, zero-dependency HTML prototype file (modeled on
  [examples/transition-prototype-studio.html](examples/transition-prototype-studio.html))
  **skinned with the user's real site colors, typography, brand name, navigation
  links, and realistic Page A → Page B content** (e.g., Home → Work / Pricing /
  Case Study).
- Inside the prototype, let the user:
  - Trigger and replay each of the **3 recommended transitions** live (clicking
    route buttons or a `Replay Transition` trigger).
  - Toggle **Reduced Motion** (`prefers-reduced-motion` preview) and **Speed**
    (`Snappy` / `Balanced` / `Editorial`).
  - Compare all 3 easily in one view and inspect the exact transition feel.
- **Record shown slugs** (`Batch 1: [a, b, c]`) so subsequent batches never
  repeat an already-shown transition.

### Stage 4: Present the Choice + Explicit "+3 More Alternatives" Option
Present the prototype to the user with **4 clear options**:
1. **Choose Option 1** (`<Transition A>`) -> implement in the site.
2. **Choose Option 2** (`<Transition B>`) -> implement in the site.
3. **Choose Option 3** (`<Transition C>`) -> implement in the site.
4. **Generate 3 more examples of other types** -> select **Batch 2** (3 *new*,
   previously unseen transitions from distinct remaining families), update/extend
   the live prototype with those 3 new options, and repeat! (If requested a third
   time, show **Batch 3**: the remaining 4 transitions so all 10 are explorable.)

### Stage 5: Production Implementation & Automated Audit
Once the user selects a transition:
1. Implement it cleanly using [references/03-framework-adapters.md](references/03-framework-adapters.md)
   and tokens from [assets/transition-tokens.css](assets/transition-tokens.css) /
   [assets/transition-tokens.json](assets/transition-tokens.json).
2. Prefer native **View Transitions API** (`document.startViewTransition` for
   SPAs; `@view-transition { navigation: auto; }` inside
   `@media (prefers-reduced-motion: no-preference)` for MPAs) paired with a
   lightweight overlay curtain where geometric/SVG masks (`Curved Wipe`, `Torn
   Paper`, `Label Curtain`, `Block Wipe`, `Gradient Melt`, `Liquid Type`) are
   needed.
3. Enforce every non-negotiable guardrail below, remove any temporary prototype
   files only if the user asks (or keep them neatly outside `src/`), and run the
   automated auditor:

```bash
python3 scripts/audit_transitions.py <target_path> --platform auto --format markdown
```

- **Quality Gate:** Target **`>= 85/100`** with **`0` errors** (`--strict` fails
  on warnings too; `--format json` for structured output).
- **Escape Hatch:** Ignore intentional demo/comparison blocks with
  `/* transition-ignore */` / `// transition-ignore` or ranges
  `/* transition-ignore-start */ ... /* transition-ignore-end */`.

---

## Hard Non-Negotiables (Production Guardrails)

Never ship a page transition that breaks speed, accessibility, or navigation:

- **Timing Budget (`450ms–900ms` total):** Keep total cover + route swap +
  reveal `<= 900ms` (`450ms–650ms` for SaaS/marketing; `650ms–900ms` max for
  editorial/portfolio). Never trap users behind a `> 1200ms` curtain.
- **Reduced Motion Mandatory:** Gate cross-document `@view-transition` and
  spatial page animations behind `@media (prefers-reduced-motion: no-preference)`
  or gracefully collapse `::view-transition-*` and overlay transforms under
  `@media (prefers-reduced-motion: reduce)` to an instant swap or quiet `120ms`
  cross-fade. Never rely on `animationend`/`transitionend` without a timeout or
  `getAnimations().length === 0` bypass.
- **Mandatory Focus Routing (SPAs):** View transitions and curtain overlays do
  not move keyboard focus. After route swap / `transition.finished`, shift focus
  programmatically to the new page `<main>` or `<h1>` (`tabindex="-1"`) and
  restore scroll position (`0, 0` on forward nav; preserved on back nav).
- **Feature Detection & Graceful Degradation:** Always check
  `if (!document.startViewTransition)` before calling `startViewTransition`, and
  ensure rapid repeated clicks cancel or resolve cleanly without locking
  `pointer-events` on a stuck overlay.
- **Compositor-Only & GPU Restraint:** Animate `transform`, `opacity`,
  `clip-path`, and `mask-image` (never `top`/`left`/`width`/`height` or
  `transition: all`). Keep SVG `feDisplacementMap`/`feTurbulence` (`Liquid Type`)
  strictly transient during the transition window and detached at rest. Never
  exceed WCAG 2.3.1 flash limits (`<= 3` light/dark flashes per second).

---

## Final Verification Checklist

- [ ] **Site Inspected:** Brand colors, typography, polarity, and router extracted from real files.
- [ ] **3-Option Prototype Delivered (or skipped by user):** Top 3 from distinct visual families prototyped live with real brand styling + clear option to generate `+3` new types.
- [ ] **Chosen Transition Implemented Cleanly:** Native View Transitions API or framework adapter with feature-detected fallback and clean overlay teardown (`pointer-events: none` at rest).
- [ ] **Accessibility & Timing:** `prefers-reduced-motion` honored, focus routed to incoming heading (`tabindex="-1"`), total duration `<= 900ms`, zero stuck overlays on rapid clicks.
- [ ] **Automated Audit Passed:** `python3 scripts/audit_transitions.py <target>` reports **0 errors** and **`>= 85/100`**.
