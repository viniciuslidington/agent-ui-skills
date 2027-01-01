# Framework & View Transitions API Adapters

Production recipes for wiring the chosen page transition cleanly into any web
architecture while preserving native link semantics (Cmd/Ctrl+click, middle
click, hash jumps, external links), keyboard focus, scroll restoration, and
`prefers-reduced-motion`.

---

## 1. Choosing the Right Mechanism

| Transition Slugs | Primary Native Mechanism | Overlay / Curtain Layer Needed? |
| :--- | :--- | :--- |
| `panel-slide`, `soft-wipe`, `image-slide` | Native **View Transitions API** (`@view-transition` MPA or `document.startViewTransition` SPA) | Optional (native pseudo-elements handle the entire swap cleanly) |
| `curved-wipe`, `torn-paper`, `block-wipe`, `gradient-melt`, `label-curtain` | SPA/Router Curtain Orchestrator (cover -> swap -> reveal) | Yes — lightweight fixed `.pt-overlay` (`pointer-events: none` at rest) |
| `stretch-type`, `liquid-type` | Route-swap entrance hook + transient headline transform / SVG filter | Light backdrop or headline-scoped filter detached immediately on finish |

> **Golden Rule for Link Interception:** Never hijack clicks when
> `event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0`,
> `target="_blank"`, `download`, cross-origin URLs, or same-page `#hash` links.

---

## 2. Static MPA (Cross-Document View Transitions)

Progressive enhancement for multi-page HTML sites (Chrome 126+, Edge 126+,
Safari 18.2+; degrades cleanly to instant navigation in Firefox/older
browsers).

### Shared Stylesheet (`styles/transitions.css`)

```css
@import "./transition-tokens.css";

@media (prefers-reduced-motion: no-preference) {
  @view-transition {
    navigation: auto;
  }
}

/* Example: Panel Slide between pages */
@media (prefers-reduced-motion: no-preference) {
  :active-view-transition-type(panel-slide) {
    &::view-transition-old(root) {
      animation: pt-panel-old var(--pt-duration-fast) var(--pt-ease-expo-in-out) both;
    }
    &::view-transition-new(root) {
      animation: pt-panel-new var(--pt-duration-fast) var(--pt-ease-expo-in-out) both;
    }
  }
}
```

### Route Type Tagging (`pagereveal` + Navigation API Feature Detection)

```js
if ("onpagereveal" in window) {
  window.addEventListener("pagereveal", (event) => {
    if (!event.viewTransition) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    const fromUrl = window.navigation?.activation?.from?.url;
    const toUrl = window.navigation?.activation?.entry?.url ?? location.href;
    const type = fromUrl && new URL(toUrl).pathname === "/" ? "soft-wipe" : "panel-slide";
    event.viewTransition.types.add(type);
  });
}
```

---

## 3. Vanilla SPA (`document.startViewTransition` + Safe Curtain Engine)

### A. Native SPA View Transition (with Focus Routing & Shared Hero Cleanup)

```js
const prefersReducedMotion = () =>
  window.matchMedia("(prefers-reduced-motion: reduce)").matches;

export function navigateWithViewTransition(updateDom, { focusSelector = "main h1", sharedEl = null } = {}) {
  const moveFocus = () => {
    const target = document.querySelector(focusSelector);
    if (target) {
      if (!target.hasAttribute("tabindex")) target.setAttribute("tabindex", "-1");
      target.focus({ preventScroll: true });
    }
  };

  if (sharedEl) sharedEl.style.viewTransitionName = "pt-hero-media";

  if (!document.startViewTransition || prefersReducedMotion()) {
    updateDom();
    window.scrollTo({ top: 0, behavior: "instant" });
    moveFocus();
    if (sharedEl) sharedEl.style.viewTransitionName = "";
    return;
  }

  const transition = document.startViewTransition(() => {
    updateDom();
    window.scrollTo({ top: 0, behavior: "instant" });
  });

  transition.finished.finally(() => {
    if (sharedEl) sharedEl.style.viewTransitionName = "";
    moveFocus();
  });
}
```

### B. Interruptible Curtain Orchestrator (Curved Wipe / Torn Paper / Block Wipe / Label Curtain / Gradient Melt)

```js
let activeController = null;

export async function runCurtainTransition({
  overlayEl,
  routeLabel,
  onSwap,
  coverMs = 340,
  holdMs = 80,
  revealMs = 360,
  focusSelector = "main h1",
}) {
  // Cancel any in-flight transition cleanly so rapid clicks never deadlock
  activeController?.abort();
  const controller = new AbortController();
  activeController = controller;

  const wait = (ms) =>
    new Promise((resolve) => {
      const id = setTimeout(resolve, ms);
      controller.signal.addEventListener("abort", () => {
        clearTimeout(id);
        resolve();
      });
    });

  const moveFocus = () => {
    const el = document.querySelector(focusSelector);
    if (el) {
      if (!el.hasAttribute("tabindex")) el.setAttribute("tabindex", "-1");
      el.focus({ preventScroll: true });
    }
  };

  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    await onSwap();
    moveFocus();
    return;
  }

  try {
    const labelEl = overlayEl.querySelector("[data-pt-label]");
    if (labelEl) labelEl.textContent = routeLabel ?? "";

    overlayEl.dataset.state = "covering";
    await wait(coverMs);
    if (controller.signal.aborted) return;

    overlayEl.dataset.state = "holding";
    await onSwap();
    window.scrollTo({ top: 0, behavior: "instant" });
    await wait(holdMs);
    if (controller.signal.aborted) return;

    overlayEl.dataset.state = "revealing";
    await wait(revealMs);
  } finally {
    // Always restore non-blocking idle state even if aborted or errored
    if (activeController === controller) {
      overlayEl.dataset.state = "idle";
      moveFocus();
      activeController = null;
    }
  }
}
```

---

## 4. Next.js (App Router) & React Router

See the complete production TypeScript implementation in
[../examples/nextjs-react-transition-provider.tsx](../examples/nextjs-react-transition-provider.tsx).

Key integration points:
1. Wrap the root layout (`app/layout.tsx` or `App.tsx`) with `<PageTransitionProvider transition="curved-wipe">`.
2. Render a single persistent `<TransitionOverlay />` outside the changing route
   outlet so the curtain never unmounts mid-swap.
3. Use `<TransitionLink href="/work">` to intercept plain left-clicks, run the
   cover phase (or `document.startViewTransition` for `panel-slide` /
   `soft-wipe` / `image-slide`), call `router.push(href)`, wait for `pathname`
   change (with a safety timeout ceiling of `900ms`), then reveal and focus the
   incoming `<h1>`.
4. Never intercept browser Back/Forward (`popstate`) with a slow cover curtain—
   let native history navigation stay instantaneous or run a quick `<= 250ms`
   reveal.

---

## 5. Astro (`<ClientRouter />`)

Astro has first-class View Transitions support and lifecycle events that map
directly onto both native transitions and curtain overlays:

```astro
---
import { ClientRouter } from "astro:transitions";
---
<head>
  <ClientRouter />
</head>
<body>
  <div id="pt-curtain" class="pt-overlay" data-state="idle" aria-hidden="true"></div>
  <main id="main-content" tabindex="-1">
    <slot />
  </main>

  <script>
    const curtain = document.getElementById("pt-curtain");
    const reduced = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    document.addEventListener("astro:before-preparation", (event) => {
      if (!curtain || reduced()) return;
      const originalLoader = event.loader;
      event.loader = async () => {
        curtain.dataset.state = "covering";
        await Promise.all([
          originalLoader(),
          new Promise((r) => setTimeout(r, 320)),
        ]);
      };
    });

    document.addEventListener("astro:after-swap", () => {
      if (!curtain || reduced()) return;
      curtain.dataset.state = "revealing";
      setTimeout(() => {
        curtain.dataset.state = "idle";
        const heading = document.querySelector("main h1");
        if (heading) {
          heading.setAttribute("tabindex", "-1");
          heading.focus({ preventScroll: true });
        }
      }, 340);
    });
  </script>
</body>
```

---

## 6. SvelteKit & Nuxt / Vue

### SvelteKit (`src/routes/+layout.svelte`)

```js
import { onNavigate } from "$app/navigation";

onNavigate((navigation) => {
  if (!document.startViewTransition) return;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  return new Promise((resolve) => {
    const transition = document.startViewTransition(async () => {
      resolve();
      await navigation.complete;
    });
    transition.finished.finally(() => {
      const h1 = document.querySelector("main h1");
      if (h1) {
        h1.setAttribute("tabindex", "-1");
        h1.focus({ preventScroll: true });
      }
    });
  });
});
```

### Nuxt 3 (`nuxt.config.ts`)

```ts
export default defineNuxtConfig({
  experimental: {
    viewTransition: true,
  },
});
```
Pair Nuxt's built-in `viewTransition` support with `assets/transition-tokens.css`
and a route `afterEach` focus hook targeting `main h1[tabindex="-1"]`.
