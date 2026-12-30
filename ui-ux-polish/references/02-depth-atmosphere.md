# Depth & Atmosphere Specification (Passes 4–6)

Once structure, spacing, and typography are locked ([`01-structure-foundation.md`](./01-structure-foundation.md)), Passes 4–6 eliminate visual flatness by introducing **edge-to-edge spatial immersion**, **calibrated optical glass layers**, and **quiet palette-derived ambient light**. Every recipe below is calibrated for both **Light Mode** and **Dark Mode**, paired with hard accessibility and mobile GPU guardrails.

All tokens referenced here map 1:1 to [`../assets/design-tokens.css`](../assets/design-tokens.css) and [`../assets/design-tokens.json`](../assets/design-tokens.json).

---

## Pass 4: Full-Bleed Hero & Edge-to-Edge Composition

Flat, generic screens trap their primary subject inside a padded, bordered rectangle beneath a solid opaque header bar. Breaking out of that box immediately creates spatial depth and modern native-app polish.

### 4.1 Edge-to-Edge Hero Behind Floating Chrome

When a screen centers on a visual subject—a map, travel route, product render, album cover, weather vista, media canvas, or spatial preview:

1. **Extend to All Top & Horizontal Edges:** Render the hero flush against `inset-inline: 0` and `inset-block-start: 0` (`width: 100%`, zero horizontal card margin, zero top border).
2. **Float Status Bar & Navigation Over the Canvas:** Let the hero bleed *behind* the OS status bar, notch/Dynamic Island, and top navigation controls. Apply `--safe-area-top` padding to the **floating navigation layer**, never as an opaque bar pushing the hero downward.
3. **Dynamic Viewport Height:** Size full-screen or split-hero canvases with `dvh`/`svh` (e.g., `clamp(256px, 44svh, 464px)`) rather than `100vh` so mobile Safari/Chrome address-bar transitions never trigger layout jumps.

### 4.2 Focal Framing & Visual Flow Into Primary Metric / Sheet

Compose the vertical stack so the eye travels naturally without abrupt visual walls:

1. **Upper Optical Focal Zone (Top 35%–55%):** Center the hero's key subject below the top safe-area nav bar (`calc(var(--safe-area-top) + 56px)`) and above the overlapping detail sheet. Avoid putting high-detail faces, pins, or headlines directly behind the status clock or notch.
2. **Continuous Spatial Handoff:** Overlap the primary metric or floating detail sheet slightly over the dissolved bottom edge of the hero (`margin-block-start: calc(var(--space-8) * -1)` or overlapping CSS Grid tracks). The user's gaze glides: **Hero Subject -> Dominant `--text-display` Metric -> Elevated Sheet Details**.

### 4.3 Multi-Stop Smooth Gradient Scrims (Zero Harsh Cut Lines)

A naive two-stop gradient (`linear-gradient(to bottom, transparent 0%, #0b101b 100%)`) produces an obvious optical seam ("Mach band" hard edge) where the gradient meets the solid canvas below.

Always use **3–4 easing-curve color stops** so opacity accelerates organically—and interpolate in `oklab` (`in oklab`) where supported to avoid neutral muddy bands:

| Scrim Token | Purpose | Light Mode Multi-Stop Value | Dark Mode Multi-Stop Value |
| :--- | :--- | :--- | :--- |
| `--ambient-scrim-top` | Protects floating status bar & nav icons over bright/noisy upper hero imagery | `linear-gradient(180deg, rgba(15, 23, 42, 0.42) 0%, rgba(15, 23, 42, 0.18) 45%, rgba(15, 23, 42, 0) 100%)` | `linear-gradient(180deg, rgba(6, 10, 18, 0.62) 0%, rgba(6, 10, 18, 0.26) 48%, rgba(6, 10, 18, 0) 100%)` |
| `--ambient-scrim-bottom` | Dissolves hero seamlessly into `--surface-canvas` behind primary metric & sheet | `linear-gradient(180deg, rgba(244, 247, 251, 0) 0%, rgba(244, 247, 251, 0.35) 38%, rgba(244, 247, 251, 0.82) 74%, rgba(244, 247, 251, 1) 100%)` | `linear-gradient(180deg, rgba(11, 16, 27, 0) 0%, rgba(11, 16, 27, 0.42) 38%, rgba(11, 16, 27, 0.86) 74%, rgba(11, 16, 27, 1) 100%)` |

> **Why `in oklab` over `in oklch` for neutral/alpha fades:** Cartesian `oklab` scales smoothly toward neutral canvas colors without hue drift. Avoid `in oklch` when fading into low-chroma neutrals or `transparent`, as low-chroma polar angles can shift toward unintended pink/magenta hues in some browser engines.

### 4.4 PWA Edge-to-Edge Configuration & Dynamic `theme-color`

For Progressive Web Apps and mobile web apps, pair CSS safe-area tokens with explicit `<head>` metadata so browser chrome and standalone status bars match the hero edge:

```html
<!-- Prevent white FOUC and adapt native scrollbars/controls -->
<meta name="color-scheme" content="light dark">

<!-- Enable edge-to-edge rendering into notch & home-indicator safe areas -->
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">

<!-- iOS standalone PWA translucent status bar over full-bleed hero -->
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">

<!-- Adaptive browser/OS chrome tint matching hero or tonal header band -->
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#e6effa">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0b101b">
```

When switching between routes with distinct hero palettes (e.g., a sunlit map view vs. a dark analytics view), update `<meta name="theme-color">` dynamically to match the top pixel band of the active hero.

### 4.5 Utility & Data-Dense Screen Adaptation (SaaS, Fintech, Admin & Forms)

**Hard Rule:** Never slap decorative stock photography, abstract 3D blobs, or irrelevant banners onto utility, CRUD, settings, checkout, or dense analytics screens. Forced imagery lowers information density and signals amateur "template" design.

Instead, achieve Pass 4 edge-to-edge presence via the **Full-Bleed Tonal Architectural Header Band** (`.full-bleed-hero--tonal`):

| Screen Category | Pass 4 Strategy | Implementation Pattern |
| :--- | :--- | :--- |
| **Visual / Spatial / Consumer** (Maps, Flight/Delivery Tracking, Media, Travel, Commerce, Weather) | **Full-Bleed Visual Hero** | Edge-to-edge photography, interactive map, or product stage flowing behind floating glass nav + multi-stop `--ambient-scrim-bottom` dissolving into `--surface-canvas`. |
| **Utility / Data-Dense** (SaaS Dashboards, Fintech Ledgers, Admin Tables, Settings, Multi-Step Forms, DevTools) | **Full-Bleed Tonal Architectural Header Band** | Edge-to-edge subtle atmospheric band spanning behind the top bar (`--ambient-primary` at 6%–11% fading smoothly into `--surface-canvas`), anchoring the screen title, primary KPI strip, and filters with zero boxed header border. |

```text
UTILITY / SAAS TONAL HEADER ADAPTATION (Zero Decorative Photo Clutter)
┌─────────────────────────────────────────────────────────────────────────┐
│░░░░░ Full-bleed subtle tonal header wash (8–11% palette tint) ░░░░░░░░░░│
│░  Overview / Treasury                        [ Export ]  [ + Transfer ] │
│░                                                                        │
│░  AVAILABLE BALANCE                                                     │
│░  $142,890.40     +4.2% this month                                      │
│▒▒▒▒▒▒▒▒▒▒▒▒▒ Smooth fade into --surface-canvas (no hard line) ▒▒▒▒▒▒▒▒▒▒│
│                                                                         │
│  ┌──────────────────────┐  ┌──────────────────────┐  ┌────────────────┐ │
│  │  Clean elevated KPI  │  │  Clean elevated KPI  │  │  Pending (3)   │ │
│  └──────────────────────┘  └──────────────────────┘  └────────────────┘ │
│  Clean borderless/hairline ledger rows below...                         │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Pass 5: Layered Glass & Elevation — Float Details on Top

Translucent glass establishes physical z-axis hierarchy: users immediately understand that floating navigation buttons, status pills, and bottom sheets hover *above* the hero or ambient canvas. Glass works only when optically calibrated—never milky, never muddy, and never illegible.

### 5.1 Calibrated Light Mode & Dark Mode Glass Recipes

Every glass layer combines **five coordinated optical properties**: translucent fill, backdrop blur + saturation boost, 1px perimeter border, top-edge specular catch-light, and diffused color-tinted shadow.

| Token | Light Mode (RGBA & OKLCH) | Dark Mode (RGBA & OKLCH) | Optical Purpose |
| :--- | :--- | :--- | :--- |
| `--glass-bg` | `rgba(255, 255, 255, 0.72)`<br>`oklch(100% 0 0 / 0.72)` | `rgba(20, 24, 34, 0.62)`<br>`oklch(21.0% 0.021 267.6 / 0.62)` | Base floating glass for nav pills, status badges, floating toolbars |
| `--glass-bg-elevated` | `rgba(255, 255, 255, 0.86)`<br>`oklch(100% 0 0 / 0.86)` | `rgba(26, 33, 48, 0.78)`<br>`oklch(24.8% 0.030 264.9 / 0.78)` | High-legibility glass for primary detail sheets, modals, or busy hero backdrops |
| `--glass-border` | `rgba(255, 255, 255, 0.35)`<br>`oklch(100% 0 0 / 0.35)` | `rgba(255, 255, 255, 0.14)`<br>`oklch(100% 0 0 / 0.14)` | Crisp 1px perimeter refraction separating glass from backdrop |
| `--glass-specular` | `rgba(255, 255, 255, 0.75)`<br>`oklch(100% 0 0 / 0.75)` | `rgba(255, 255, 255, 0.22)`<br>`oklch(100% 0 0 / 0.22)` | Directional overhead top-edge rim highlight (`inset 0 1px 0`) |
| `--glass-blur` | `16px` | `16px` | Optical frost diffusion smoothing high-frequency background detail |
| `--glass-saturate` | `140%` | `140%` | Restores vibrancy lost when Gaussian blur averages colors toward gray |
| `--glass-shadow` | `0 12px 32px -8px rgba(15, 35, 66, 0.12),`<br>`0 2px 8px -2px rgba(15, 35, 66, 0.06)` | `0 18px 42px -10px rgba(3, 8, 20, 0.58),`<br>`0 4px 12px -2px rgba(3, 8, 20, 0.36)` | Dual-layer color-tinted ambient + contact shadow (never neutral gray `#000`) |

```css
.glass-surface {
  background-color: var(--glass-bg);
  -webkit-backdrop-filter: blur(var(--glass-blur)) saturate(var(--glass-saturate));
  backdrop-filter: blur(var(--glass-blur)) saturate(var(--glass-saturate));
  border: 1px solid var(--glass-border);
  box-shadow: inset 0 1px 0 var(--glass-specular), var(--glass-shadow);
}
```

> **Light Mode Boundary Tip:** When a Light Mode glass panel floats over a very pale canvas rather than a colored hero, the `rgba(255, 255, 255, 0.35)` inner highlight is paired with the `0 2px 8px -2px rgba(15, 35, 66, 0.06)` contact shadow so the outer perimeter remains crisp without needing a dark gray box outline.

### 5.2 Where to Use vs. Never Use Glass (Decision Matrix)

| Use Glass Here (High Optical Value) | Never Use Glass Here (Optical & UX Failure) |
| :--- | :--- |
| Floating top navigation buttons (`Back`, `Close`, `⋯`) over a full-bleed hero | **Glass-on-glass nesting:** Never put a blurred glass card inside another glass sheet. Inner children must use borderless spacing or subtle opaque/flat tonal fills. |
| Live status pills & floating telemetry badges (`On Time`, `Live`, `12 min`) | **Dense forms & multi-input settings:** Translucent form fields hurt focus, fail boundary contrast, and cause eye fatigue. Use solid `--surface-elevated`. |
| Primary bottom sheets & drawers overlapping maps, media, or ambient washes | **Long-form prose (> 2 paragraphs):** Reading extended copy over shifting blurred imagery triggers cognitive strain. |
| Floating bottom tab bars, media mini-players, and command palettes | **High-density data tables & scrolling feeds (10+ cards):** Destroys scan legibility and saturates mobile GPU compositors. |
| Transient overlays (toasts, popovers, contextual toolbars) | **Over flat, featureless solid backgrounds:** If there is no hero imagery or Pass 6 ambient light behind the panel, blur computes nothing useful—use `--surface-elevated`. |

### 5.3 WCAG AA Contrast Guardrails Over Glass

Translucency never excuses low contrast. Every foreground element resting on glass must pass WCAG 2.1 AA against the **worst-case background pixels** bleeding through the blur:

- **Normal text (`Body`, `Caption`, `< 24px` regular / `< 18.66px` bold):** `>= 4.5:1` (WCAG 1.4.3).
- **Large text (`Display`, bold `>= 18.66px`) & UI boundaries/icons:** `>= 3.0:1` (WCAG 1.4.3 & 1.4.11).

**Verified Worst-Case Check:**
When base Light Mode glass (`rgba(255, 255, 255, 0.72)`) sits directly over dark mid-tone hero imagery (`#334155`), `--text-primary` yields `10.8:1` (Pass) and `--text-secondary` yields `4.6:1` (Pass), whereas `--text-muted` drops to `3.5:1` (**Fail** for small labels). Similarly, Dark Mode base glass (`0.62`) over bright `#94a3b8` sky drops `--text-muted` to `3.0:1` (**Fail**).

**Mandatory 3-Step Contrast Remediation Ladder** whenever glass floats over unpredictable or high-contrast imagery:

1. **Step 1 — Elevate Opacity:** Switch from `--glass-bg` (`0.72` / `0.62`) to `--glass-bg-elevated` (`0.86` / `0.78`).
2. **Step 2 — Interpose a Scrim:** Place `--ambient-scrim-top` or `--ambient-scrim-bottom` between the hero image and the floating glass surface.
3. **Step 3 — Promote Label Ink:** Inside translucent glass badges or floating controls, promote `--text-muted` labels up one tier to `--text-secondary` (or `--text-primary`).

### 5.4 Accessibility & Progressive Fallbacks

Always ship three automatic degradation layers (already built into [`../assets/design-tokens.css`](../assets/design-tokens.css)):

1. **Reduced Transparency (`@media (prefers-reduced-transparency: reduce)`):** Users with visual or cognitive sensitivities explicitly opt out of frosted surfaces (also check iOS `UIAccessibility.isReduceTransparencyEnabled` and React Native `AccessibilityInfo.isReduceTransparencyEnabled`). Immediately replace translucent fill with opaque `--surface-elevated`, set `--glass-blur: 0px`, and strengthen the border (`rgba(15, 23, 42, 0.18)` light / `rgba(255, 255, 255, 0.24)` dark).
2. **No `backdrop-filter` Support (`@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px)))`):** Raise surface opacity to `0.94` (light) / `0.92` (dark) so legibility holds without blur.
3. **Forced Colors / Windows High Contrast (`@media (forced-colors: active)`):** Drop decorative shadows/gradients and enforce `background-color: Canvas; border: 1px solid ButtonBorder;` so floating panels never lose their boundaries.

### 5.5 Mobile GPU Blur Budget

Real-time backdrop blurs require extra GPU render passes and texture readbacks on mobile chipsets:

- **Hard Budget:** Limit each viewport to **at most 2–3 simultaneous live `backdrop-filter` regions** (e.g., 1 floating top nav cluster + 1 status pill + 1 bottom sheet).
- **Never Blur Scrolling Rows:** Do not place live `backdrop-filter` on items inside fast-scrolling lists (`FlatList`, `ListView`, `RecyclerView`, long grids). Use opaque `--surface-elevated` or high-opacity non-blurred fills instead.
- **Compositor Discipline:** Never animate `backdrop-filter: blur(...)` pixel radius per frame; animate `opacity` and `transform` (`translate3d`) only, and isolate stacking contexts with `isolation: isolate`.

---

## Pass 6: Ambient Light & Atmospheric Depth

Real-world surfaces are never uniformly lit flat planes. Ambient light ties the hero, floating glass, and canvas together into a single coherent atmosphere.

### 6.1 Palette-Derived Radial & Directional Ambient Lighting (6%–15% Opacity Envelope)

Replace dead, flat canvas fills with wide, quiet directional/radial light washes sampled from the hero or brand palette:

- **Strict Opacity Envelope: `6%–15%` (`0.06`–`0.15` alpha).**
  - Below `6%`: Imperceptible on standard laptop/mobile displays.
  - Above `15%`: Competes visually with content, creates muddy color casts, and erodes WCAG contrast.
- **Two-Source Atmospheric Balance:**
  1. `--ambient-primary` (**Overhead Key Wash**, `11%` light / `14%` dark): Wide, soft radial ellipse anchored off-canvas above the top focal zone (`radial-gradient(ellipse 80% 50% at 50% -10%, var(--ambient-primary), transparent 72%)`).
  2. `--ambient-secondary` (**Horizon / Lateral Counter-Wash**, `8%` light / `8%` dark): Quieter analogous hue (`±20°–50°` away on the hue wheel) anchored laterally (`radial-gradient(ellipse 55% 45% at 88% 12%, var(--ambient-secondary), transparent 70%)`).

#### Calibrated Ambient Light Tokens

| Token | Light Mode Value (RGBA & OKLCH) | Dark Mode Value (RGBA & OKLCH) | Opacity |
| :--- | :--- | :--- | :--- |
| `--ambient-primary` | `rgba(14, 116, 214, 0.11)`<br>`oklch(56.1% 0.172 253.9 / 0.11)` | `rgba(56, 152, 255, 0.14)`<br>`oklch(67.5% 0.176 253.3 / 0.14)` | `11%` light / `14%` dark |
| `--ambient-secondary` | `rgba(56, 189, 248, 0.08)`<br>`oklch(75.4% 0.139 232.7 / 0.08)` | `rgba(20, 184, 166, 0.08)`<br>`oklch(70.4% 0.123 182.5 / 0.08)` | `8%` light / `8%` dark |

> **Palette Adaptation Formula:** For any custom brand or hero image, sample the dominant mid-tone hero hue (`H`), place `--ambient-primary` at `H` with `0.09–0.14` alpha, and place `--ambient-secondary` at `H ± 30°` with `0.06–0.09` alpha. Never mix opposing complementary neon hues.

### 6.2 Top-Edge Specular Highlights (`inset 0 1px 0`)

Overhead light naturally catches the top beveled lip of floating cards, bottom sheets, and primary buttons:

```css
/* Crisp overhead catch-light on elevated glass or dark-mode cards */
box-shadow:
  inset 0 1px 0 var(--glass-specular),
  var(--glass-shadow);
```

- **Why Top-Edge Inset Beats Uniform Bright Outlines:** A uniform bright 4-sided border flattens a panel into a wireframe sticker. Concentrating luminance on the top 1px lip (`inset 0 1px 0`) communicates true vertical elevation and overhead lighting direction.
- **Non-Glass Dark Cards:** Even on opaque `--surface-elevated` cards in Dark Mode, a whisper-quiet `inset 0 1px 0 rgba(255, 255, 255, 0.08)` plus `1px solid rgba(255, 255, 255, 0.06)` border separates elevation tiers naturally.

### 6.3 Tactile Volume (Solid Drawing for Primary Controls & Elevated Surfaces)

Purely flat solid rectangles (`background: var(--accent-primary)` with zero edge lighting or grounding shadow) feel weightless and indistinct next to layered heroes and glass sheets. Give **primary interactive controls** (primary CTAs, active segmented tabs, tactile toggles) and **elevated cards** restrained physical volume—commonly called *Solid Drawing* in craft UI—without sliding into heavy glossy Web-2.0 bevels.

Combine **three quiet optical layers** on primary interactive surfaces:

1. **Top-Edge Specular Catch-Light (`inset 0 1px 0`):** A crisp `1px` overhead rim (`rgba(255, 255, 255, 0.28)` on saturated accent CTAs, or `var(--glass-specular)` on elevated glass/dark surfaces) that defines the upper plane.
2. **Gentle Vertical Tonal Gradient (`3%–6%` delta):** Shift fill lightness subtly from slightly lighter at the top (`+3%`) to slightly darker at the bottom (`-3%`). Keep the tonal delta strictly within **`3%–6%`** so the surface reads as subtly contoured under overhead light rather than visibly striped.
3. **Soft Color-Tinted Grounding Shadow:** Anchor the control with a dual-layer shadow tinted by its own accent or canvas hue (`0 1px 2px` contact + `0 8px 20px -6px` ambient diffusion)—never opaque neutral `#000`.

```css
/* Tactile Volume on a primary CTA (using canonical tokens) */
.btn-primary {
  min-block-size: var(--touch-target-android); /* 48px ergonomic height */
  border-radius: var(--radius-sm);             /* or --radius-pill */
  color: #ffffff;
  border: 1px solid color-mix(in oklab, var(--accent-primary) 82%, black);
  background: linear-gradient(
    180deg,
    color-mix(in oklab, var(--accent-primary) 94%, white) 0%,
    var(--accent-primary) 52%,
    color-mix(in oklab, var(--accent-primary) 94%, black) 100%
  );
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.28),
    0 8px 20px -6px color-mix(in oklab, var(--accent-primary) 42%, transparent),
    0 2px 4px -1px rgba(15, 23, 42, 0.14);
}
```

- **Contrast Verification Rule:** Always check WCAG AA text contrast (`>= 4.5:1`) against the **lightest** stop of a dark/accent button gradient (or the darkest stop of a light neutral button) so subtle lighting never degrades readability.
- **Elevated Surface Application:** On opaque Light Mode cards, pair `--surface-elevated` with a near-imperceptible `2%–3%` top-to-bottom tint (`#ffffff` -> `#fafcff`) and `--glass-shadow`; on Dark Mode cards, pair `--surface-elevated` with `inset 0 1px 0 rgba(255, 255, 255, 0.08)` and a `3%–4%` vertical elevation step.
- **Companion Handoff (`ui-motion-craft`):** Tactile volume defines physical resting form. For responsive press physics (`scale(0.97)` in `~100ms`, shadow compression, and interruptible spring release), pair with **`ui-motion-craft`**.

### 6.4 Color-Tinted Ambient Shadows vs. Muddy Neutral Gray

Pure black/gray drop shadows (`rgba(0, 0, 0, 0.25)`) look dirty on colored and cool-neutral surfaces because real shadows absorb reflected light from the surrounding environment.

Construct every elevation shadow from **two layers**, tinted toward the deep hue of the canvas (`rgb(15, 35, 66)` in light slate / `rgb(3, 8, 20)` in dark midnight):

1. **Contact Shadow (Near):** Tight vertical offset (`2px–4px`), crisp blur (`8px–12px`), low opacity (`0.06` light / `0.36` dark). Grounds the element.
2. **Ambient Diffusion Shadow (Far):** Generous vertical offset (`12px–18px`), wide soft blur (`32px–42px`), **negative spread** (`-8px` to `-10px`) to prevent murky spillover along the left, right, and top edges.

### 6.5 Light Mode vs. Dark Mode Lighting Physics

Never invert Light Mode colors mechanically to produce Dark Mode—lighting physics reverse between the two environments:

| Physical Cue | Light Mode Strategy (Subtractive Occlusion) | Dark Mode Strategy (Additive Luminance) |
| :--- | :--- | :--- |
| **Canvas vs. Elevated Step** | Pure bright elevated surface (`#ffffff`) over soft tinted canvas (`#f4f7fb`) | Lighter slate surface (`#141b29`) over deeper midnight canvas (`#0b101b`) — *closer to light = slightly lighter* |
| **Primary Elevation Signal** | Soft, diffused color-tinted outer shadows (`--glass-shadow`) | Subtle tonal lightness stepping + crisp 1px top-edge specular catch-light (`rgba(255, 255, 255, 0.22)`) |
| **Tactile Control Volume** | `3%–6%` top-to-bottom tonal gradient + `inset 0 1px 0` rim + accent-tinted contact/ambient shadow | Same `3%–6%` vertical gradient + brighter top specular lip (`0.22–0.28`) + deeper midnight contact shadow |
| **Glass Opacity & Border** | Higher fill (`0.72` / `0.86`), stronger white specular (`0.75`) | Lower fill (`0.62` / `0.78`) to avoid gray fog, restrained hairline border (`0.14`) |
| **Ambient Wash Visibility** | Cool overhead wash (`11%`) subtly warms/cools off-white canvas | Soft sky/horizon wash (`14%`) breaks up dark void without glowing |
| **Pure `#000000` / `#ffffff` Caution** | Reserve pure `#ffffff` for elevated surfaces, not the base canvas | Avoid pure `#000000` canvas (too harsh against elevated edges); avoid pure `#ffffff` body text (causes halation—use `#f1f5f9`) |

### 6.6 Anti-Slop Atmospheric Guardrails (Strictly Forbidden)

Unless explicitly demanded by a brand's established design system, **never** introduce any of the following clichés:

- **No Neon Outer Glows:** Never use saturated colored outer `box-shadow: 0 0 24px rgba(168, 85, 247, 0.6)` around cards, buttons, or avatars.
- **No Glossy Plastic Over-Gradients:** Keep tactile control gradients strictly restrained (`3%–6%` vertical lightness delta)—never apply loud `> 15%` shiny bevels or saturated multi-hue button gradients.
- **No Unrequested Purple-on-Dark Cliché:** Default dark themes to refined slate/cobalt/teal/warm-stone atmospheric palettes—never generic `#7c3aed` / `#a855f7` violet washes over black.
- **No Competing Rainbow Gradients:** Limit ambient lighting to at most 2 quiet analogous washes (`6%–15%`). Never place 3+ vivid blobs or multi-stop rainbow gradients behind readable UI.
- **No Gradient Headline Text:** Do not apply `background-clip: text` rainbow fills across display metrics or keywords.
- **No Wireframe Grid / Particle-Mesh Wallpaper:** Never clutter functional screens with fake sci-fi dot/line grids or animated floating orbs.
- **No Empty-Context Glass:** Never apply heavy frosted glass to a flat solid canvas with no hero or ambient atmosphere underneath.

---

## Depth & Atmosphere Verification Gate

Before finalizing implementation, verify every item across both Light and Dark themes:

- [ ] **Edge-to-Edge Composition:** Visual heroes span edge-to-edge behind floating controls with `viewport-fit=cover` and multi-stop scrims (no hard seam); utility/SaaS screens use a full-bleed tonal header band instead of forced stock imagery.
- [ ] **Glass Calibration:** Floating controls and sheets use `blur(16px) saturate(140%)`, crisp 1px `--glass-border`, top-edge `inset 0 1px 0 var(--glass-specular)`, and color-tinted `--glass-shadow`, with **zero** glass-on-glass nesting.
- [ ] **WCAG AA Contrast:** All text over glass, scrims, and tactile button gradients achieves `>= 4.5:1` (`>= 3.0:1` Display/large and non-text borders), verified against the most hostile backdrop or gradient stop.
- [ ] **Graceful Fallbacks:** `@media (prefers-reduced-transparency: reduce)`, `@supports not (backdrop-filter)`, and `@media (forced-colors: active)` render crisply with full legibility.
- [ ] **Mobile GPU Budget:** At most 2–3 live `backdrop-filter` regions are visible simultaneously; zero live blurs inside scrolling lists.
- [ ] **Restrained Atmosphere & Tactile Volume:** Ambient radial washes stay strictly within `6%–15%` opacity, primary controls/elevated surfaces carry restrained physical volume (`inset 0 1px 0` specular highlight + `3%–6%` vertical tonal gradient + soft color-tinted shadow), and zero neon glows, purple-on-dark clichés, or muddy gray shadows appear.
