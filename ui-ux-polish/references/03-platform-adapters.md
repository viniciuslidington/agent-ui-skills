# Cross-Platform Adapters (Web, Tailwind, PWA, Flutter, React Native, Native)

Production-ready implementation recipes mapping all **6 UI/UX Polish Passes** to each major application target while preserving the canonical design token contract from [design-tokens.css](../assets/design-tokens.css) and [design-tokens.json](../assets/design-tokens.json).

> Read [01-structure-foundation.md](./01-structure-foundation.md) for Passes 1–3 theory and [02-depth-atmosphere.md](./02-depth-atmosphere.md) for Passes 4–6 depth physics before adapting tokens.

---

## Quick Platform Routing Matrix

| Target | Spacing & Radii | 4-Role Type + Tabular | Edge-to-Edge (Pass 4) | Layered Glass (Pass 5) | Ambient Light (Pass 6) | Primary Pitfall |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Vanilla CSS / HTML** | `--space-*`, `--radius-*` | `clamp()` + `tabular-nums` | `100svh`/`100dvh` + scrim | `@supports (backdrop-filter)` | `radial-gradient` + `color-mix()` | Bare `100vh`; missing reduced-transparency fallback |
| **Tailwind v4 / v3 + React** | `@theme` 8pt scale | 4 custom text tokens | `min-h-dvh` + full-bleed shell | `glass-panel` (`blur(16px) saturate(140%)`) | Utility radial wash layer | Arbitrary-value sprawl (`text-[13px]`, `p-[11px]`, `p-3`) |
| **PWA (Mobile Web)** | `env(safe-area-inset-*)` + 8pt | `clamp()` + `44px` tap targets | `viewport-fit=cover` + `theme-color` | Max 2–3 live blur surfaces | Dynamic `theme-color` sync | Clipped notch/home-indicator; iOS overscroll bounce |
| **Flutter** | `ThemeExtension` + `EdgeInsets` | 4-role `TextTheme` + `FontFeature.tabularFigures()` | `extendBodyBehindAppBar` + `SafeArea` | `RepaintBoundary` + `BackdropFilter(16)` | `RadialGradient` `BoxDecoration` | `BackdropFilter` inside scrolling `ListView` |
| **React Native / Expo** | Typed token module | 4 roles + `fontVariant: ['tabular-nums']` | `SafeAreaProvider` + `StatusBar translucent` | `expo-blur` + Android opaque fallback | `expo-linear-gradient` / SVG radial | Uncalibrated Android `BlurView` GPU drops |
| **SwiftUI / Compose** | `8pt`/`8dp` constants | `.monospacedDigit()` / `"tnum"` | `.ignoresSafeArea()` / `enableEdgeToEdge()` | `.ultraThinMaterial` / `RenderEffect` (API 31+) | `RadialGradient` / `Brush.radialGradient` | Missing API < 31 blur fallback on Android |

---

## Canonical Token Contract (Shared Across Every Adapter)

Every platform adapter below enforces these exact measurements:

- **8-Point Grid:** `space-1: 4` (micro only: icon-label gap, pill vertical padding), `space-2: 8`, `space-4: 16`, `space-6: 24`, `space-8: 32`, `space-12: 48`, `space-16: 64`.
- **Concentric Radii (`R_outer = R_inner + padding`):** `radius-sm: 8`, `radius-md: 16`, `radius-lg: 24`, `radius-xl: 32`, `radius-pill: 9999`.
  - Example: Outer sheet `32px` with `16px` padding → inner cards `16px`. Outer card `24px` with `16px` padding → inner buttons/tiles `8px`.
- **Constrained 4-Level Type Scale (MAX 4 distinct font sizes per screen):**
  - `Display`: `36–48px` (`weight 600–700`, `line-height 1.08`, `tracking -0.025em`)
  - `Heading`: `18–22px` (`weight 600`, `line-height 1.25`, `tracking -0.01em`)
  - `Body`: `14–16px` (`weight 400–500`, `line-height 1.5`, `tracking 0`)
  - `Caption`: `11–12px` (`weight 500`, `line-height 1.3`, `tracking +0.01em` / `+0.04em` uppercase)
- **Glass Calibration:** Light fill `~0.72` white / Dark fill `~0.62` deep slate, `blur(16px) saturate(140%)`, `1px` specular border, diffused color-tinted shadow, WCAG AA `>= 4.5:1` body / `>= 3:1` large text, max **2–3 live blur layers** on mobile, **never glass-on-glass**.
- **Ambient Light:** Palette-derived `6%–15%` radial/directional wash + `1px` top-edge specular highlight + color-tinted shadows.

---

## 1. Web — Modern Vanilla CSS & HTML

Import [assets/design-tokens.css](../assets/design-tokens.css) first, then compose the 6 passes with progressive enhancement (`@supports`, `color-mix()`, `clamp()`, `dvh`/`svh`, and user-preference media queries).

### Complete 6-Pass CSS Pattern

```css
/* Import canonical tokens (--space-*, --radius-*, --text-*, --glass-*, --ambient-*) */
@import "./assets/design-tokens.css";

/* Pass 2 & 4: Viewport stability (never bare 100vh on mobile browsers) */
.app-shell {
  position: relative;
  min-block-size: 100svh;
  min-block-size: 100dvh;
  background-color: var(--surface-canvas);
  color: var(--text-primary);
  isolation: isolate;
}

/* Pass 6: Palette-derived Ambient Light (6%-15% opacity wash, never neon) */
.app-shell::before {
  content: "";
  position: fixed;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  background:
    radial-gradient(
      90% 55% at 50% -10%,
      var(--ambient-primary, color-mix(in oklch, var(--accent-primary) 12%, transparent)) 0%,
      transparent 70%
    ),
    radial-gradient(
      70% 45% at 85% 15%,
      var(--ambient-secondary, color-mix(in oklch, var(--accent-primary) 7%, transparent)) 0%,
      transparent 65%
    );
}

/* Pass 4: Full-Bleed Hero with smooth multi-stop scrims */
.hero-bleed {
  position: relative;
  inline-size: 100%;
  min-block-size: clamp(240px, 42dvh, 420px);
  overflow: hidden;
  padding-block-start: calc(var(--space-4) + env(safe-area-inset-top, 0px));
  padding-inline: max(var(--space-4), env(safe-area-inset-left, 0px));
}

.hero-bleed::after {
  content: "";
  position: absolute;
  inset: 0;
  pointer-events: none;
  background: linear-gradient(
    to bottom,
    var(--ambient-scrim-top) 0%,
    transparent 35%,
    transparent 55%,
    var(--ambient-scrim-bottom) 100%
  );
}

/* Pass 4 Utility Adaptation: Tonal architectural header for data/CRUD screens */
.tonal-header {
  padding-block: calc(var(--space-6) + env(safe-area-inset-top, 0px)) var(--space-6);
  padding-inline: var(--space-6);
  background: linear-gradient(
    180deg,
    color-mix(in oklch, var(--accent-primary) 9%, var(--surface-canvas)) 0%,
    var(--surface-canvas) 100%
  );
  border-block-end: 1px solid color-mix(in oklch, var(--text-primary) 8%, transparent);
}

/* Pass 1 & 3: Constrained 4-Level Type Scale + Tabular Numerals */
.metric-primary {
  font-size: var(--text-display); /* clamp(2.25rem, 4vw + 1rem, 3rem) */
  font-weight: 700;
  line-height: 1.08;
  letter-spacing: -0.025em;
  font-variant-numeric: tabular-nums;
}

.metric-unit {
  font-size: var(--text-heading); /* demoted unit inside primary KPI */
  font-weight: 500;
  color: var(--text-secondary);
  margin-inline-start: var(--space-1); /* 4px micro-step */
}

/* Pass 2 & 5: Layered Glass Sheet with Concentric Geometry & Safe Fallbacks */
.detail-sheet {
  --sheet-pad: var(--space-4); /* 16px */
  border-radius: var(--radius-xl); /* 32px outer */
  padding: var(--sheet-pad);

  /* High-contrast solid baseline fallback when backdrop-filter is unavailable */
  background: var(--surface-elevated);
  border: 1px solid color-mix(in oklch, var(--text-primary) 10%, transparent);
  box-shadow:
    inset 0 1px 0 var(--glass-specular),
    var(--glass-shadow);
}

/* Concentric child rule: R_inner = R_outer (32px) - padding (16px) = 16px */
.detail-sheet > .detail-tile {
  border-radius: calc(var(--radius-xl) - var(--sheet-pad)); /* --radius-md: 16px */
  padding: var(--space-4);
  /* Never nest backdrop-filter inside .detail-sheet (no glass-on-glass) */
  background: color-mix(in oklch, var(--surface-elevated) 70%, transparent);
}

@supports ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
  .detail-sheet {
    background: var(--glass-bg);
    -webkit-backdrop-filter: blur(var(--glass-blur, 16px)) saturate(var(--glass-saturate, 140%));
    backdrop-filter: blur(var(--glass-blur, 16px)) saturate(var(--glass-saturate, 140%));
    border-color: var(--glass-border);
  }
}

/* Accessibility & Platform Resilience Guardrails */
@media (prefers-reduced-transparency: reduce) {
  .detail-sheet,
  .glass-surface {
    -webkit-backdrop-filter: none;
    backdrop-filter: none;
    background: var(--surface-elevated);
  }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}

/* Minimum 44x44px touch target without bloating visual icon size */
.icon-action {
  display: inline-grid;
  place-items: center;
  min-inline-size: 44px;
  min-block-size: 44px;
  border-radius: var(--radius-pill);
}
```

### Semantic HTML Shell

See [examples/web-pwa-flight-tracker.html](../examples/web-pwa-flight-tracker.html) for a complete interactive 0–6 pass showcase. Minimal HTML composition:

```html
<body class="app-shell ambient-canvas">
  <section class="hero-bleed full-bleed-hero" aria-label="Flight route">
    <header class="pwa-header">
      <button class="icon-action glass-surface" aria-label="Back">←</button>
      <span class="glass-surface type-caption">On time</span>
    </header>
  </section>

  <main class="detail-sheet">
    <p class="type-caption">REMAINING</p>
    <p class="metric-primary tabular-nums">2<span class="metric-unit">h</span> 14<span class="metric-unit">m</span></p>
    <div class="detail-tile">
      <span class="type-caption">Speed</span>
      <span class="type-body tabular-nums">906 km/h</span>
    </div>
  </main>
</body>
```

---

## 2. Web — Tailwind CSS (v4 / v3) + React / Next.js

### Tailwind CSS v4 (`@theme` Mapping)

Lock Tailwind's spacing, radii, and typography scales directly to the canonical 6-pass tokens so off-grid values cannot sneak into JSX.

```css
/* app/globals.css (Tailwind CSS v4) */
@import "tailwindcss";
@import "../assets/design-tokens.css";

@theme {
  /* Pass 3: Strictly 4 semantic font-size tokens */
  --text-display: clamp(2.25rem, 4vw + 1rem, 3rem);
  --text-display--line-height: 1.08;
  --text-display--letter-spacing: -0.025em;

  --text-heading: clamp(1.125rem, 1vw + 0.9rem, 1.375rem);
  --text-heading--line-height: 1.25;
  --text-heading--letter-spacing: -0.01em;

  --text-body: 1rem;
  --text-body--line-height: 1.5;
  --text-body--letter-spacing: 0em;

  --text-caption: 0.75rem;
  --text-caption--line-height: 1.3;
  --text-caption--letter-spacing: 0.01em;

  /* Pass 2: 8pt spacing scale (4px micro half-step) */
  --spacing-1: 4px;
  --spacing-2: 8px;
  --spacing-4: 16px;
  --spacing-6: 24px;
  --spacing-8: 32px;
  --spacing-12: 48px;
  --spacing-16: 64px;

  /* Pass 2: Concentric corner radii */
  --radius-sm: 8px;
  --radius-md: 16px;
  --radius-lg: 24px;
  --radius-xl: 32px;
  --radius-pill: 9999px;

  /* Semantic colors referencing light/dark CSS variables */
  --color-canvas: var(--surface-canvas);
  --color-elevated: var(--surface-elevated);
  --color-ink: var(--text-primary);
  --color-ink-secondary: var(--text-secondary);
  --color-ink-muted: var(--text-muted);
  --color-accent: var(--accent-primary);
}

/* Pass 5: Reusable Layered Glass utility with reduced-transparency safety */
@utility glass-panel {
  background: var(--glass-bg);
  border: 1px solid var(--glass-border);
  box-shadow: inset 0 1px 0 var(--glass-specular), var(--glass-shadow);
  -webkit-backdrop-filter: blur(var(--glass-blur, 16px)) saturate(var(--glass-saturate, 140%));
  backdrop-filter: blur(var(--glass-blur, 16px)) saturate(var(--glass-saturate, 140%));

  @media (prefers-reduced-transparency: reduce) {
    -webkit-backdrop-filter: none;
    backdrop-filter: none;
    background: var(--surface-elevated);
  }
}

/* Pass 6: Ambient atmospheric backdrop utility */
@utility ambient-backdrop {
  background-color: var(--surface-canvas);
  background-image:
    radial-gradient(85% 50% at 50% -10%, var(--ambient-primary) 0%, transparent 70%),
    radial-gradient(60% 40% at 85% 15%, var(--ambient-secondary) 0%, transparent 65%);
}
```

### Tailwind CSS v3 (`tailwind.config.ts`) Equivalent

```ts
import type { Config } from "tailwindcss";

export default {
  darkMode: ["class", '[data-theme="dark"]'],
  theme: {
    // Override fontSize instead of extend to hard-cap the project at 4 roles
    fontSize: {
      display: ["clamp(2.25rem, 4vw + 1rem, 3rem)", { lineHeight: "1.08", letterSpacing: "-0.025em", fontWeight: "700" }],
      heading: ["clamp(1.125rem, 1vw + 0.9rem, 1.375rem)", { lineHeight: "1.25", letterSpacing: "-0.01em", fontWeight: "600" }],
      body: ["1rem", { lineHeight: "1.5", letterSpacing: "0em" }],
      caption: ["0.75rem", { lineHeight: "1.3", letterSpacing: "0.01em", fontWeight: "500" }],
    },
    extend: {
      borderRadius: { sm: "8px", md: "16px", lg: "24px", xl: "32px", pill: "9999px" },
      backdropSaturate: { 140: "1.4" },
    },
  },
} satisfies Config;
```

### Preventing Tailwind Arbitrary-Value Sprawl

| Forbidden Tailwind Anti-Pattern | Why It Breaks the 6 Passes | Canonical Replacement |
| :--- | :--- | :--- |
| `text-[13px]`, `text-[15px]`, `text-[26px]` | Breaks the 4-size ceiling (Pass 3) | `text-caption`, `text-body`, `text-heading`, `text-display` |
| `p-[11px]`, `gap-[10px]`, `m-[18px]` | Off-grid spacing drift (Pass 2) | `p-2` (8px), `p-4` (16px), `p-6` (24px), `gap-1` (4px micro only) |
| `p-3` (12px), `p-5` (20px), `gap-3` | Quiet half-grid drift across sibling cards | Snap to `p-2` (8px), `p-4` (16px), or `p-6` (24px) |
| `h-screen`, `min-h-screen` | `100vh` jump under mobile URL bars (Pass 4) | `min-h-dvh` or `min-h-svh` |
| `shadow-2xl shadow-black/60` | Muddy neutral dark drop shadow (Pass 6) | Semantic color-tinted `shadow-[var(--glass-shadow)]` |
| `bg-white/20 backdrop-blur-sm` over photo | Fails WCAG AA contrast (Pass 5) | `glass-panel` (calibrated opacity + blur `16px` + scrim) |

### React / Next.js Composition Snippet

See [examples/react-tailwind-patterns.tsx](../examples/react-tailwind-patterns.tsx) for the full component library. Minimal usage pattern:

```tsx
export function StatusOverview() {
  return (
    <main className="ambient-backdrop min-h-dvh text-ink">
      {/* Pass 4: Edge-to-edge hero extending behind status/nav area */}
      <section className="relative min-h-[38dvh] w-full overflow-hidden pt-[calc(16px+env(safe-area-inset-top))]">
        {/* Hero canvas + smooth top/bottom gradient scrim */}
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 bg-gradient-to-b from-[var(--ambient-scrim-top)] via-transparent to-[var(--ambient-scrim-bottom)]"
        />
        <header className="relative z-10 flex items-center justify-between px-4">
          <button className="glass-panel inline-flex size-11 items-center justify-center rounded-pill text-body" aria-label="Back">
            ←
          </button>
          <span className="glass-panel rounded-pill px-4 py-1 text-caption">On time</span>
        </header>
      </section>

      {/* Pass 5 + Pass 2: Floating glass sheet (R_outer=32px, padding=16px -> R_inner=16px) */}
      <section className="glass-panel relative -mt-8 mx-4 rounded-xl p-4 pb-[calc(16px+env(safe-area-inset-bottom))]">
        <p className="text-caption uppercase tracking-[0.04em] text-ink-muted">Remaining</p>
        <p className="text-display tabular-nums">
          2<span className="ml-1 text-heading font-medium text-ink-secondary">h</span>{" "}
          14<span className="ml-1 text-heading font-medium text-ink-secondary">m</span>
        </p>
        <div className="mt-4 grid grid-cols-3 gap-2">
          {/* Inner tiles use tonal surface (NOT nested glass) + concentric rounded-md (16px) */}
          <div className="rounded-md bg-elevated/70 p-4">
            <span className="block text-caption text-ink-muted">Speed</span>
            <span className="mt-1 block text-body font-medium tabular-nums">906 km/h</span>
          </div>
        </div>
      </section>
    </main>
  );
}
```

---

## 3. PWA (Progressive Web App — Mobile-Grade Web)

A polished mobile web app must feel indistinguishable from a native shell: zero white status-bar seams, zero notch overlap, crisp touch geometry, and calm loading/offline transitions.

### A. `manifest.webmanifest`

```json
{
  "name": "FlightTracker",
  "short_name": "Flights",
  "start_url": "/?source=pwa",
  "display": "standalone",
  "display_override": ["standalone", "minimal-ui"],
  "orientation": "portrait-primary",
  "background_color": "#0b1120",
  "theme_color": "#0b1120",
  "icons": [
    { "src": "/icons/icon-192.png", "sizes": "192x192", "type": "image/png" },
    { "src": "/icons/icon-512.png", "sizes": "512x512", "type": "image/png" },
    { "src": "/icons/icon-512-maskable.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable" }
  ]
}
```

### B. Required `<head>` Meta Tags & Dynamic `theme-color` Sync

```html
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<meta name="apple-mobile-web-app-capable" content="yes" />
<meta name="mobile-web-app-capable" content="yes" />
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent" />
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#e8f1fb" />
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0b1120" />
<link rel="manifest" href="/manifest.webmanifest" />
```

Sync `<meta name="theme-color">` dynamically when switching themes or navigating into a route with a different hero/ambient horizon color so the iOS/Android system chrome melts seamlessly into Pass 4 & Pass 6:

```js
export function syncThemeColor(hexColor) {
  // Remove media-scoped defaults so explicit theme/route changes take effect on Safari/iOS
  document.querySelectorAll('meta[name="theme-color"][media]').forEach((el) => el.remove());
  let meta = document.querySelector('meta[name="theme-color"]');
  if (!meta) {
    meta = document.createElement("meta");
    meta.name = "theme-color";
    document.head.appendChild(meta);
  }
  meta.setAttribute("content", hexColor);
}
```

### C. Safe-Area Insets, Overscroll Physics & Bottom-Sheet Ergonomics

```css
:root {
  --safe-area-top: env(safe-area-inset-top, 0px);
  --safe-area-right: env(safe-area-inset-right, 0px);
  --safe-area-bottom: env(safe-area-inset-bottom, 0px);
  --safe-area-left: env(safe-area-inset-left, 0px);
}

html,
body {
  /* Prevent browser rubber-band overscroll exposing bare background behind full-bleed hero */
  overscroll-behavior-y: none;
  -webkit-tap-highlight-color: transparent;
  touch-action: manipulation; /* eliminates 300ms double-tap zoom delay */
}

/* Sticky top bar floating over full-bleed hero */
.pwa-header {
  position: sticky;
  inset-block-start: 0;
  padding-block: calc(var(--space-2) + var(--safe-area-top)) var(--space-2);
  padding-inline: calc(var(--space-4) + var(--safe-area-left)) calc(var(--space-4) + var(--safe-area-right));
}

/* Bottom sheet / floating dock anchored to thumb zone */
.pwa-bottom-sheet {
  position: fixed;
  inset-inline: 0;
  inset-block-end: 0;
  border-radius: var(--radius-xl) var(--radius-xl) 0 0; /* 32px top corners */
  padding-block: var(--space-2) calc(var(--space-4) + var(--safe-area-bottom));
  padding-inline: calc(var(--space-4) + var(--safe-area-left)) calc(var(--space-4) + var(--safe-area-right));
  overscroll-behavior-y: contain; /* isolate inner sheet scroll */
}

.pwa-sheet-grabber {
  inline-size: 36px;
  block-size: 4px;
  margin: 0 auto var(--space-4); /* 16px breathing room below grabber */
  border-radius: var(--radius-pill);
  background: color-mix(in oklch, var(--text-primary) 22%, transparent);
}

/* Guarantee >= 44x44px tap target even on compact icon controls */
.pwa-tap-target {
  position: relative;
  min-inline-size: 44px;
  min-block-size: 44px;
}

/* Offline & Skeleton Polish: match exact 4-role heights to prevent CLS */
.skeleton-line {
  border-radius: var(--radius-sm);
  background: linear-gradient(
    90deg,
    color-mix(in oklch, var(--text-primary) 6%, transparent) 25%,
    color-mix(in oklch, var(--text-primary) 12%, transparent) 50%,
    color-mix(in oklch, var(--text-primary) 6%, transparent) 75%
  );
  background-size: 200% 100%;
  animation: skeleton-sweep 1.4s ease-in-out infinite;
}

.skeleton-display { block-size: 44px; inline-size: 55%; }
.skeleton-body    { block-size: 16px; inline-size: 85%; }

@keyframes skeleton-sweep {
  from { background-position: 200% 0; }
  to   { background-position: -200% 0; }
}

@media (prefers-reduced-motion: reduce) {
  .skeleton-line { animation: none; }
}
```

- **Offline state:** Surface connectivity loss as a quiet Caption-sized glass status pill (`Offline · Cached 2m ago`) in the top status region—never block the entire screen with a harsh modal when cached state is still readable.

---

## 4. Flutter (iOS / Android / Web)

See [examples/mobile-flutter-rn.md](../examples/mobile-flutter-rn.md) for a complete runnable screen. Below is the idiomatic architecture for mapping all 6 passes cleanly to Material 3 + `ThemeExtension`.

### A. `ThemeExtension` for 8pt Spacing, Concentric Radii, Glass & Ambient Light

```dart
import 'dart:ui' show FontFeature, ImageFilter, lerpDouble;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

/// Pass 2: 8-point spatial grid constants (4dp micro half-step only)
abstract final class PolishSpace {
  static const double s1 = 4;  // micro: icon-to-label, compact pill vertical padding
  static const double s2 = 8;  // tight related siblings
  static const double s4 = 16; // default container padding & mobile edge margin
  static const double s6 = 24; // group separation & tablet/desktop padding
  static const double s8 = 32; // section separation
  static const double s12 = 48;
  static const double s16 = 64;

  static const EdgeInsets cardPad = EdgeInsets.all(s4);
  static const EdgeInsets sheetPad = EdgeInsets.all(s6);
}

/// Pass 2: Concentric corner radii (R_outer = R_inner + padding)
abstract final class PolishRadius {
  static const double sm = 8;
  static const double md = 16;
  static const double lg = 24;
  static const double xl = 32;
  static const double pill = 9999;

  /// Compute concentric inner radius safely (clamped >= 4)
  static double inner(double outer, double padding) =>
      (outer - padding).clamp(4.0, outer);
}

@immutable
class PolishTokens extends ThemeExtension<PolishTokens> {
  const PolishTokens({
    required this.canvas,
    required this.elevated,
    required this.glassBg,
    required this.glassBorder,
    required this.glassSpecular,
    required this.glassShadow,
    required this.ambientPrimary,
    required this.ambientSecondary,
    required this.scrimTop,
    required this.scrimBottom,
    this.glassBlur = 16.0,
  });

  final Color canvas;
  final Color elevated;
  final Color glassBg;
  final Color glassBorder;
  final Color glassSpecular;
  final Color glassShadow;
  final Color ambientPrimary;
  final Color ambientSecondary;
  final Color scrimTop;
  final Color scrimBottom;
  final double glassBlur;

  static const light = PolishTokens(
    canvas: Color(0xFFF4F7FB),
    elevated: Color(0xFFFFFFFF),
    glassBg: Color(0xB8FFFFFF),          // ~72% white
    glassBorder: Color(0x59FFFFFF),      // ~35% specular border
    glassSpecular: Color(0xCCFFFFFF),
    glassShadow: Color(0x1A1B365D),      // color-tinted navy shadow, never muddy black
    ambientPrimary: Color(0x1F3B82F6),   // 12% palette wash
    ambientSecondary: Color(0x120EA5E9), // 7% secondary wash
    scrimTop: Color(0x520B1324),
    scrimBottom: Color(0xE6F4F7FB),
  );

  static const dark = PolishTokens(
    canvas: Color(0xFF0B1120),
    elevated: Color(0xFF141C2E),
    glassBg: Color(0x9E141822),          // ~62% deep slate
    glassBorder: Color(0x24FFFFFF),      // ~14% specular border
    glassSpecular: Color(0x2EFFFFFF),
    glassShadow: Color(0x4D020617),      // deep blue-black shadow
    ambientPrimary: Color(0x2438BDF8),   // 14% horizon glow
    ambientSecondary: Color(0x1460A5FA), // 8% secondary wash
    scrimTop: Color(0x73050814),
    scrimBottom: Color(0xF20B1120),
  );

  @override
  PolishTokens copyWith({Color? glassBg, double? glassBlur}) => PolishTokens(
    canvas: canvas,
    elevated: elevated,
    glassBg: glassBg ?? this.glassBg,
    glassBorder: glassBorder,
    glassSpecular: glassSpecular,
    glassShadow: glassShadow,
    ambientPrimary: ambientPrimary,
    ambientSecondary: ambientSecondary,
    scrimTop: scrimTop,
    scrimBottom: scrimBottom,
    glassBlur: glassBlur ?? this.glassBlur,
  );

  @override
  PolishTokens lerp(ThemeExtension<PolishTokens>? other, double t) {
    if (other is! PolishTokens) return this;
    return PolishTokens(
      canvas: Color.lerp(canvas, other.canvas, t)!,
      elevated: Color.lerp(elevated, other.elevated, t)!,
      glassBg: Color.lerp(glassBg, other.glassBg, t)!,
      glassBorder: Color.lerp(glassBorder, other.glassBorder, t)!,
      glassSpecular: Color.lerp(glassSpecular, other.glassSpecular, t)!,
      glassShadow: Color.lerp(glassShadow, other.glassShadow, t)!,
      ambientPrimary: Color.lerp(ambientPrimary, other.ambientPrimary, t)!,
      ambientSecondary: Color.lerp(ambientSecondary, other.ambientSecondary, t)!,
      scrimTop: Color.lerp(scrimTop, other.scrimTop, t)!,
      scrimBottom: Color.lerp(scrimBottom, other.scrimBottom, t)!,
      glassBlur: lerpDouble(glassBlur, other.glassBlur, t)!,
    );
  }
}

/// Pass 3: Strictly 4-role TextTheme with tabular numerals
TextTheme buildPolishTextTheme(Color primary, Color secondary) {
  const tabular = [FontFeature.tabularFigures()];
  return TextTheme(
    displayLarge: TextStyle(
      fontSize: 40, fontWeight: FontWeight.w700, height: 1.08,
      letterSpacing: -1.0, color: primary, fontFeatures: tabular,
    ),
    titleLarge: TextStyle(
      fontSize: 20, fontWeight: FontWeight.w600, height: 1.25,
      letterSpacing: -0.2, color: primary, fontFeatures: tabular,
    ),
    bodyMedium: TextStyle(
      fontSize: 15, fontWeight: FontWeight.w400, height: 1.5,
      color: primary, fontFeatures: tabular,
    ),
    labelSmall: TextStyle(
      fontSize: 12, fontWeight: FontWeight.w500, height: 1.3,
      letterSpacing: 0.15, color: secondary, fontFeatures: tabular,
    ),
  );
}

ThemeData buildPolishTheme(Brightness brightness) {
  final isDark = brightness == Brightness.dark;
  final tokens = isDark ? PolishTokens.dark : PolishTokens.light;
  final scheme = ColorScheme.fromSeed(seedColor: const Color(0xFF2563EB), brightness: brightness);
  return ThemeData(
    useMaterial3: true,
    colorScheme: scheme,
    scaffoldBackgroundColor: tokens.canvas,
    textTheme: buildPolishTextTheme(scheme.onSurface, scheme.onSurfaceVariant),
    extensions: [tokens],
  );
}
```

### B. Pass 4–6 Widgets: Edge-to-Edge Hero, Performance-Safe Glass & Ambient Light

```dart
/// Pass 5: Performance-safe Layered Glass with highContrast & reduced-motion awareness
class GlassSurface extends StatelessWidget {
  const GlassSurface({
    super.key,
    required this.child,
    this.radius = PolishRadius.xl,
    this.padding = PolishSpace.cardPad,
  });

  final Widget child;
  final double radius;
  final EdgeInsetsGeometry padding;

  @override
  Widget build(BuildContext context) {
    final tokens = Theme.of(context).extension<PolishTokens>()!;
    final highContrast = MediaQuery.highContrastOf(context);
    final shape = BorderRadius.circular(radius);

    // Inner fill + crisp 1px specular border (clipped to shape)
    final innerSurface = DecoratedBox(
      decoration: BoxDecoration(
        color: highContrast ? tokens.elevated : tokens.glassBg,
        borderRadius: shape,
        border: Border.all(color: tokens.glassBorder, width: 1),
      ),
      child: Padding(padding: padding, child: child),
    );

    // PERFORMANCE GUARDRAIL:
    // 1. Keep outer BoxShadow OUTSIDE ClipRRect so the diffused shadow is not clipped.
    // 2. Isolate with RepaintBoundary so sibling animations don't re-blur.
    // 3. Use TileMode.clamp to eliminate dark transparent-edge artifacts.
    // 4. NEVER place BackdropFilter inside fast-scrolling ListView.builder items;
    //    keep <= 2-3 live BackdropFilter regions per viewport.
    return DecoratedBox(
      decoration: BoxDecoration(
        borderRadius: shape,
        boxShadow: [
          BoxShadow(color: tokens.glassShadow, blurRadius: 24, offset: const Offset(0, 12)),
        ],
      ),
      child: highContrast
          ? innerSurface
          : RepaintBoundary(
              child: ClipRRect(
                borderRadius: shape,
                child: BackdropFilter(
                  filter: ImageFilter.blur(
                    sigmaX: tokens.glassBlur,
                    sigmaY: tokens.glassBlur,
                    tileMode: TileMode.clamp,
                  ),
                  child: innerSurface,
                ),
              ),
            ),
    );
  }
}

/// Pass 4 & 6: Full-Bleed Edge-to-Edge Shell + Ambient Radial Light
class PolishScaffold extends StatelessWidget {
  const PolishScaffold({
    super.key,
    required this.hero,
    required this.body,
    this.darkStatusIcons = false,
  });

  final Widget hero;
  final Widget body;
  final bool darkStatusIcons;

  @override
  Widget build(BuildContext context) {
    final tokens = Theme.of(context).extension<PolishTokens>()!;
    final disableAnimations = MediaQuery.disableAnimationsOf(context);

    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: darkStatusIcons ? SystemUiOverlayStyle.dark : SystemUiOverlayStyle.light,
      child: Scaffold(
        extendBodyBehindAppBar: true,
        extendBody: true,
        backgroundColor: tokens.canvas,
        body: DecoratedBox(
          // Pass 6: Soft radial ambient light (6%-15% palette wash)
          decoration: BoxDecoration(
            color: tokens.canvas,
            gradient: RadialGradient(
              center: const Alignment(0, -0.75),
              radius: 1.15,
              colors: [tokens.ambientPrimary, tokens.canvas],
            ),
          ),
          child: Stack(
            children: [
              Positioned.fill(bottom: null, child: hero),
              SafeArea(
                child: AnimatedOpacity(
                  duration: disableAnimations ? Duration.zero : const Duration(milliseconds: 220),
                  opacity: 1,
                  child: body,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
```

> Enable true edge-to-edge on Android at startup in `main()`:
> ```dart
> SystemChrome.setEnabledSystemUIMode(SystemUiMode.edgeToEdge);
> SystemChrome.setSystemUIOverlayStyle(const SystemUiOverlayStyle(
>   statusBarColor: Colors.transparent,
>   systemNavigationBarColor: Colors.transparent,
> ));
> ```

---

## 5. React Native / Expo (iOS / Android)

See [examples/mobile-flutter-rn.md](../examples/mobile-flutter-rn.md) for the full screen. Use `react-native-safe-area-context`, `expo-blur`, and `expo-linear-gradient` (or `react-native-svg` for radial ambient washes) with explicit Android blur calibration.

### A. Canonical Design Tokens (`polishTokens.ts`)

```ts
import { Platform, StyleSheet, type TextStyle } from "react-native";

// Pass 2: 8pt spatial grid + concentric radii
export const space = {
  s1: 4, // micro only
  s2: 8,
  s4: 16,
  s6: 24,
  s8: 32,
  s12: 48,
  s16: 64,
} as const;

export const radius = {
  sm: 8,
  md: 16,
  lg: 24,
  xl: 32,
  pill: 9999,
} as const;

// Pass 3: Strictly 4 font sizes + tabular-nums
const tabular: TextStyle = {
  fontVariant: ["tabular-nums"],
  ...(Platform.OS === "android" ? { includeFontPadding: false } : null),
};

export const typography = StyleSheet.create({
  display: { ...tabular, fontSize: 40, fontWeight: "700", lineHeight: 44, letterSpacing: -1.0 },
  heading: { ...tabular, fontSize: 20, fontWeight: "600", lineHeight: 25, letterSpacing: -0.2 },
  body:    { ...tabular, fontSize: 15, fontWeight: "400", lineHeight: 22, letterSpacing: 0 },
  caption: { ...tabular, fontSize: 12, fontWeight: "500", lineHeight: 16, letterSpacing: 0.15 },
});

export const palette = {
  light: {
    canvas: "#F4F7FB",
    elevated: "#FFFFFF",
    textPrimary: "#0F172A",
    textSecondary: "#475569",
    glassBg: "rgba(255, 255, 255, 0.72)",
    glassAndroidFallback: "rgba(255, 255, 255, 0.90)", // calibrated opacity when live blur disabled
    glassBorder: "rgba(255, 255, 255, 0.45)",
    ambientStops: ["rgba(59, 130, 246, 0.12)", "rgba(244, 247, 251, 0)"] as const,
  },
  dark: {
    canvas: "#0B1120",
    elevated: "#141C2E",
    textPrimary: "#F8FAFC",
    textSecondary: "#94A3B8",
    glassBg: "rgba(20, 24, 34, 0.62)",
    glassAndroidFallback: "rgba(20, 28, 46, 0.88)",
    glassBorder: "rgba(255, 255, 255, 0.14)",
    ambientStops: ["rgba(56, 189, 248, 0.14)", "rgba(11, 17, 32, 0)"] as const,
  },
};
```

### B. Safe-Area Edge-to-Edge Shell + Calibrated `BlurView` & Ambient Light

```tsx
import React, { useEffect, useState } from "react";
import { AccessibilityInfo, Platform, StatusBar, StyleSheet, View, type ViewStyle } from "react-native";
import { SafeAreaProvider, useSafeAreaInsets } from "react-native-safe-area-context";
import { BlurView } from "expo-blur";
import { LinearGradient } from "expo-linear-gradient";
import { palette, radius, space } from "./polishTokens";

/**
 * Pass 5: Cross-platform Layered Glass with:
 * - AccessibilityInfo.isReduceTransparencyEnabled() solid fallback
 * - Android fallback opacity (live Android blur varies by API level & GPU;
 *   never rely on unguarded experimental blur inside scrolling lists)
 */
export function GlassSurface({
  theme,
  outerRadius = radius.xl,
  style,
  children,
}: {
  theme: "light" | "dark";
  outerRadius?: number;
  style?: ViewStyle;
  children: React.ReactNode;
}) {
  const [reduceTransparency, setReduceTransparency] = useState(false);
  const colors = palette[theme];

  useEffect(() => {
    let active = true;
    AccessibilityInfo.isReduceTransparencyEnabled().then((enabled) => {
      if (active) setReduceTransparency(enabled);
    });
    const sub = AccessibilityInfo.addEventListener("reduceTransparencyChanged", setReduceTransparency);
    return () => {
      active = false;
      sub.remove();
    };
  }, []);

  const containerStyle: ViewStyle = {
    borderRadius: outerRadius,
    borderWidth: StyleSheet.hairlineWidth * 2, // crisp ~1px highlight border
    borderColor: colors.glassBorder,
    overflow: "hidden",
  };

  if (reduceTransparency || Platform.OS === "android") {
    return (
      <View
        style={[
          containerStyle,
          {
            backgroundColor: reduceTransparency ? colors.elevated : colors.glassAndroidFallback,
            padding: space.s4,
            elevation: 6,
          },
          style,
        ]}
      >
        {children}
      </View>
    );
  }

  return (
    <BlurView
      intensity={48} // iOS UIVisualEffectView equivalent to ~16px blur
      tint={theme === "dark" ? "systemChromeMaterialDark" : "systemChromeMaterialLight"}
      style={[containerStyle, { backgroundColor: colors.glassBg, padding: space.s4 }, style]}
    >
      {children}
    </BlurView>
  );
}

/** Pass 4 & 6: Full-Bleed Screen with Translucent StatusBar + Ambient Wash */
export function EdgeToEdgeScreen({ theme, children }: { theme: "light" | "dark"; children: React.ReactNode }) {
  const insets = useSafeAreaInsets();
  const colors = palette[theme];

  return (
    <View style={[styles.root, { backgroundColor: colors.canvas }]}>
      <StatusBar
        translucent
        backgroundColor="transparent"
        barStyle={theme === "dark" ? "light-content" : "dark-content"}
      />
      {/* Pass 6: Soft directional/radial ambient wash (6%-15% opacity) */}
      <LinearGradient
        pointerEvents="none"
        colors={[...colors.ambientStops]}
        start={{ x: 0.5, y: 0 }}
        end={{ x: 0.5, y: 0.55 }}
        style={StyleSheet.absoluteFill}
      />
      <View
        style={{
          flex: 1,
          paddingTop: insets.top + space.s2,
          paddingBottom: insets.bottom + space.s4,
          paddingHorizontal: space.s4,
        }}
      >
        {children}
      </View>
    </View>
  );
}

export function AppRoot({ children }: { children: React.ReactNode }) {
  return <SafeAreaProvider>{children}</SafeAreaProvider>;
}

const styles = StyleSheet.create({ root: { flex: 1 } });
```

- **SVG Radial Ambient Wash (alternative to `LinearGradient`):** When a curved horizon halo fits better than a top-down linear wash, render a non-interactive `<Svg style={StyleSheet.absoluteFill} pointerEvents="none">` with `<RadialGradient id="ambient" cx="50%" cy="0%" rx="85%" ry="50%">` fading from `stopOpacity="0.12"` to `"0"`.
- **Android `BlurView` opt-in:** Keep the calibrated high-opacity fallback above as default across Android hardware. Only opt in to `experimentalBlurMethod="dimezisBlurView"` on Android API 31+ for at most 1–2 static, non-scrolling overlays after profiling frame times.
- **Touch targets:** Enforce `minWidth: 44, minHeight: 44` (or `48` on Android) and add `hitSlop={{ top: 8, bottom: 8, left: 8, right: 8 }}` on visually compact pills/close icons.
- **Android edge-to-edge:** Set `"android": { "edgeToEdgeEnabled": true }` in Expo `app.json` (Expo SDK 52+).

---

## 6. Native iOS (SwiftUI) & Android (Jetpack Compose) Quick Reference

| 6-Pass Concern | Native iOS — SwiftUI (iOS 17+) | Native Android — Jetpack Compose (Material 3) |
| :--- | :--- | :--- |
| **Pass 1: Hierarchy** | `.foregroundStyle(.primary)` / `.secondary`, single `.tint(accent)` | `MaterialTheme.colorScheme.onSurface` / `onSurfaceVariant`, restrained `primary` |
| **Pass 2: 8pt Grid** | `VStack(spacing: 16)`, `.padding(16)` (`4` micro only) | `Arrangement.spacedBy(16.dp)`, `Modifier.padding(16.dp)` (`4.dp` micro only) |
| **Pass 2: Concentric Radii** | `RoundedRectangle(cornerRadius: 32, style: .continuous)` + inner `16` (`ContainerRelativeShape()` in widgets/sheets) | `RoundedCornerShape(32.dp)` outer with `16.dp` padding → `RoundedCornerShape(16.dp)` inner |
| **Pass 2: Touch Targets** | `.frame(minWidth: 44, minHeight: 44)` + `.contentShape(Rectangle())` | `Modifier.sizeIn(minWidth = 48.dp, minHeight = 48.dp)` or `.minimumInteractiveComponentSize()` |
| **Pass 3: 4-Role Type** | 4 custom `Font` styles (`40`, `20`, `16`, `12` with `relativeTo:` for Dynamic Type) | Custom `Typography` restricted to `displayLarge` (40sp), `titleLarge` (20sp), `bodyLarge` (16sp), `labelMedium` (12sp) |
| **Pass 3: Tabular Digits** | `.monospacedDigit()` | `TextStyle(fontFeatureSettings = "tnum")` |
| **Pass 4: Edge-to-Edge** | Hero view with `.ignoresSafeArea(.container, edges: .top)` + `.safeAreaInset(edge: .bottom)` | `Activity.enableEdgeToEdge()` + hero behind system bars + `Modifier.statusBarsPadding()` / `navigationBarsPadding()` on controls |
| **Pass 5: Layered Glass** | `.background(.ultraThinMaterial, in: RoundedRectangle(cornerRadius: 32, style: .continuous))` + `1pt` `.overlay` stroke | API 31+: `RenderEffect.createBlurEffect(16f, 16f, Shader.TileMode.CLAMP)` via `graphicsLayer { renderEffect = ... }` (or `Modifier.blur(16.dp)` on background layer); API < 31: high-opacity `surfaceContainerHigh.copy(alpha = 0.92f)` + `1.dp` hairline border |
| **Pass 6: Ambient Light** | `RadialGradient` at `0.08–0.14` opacity behind `ZStack`; subtle top-edge `.overlay(alignment: .top)` highlight | `Modifier.drawBehind { drawRect(Brush.radialGradient(...)) }` at `0.08f–0.14f` alpha + color-tinted `ambientColor`/`spotColor` shadow |
| **Accessibility Guardrails** | `@Environment(\.accessibilityReduceTransparency)` & `\.accessibilityReduceMotion` | Respect `Settings.Global.ANIMATOR_DURATION_SCALE`, `LocalDensity.current.fontScale`, and high-contrast solid surface toggle |

### Minimal Native Idiom Reference

```swift
// SwiftUI — Pass 3 + 4 + 5 (inside View with @Environment(\.accessibilityReduceTransparency) var reduceTransparency)
ZStack(alignment: .bottom) {
    HeroCanvas().ignoresSafeArea(.container, edges: .top)
    VStack(alignment: .leading, spacing: 8) {
        Text("REMAINING").font(.caption.weight(.medium)).foregroundStyle(.secondary)
        Text("2h 14m").font(.system(size: 40, weight: .bold)).tracking(-1).monospacedDigit()
    }
    .padding(16)
    .background(reduceTransparency ? AnyShapeStyle(.background) : AnyShapeStyle(.ultraThinMaterial),
                in: RoundedRectangle(cornerRadius: 32, style: .continuous))
    .overlay(RoundedRectangle(cornerRadius: 32, style: .continuous).stroke(.white.opacity(0.28), lineWidth: 1))
}
```

```kotlin
// Jetpack Compose — Pass 2 + 3 + 4 + 6 in 10 lines (after enableEdgeToEdge() in Activity)
Box(modifier = Modifier.fillMaxSize().drawBehind {
    drawRect(Brush.radialGradient(listOf(accent.copy(alpha = 0.12f), Color.Transparent)))
}) {
    HeroCanvas(modifier = Modifier.fillMaxWidth().height(320.dp)) // bleeds behind status bar
    Surface(
        shape = RoundedCornerShape(32.dp),
        color = MaterialTheme.colorScheme.surface.copy(alpha = if (canBlur) 0.72f else 0.92f),
        border = BorderStroke(1.dp, Color.White.copy(alpha = 0.24f)),
        modifier = Modifier.align(Alignment.BottomCenter).navigationBarsPadding().padding(16.dp),
    ) {
        Text("2h 14m", style = MaterialTheme.typography.displayLarge.copy(fontFeatureSettings = "tnum"))
    }
}
```
