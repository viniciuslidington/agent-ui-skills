"use client";

import React, {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
} from "react";

export type PageTransitionSlug =
  | "curved-wipe"
  | "torn-paper"
  | "block-wipe"
  | "gradient-melt"
  | "label-curtain"
  | "panel-slide"
  | "image-slide"
  | "stretch-type"
  | "soft-wipe"
  | "liquid-type";

type CurtainState = "idle" | "covering" | "holding" | "revealing";

interface TransitionContextValue {
  activeTransition: PageTransitionSlug;
  navigate: (href: string, options?: { label?: string; onNavigate: (url: string) => void | Promise<void> }) => Promise<void>;
}

const TransitionContext = createContext<TransitionContextValue | null>(null);

const NATIVE_VIEW_TRANSITION_SLUGS = new Set<PageTransitionSlug>([
  "panel-slide",
  "soft-wipe",
  "image-slide",
]);

function prefersReducedMotion(): boolean {
  if (typeof window === "undefined") return false;
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
}

function focusIncomingHeading(selector = "main h1, main [data-pt-focus-target]") {
  if (typeof document === "undefined") return;
  const heading = document.querySelector<HTMLElement>(selector);
  if (!heading) return;
  if (!heading.hasAttribute("tabindex")) {
    heading.setAttribute("tabindex", "-1");
  }
  heading.focus({ preventScroll: true });
}

interface PageTransitionProviderProps {
  transition: PageTransitionSlug;
  curtainColor?: string;
  labelColor?: string;
  coverMs?: number;
  holdMs?: number;
  revealMs?: number;
  children: React.ReactNode;
}

/**
 * Production React / Next.js Page Transition Provider.
 * - Uses native View Transitions API (with feature detection) for panel-slide / soft-wipe / image-slide.
 * - Uses an interruptible, non-blocking curtain orchestrator for geometric/editorial curtains.
 * - Always respects prefers-reduced-motion, routes focus to incoming h1[tabindex="-1"],
 *   and restores pointer-events: none in a finally block even on rapid repeated clicks.
 */
export function PageTransitionProvider({
  transition,
  curtainColor = "#111318",
  labelColor = "#f8fafc",
  coverMs = 340,
  holdMs = 80,
  revealMs = 360,
  children,
}: PageTransitionProviderProps) {
  const [curtainState, setCurtainState] = useState<CurtainState>("idle");
  const [routeLabel, setRouteLabel] = useState<string>("");
  const abortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    return () => {
      abortRef.current?.abort();
    };
  }, []);

  const navigate = useCallback(
    async (
      href: string,
      options?: { label?: string; onNavigate: (url: string) => void | Promise<void> }
    ) => {
      const runRoute = options?.onNavigate;
      if (!runRoute) return;

      // Cancel any in-flight transition so rapid clicks never deadlock the overlay
      abortRef.current?.abort();
      const controller = new AbortController();
      abortRef.current = controller;

      const wait = (ms: number) =>
        new Promise<void>((resolve) => {
          const id = window.setTimeout(resolve, ms);
          controller.signal.addEventListener("abort", () => {
            window.clearTimeout(id);
            resolve();
          });
        });

      // Reduced motion: immediate swap + focus routing, zero full-screen sweeps
      if (prefersReducedMotion()) {
        await runRoute(href);
        window.scrollTo({ top: 0, behavior: "instant" as ScrollBehavior });
        focusIncomingHeading();
        return;
      }

      // Native View Transitions API path (feature-detected with graceful fallback)
      if (NATIVE_VIEW_TRANSITION_SLUGS.has(transition)) {
        const startVT = (document as Document & {
          startViewTransition?: (cb: () => void | Promise<void>) => { finished: Promise<void> };
        }).startViewTransition;

        if (!startVT) {
          await runRoute(href);
          window.scrollTo({ top: 0, behavior: "instant" as ScrollBehavior });
          focusIncomingHeading();
          return;
        }

        document.documentElement.dataset.ptType = transition;
        const vt = startVT.call(document, async () => {
          await runRoute(href);
          window.scrollTo({ top: 0, behavior: "instant" as ScrollBehavior });
        });

        try {
          await vt.finished;
        } finally {
          delete document.documentElement.dataset.ptType;
          focusIncomingHeading();
        }
        return;
      }

      // Curtain / Editorial Overlay path (cover -> swap -> hold -> reveal)
      try {
        setRouteLabel(options?.label ?? "");
        setCurtainState("covering");
        await wait(Math.min(coverMs, 420));
        if (controller.signal.aborted) return;

        setCurtainState("holding");
        await runRoute(href);
        window.scrollTo({ top: 0, behavior: "instant" as ScrollBehavior });
        await wait(Math.min(holdMs, 120));
        if (controller.signal.aborted) return;

        setCurtainState("revealing");
        await wait(Math.min(revealMs, 420));
      } finally {
        if (abortRef.current === controller) {
          setCurtainState("idle");
          focusIncomingHeading();
          abortRef.current = null;
        }
      }
    },
    [transition, coverMs, holdMs, revealMs]
  );

  const isBlocking = curtainState === "covering" || curtainState === "holding";

  return (
    <TransitionContext.Provider value={{ activeTransition: transition, navigate }}>
      {children}

      {/* Persistent curtain overlay — always pointer-events: none at rest */}
      <div
        className="pt-overlay"
        data-transition={transition}
        data-state={curtainState}
        aria-hidden="true"
        style={{
          position: "fixed",
          inset: 0,
          zIndex: 9999,
          pointerEvents: isBlocking ? "auto" : "none",
          visibility: curtainState === "idle" ? "hidden" : "visible",
          transform:
            curtainState === "covering" || curtainState === "holding"
              ? "translate3d(0, 0, 0)"
              : curtainState === "revealing"
                ? "translate3d(0, -100%, 0)"
                : "translate3d(0, 100%, 0)",
          transition:
            curtainState === "idle"
              ? "none"
              : `transform ${curtainState === "revealing" ? revealMs : coverMs}ms cubic-bezier(0.76, 0, 0.24, 1)`,
          backgroundColor: curtainColor,
          color: labelColor,
          display: "grid",
          placeItems: "center",
        }}
      >
        {(transition === "label-curtain" || transition === "curved-wipe") && routeLabel ? (
          <span
            data-pt-label
            style={{
              fontSize: "1.125rem",
              fontWeight: 600,
              letterSpacing: transition === "label-curtain" ? "0.14em" : "-0.01em",
              textTransform: transition === "label-curtain" ? "uppercase" : "none",
              opacity: curtainState === "holding" ? 1 : 0,
              transform: curtainState === "holding" ? "translate3d(0, 0, 0)" : "translate3d(0, 12px, 0)",
              transition: "opacity 160ms ease-out, transform 160ms ease-out",
            }}
          >
            {transition === "curved-wipe" ? `• ${routeLabel}` : routeLabel}
          </span>
        ) : null}
      </div>
    </TransitionContext.Provider>
  );
}

interface TransitionLinkProps extends React.AnchorHTMLAttributes<HTMLAnchorElement> {
  href: string;
  label?: string;
  onNavigate: (url: string) => void | Promise<void>;
}

/**
 * Drop-in link wrapper that preserves native Cmd/Ctrl+click, middle-click,
 * external links, download attributes, and same-page #hash jumps.
 */
export function TransitionLink({
  href,
  label,
  onNavigate,
  onClick,
  target,
  download,
  children,
  ...rest
}: TransitionLinkProps) {
  const ctx = useContext(TransitionContext);

  const handleClick = (event: React.MouseEvent<HTMLAnchorElement>) => {
    onClick?.(event);
    if (event.defaultPrevented) return;

    // Never hijack modifier clicks, non-primary buttons, new tabs, downloads, or external URLs
    if (
      event.metaKey ||
      event.ctrlKey ||
      event.shiftKey ||
      event.altKey ||
      event.button !== 0 ||
      target === "_blank" ||
      download !== undefined ||
      href.startsWith("#") ||
      /^https?:\/\//i.test(href)
    ) {
      return;
    }

    if (!ctx) return;
    event.preventDefault();
    void ctx.navigate(href, { label, onNavigate });
  };

  return (
    <a href={href} target={target} download={download} onClick={handleClick} {...rest}>
      {children}
    </a>
  );
}
