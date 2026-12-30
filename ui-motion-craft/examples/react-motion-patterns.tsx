/**
 * UI Motion Craft — Production React + TypeScript + motion/react + Tailwind Primitives
 *
 * Canonical Motion Contract (100% aligned with assets/motion-tokens.{json,css}):
 * - Doctrine: Fast, Quiet, Physical — motion explains what changed or confirms an interaction.
 * - Durations: instant 0ms, press 100ms, fast 150ms, normal 220ms, emphasis 300ms, undo 6000ms.
 * - Springs: snappy (500/35/0.8), gentle (300/30/1.0), bouncy (420/22/0.9).
 * - Easings: easeOut [0.22, 1, 0.36, 1], easeInOut [0.45, 0, 0.55, 1],
 *   easeSpring [0.34, 1.56, 0.64, 1], easeOvershoot [0.175, 0.885, 0.32, 1.275],
 *   easeSnappy [0.2, 0, 0, 1]. Never linear for interactive UI.
 * - Compositor-only: transform, opacity, clip-path, pathLength, FLIP layout/layoutId.
 * - Accessibility: <MotionConfig reducedMotion="user">, useReducedMotion(),
 *   RTL-aware directional transitions, tabular-nums counters, fine-pointer guard,
 *   and exact-original-slot restoration on Animated Undo.
 */

import React, { useCallback, useEffect, useId, useMemo, useRef, useState } from 'react';
import type { ButtonHTMLAttributes, PointerEvent, ReactNode } from 'react';
import {
  AnimatePresence,
  MotionConfig,
  motion,
  useMotionValue,
  useReducedMotion,
  useSpring,
} from 'motion/react';

/* ============================================================================
 * CANONICAL MOTION TOKENS & PHYSICS PRESETS
 * ========================================================================== */

export const MOTION_TOKENS = {
  durations: {
    instant: 0,
    press: 0.1,      // 100ms
    fast: 0.15,      // 150ms
    normal: 0.22,    // 220ms
    emphasis: 0.3,   // 300ms (max standard UI transition budget)
  },
  undoTimeoutMs: 6000, // --duration-undo: 6000ms
  easings: {
    out: [0.22, 1, 0.36, 1] as const,
    inOut: [0.45, 0, 0.55, 1] as const,
    spring: [0.34, 1.56, 0.64, 1] as const,
    overshoot: [0.175, 0.885, 0.32, 1.275] as const,
    snappy: [0.2, 0, 0, 1] as const,
  },
  springs: {
    snappy: { type: 'spring' as const, stiffness: 500, damping: 35, mass: 0.8 },
    gentle: { type: 'spring' as const, stiffness: 300, damping: 30, mass: 1.0 },
    bouncy: { type: 'spring' as const, stiffness: 420, damping: 22, mass: 0.9 },
  },
  staggerStep: 0.035, // 35ms
  staggerMax: 0.24,   // 240ms total cascade cap
  scalePress: 0.97,
  scaleEmphasis: 1.2,
  magneticMaxPx: 6,
} as const;

/** Detects desktop fine-pointer hover capability so magnetic effects never leak to touch. */
function useFinePointer(): boolean {
  const [isFine, setIsFine] = useState(false);

  useEffect(() => {
    if (typeof window === 'undefined' || !window.matchMedia) return;
    const mq = window.matchMedia('(hover: hover) and (pointer: fine)');
    const sync = () => setIsFine(mq.matches);
    sync();
    mq.addEventListener('change', sync);
    return () => mq.removeEventListener('change', sync);
  }, []);

  return isFine;
}

/** Resolves effective reading direction (`ltr` or `rtl`) from explicit prop or DOM. */
function useIsRtl(dirProp?: 'ltr' | 'rtl'): boolean {
  const [domRtl, setDomRtl] = useState(false);

  useEffect(() => {
    if (dirProp || typeof document === 'undefined') return;
    const check = () => {
      const explicit = document.dir || document.documentElement.dir;
      if (explicit === 'rtl' || explicit === 'ltr') {
        setDomRtl(explicit === 'rtl');
      } else {
        setDomRtl(window.getComputedStyle(document.documentElement).direction === 'rtl');
      }
    };
    check();
    const observer = new MutationObserver(check);
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ['dir'] });
    return () => observer.disconnect();
  }, [dirProp]);

  return dirProp ? dirProp === 'rtl' : domRtl;
}

/* ============================================================================
 * 1. MotionProvider — Global OS Reduced-Motion Configuration
 * ========================================================================== */

export interface MotionProviderProps {
  children: ReactNode;
}

export function MotionProvider({ children }: MotionProviderProps) {
  return (
    <MotionConfig
      reducedMotion="user"
      transition={{
        duration: MOTION_TOKENS.durations.normal,
        ease: MOTION_TOKENS.easings.out,
      }}
    >
      {children}
    </MotionConfig>
  );
}

/* ============================================================================
 * 2. TactileButton — Pattern 01 (scale 0.97, 100ms snappy press)
 * ========================================================================== */

export interface TactileButtonProps
  extends Omit<
    ButtonHTMLAttributes<HTMLButtonElement>,
    'onAnimationStart' | 'onDragStart' | 'onDragEnd' | 'onDrag'
  > {
  variant?: 'primary' | 'secondary' | 'subtle';
  magnetic?: boolean;
  children: ReactNode;
}

export function TactileButton({
  variant = 'primary',
  magnetic = false,
  className = '',
  children,
  onPointerMove,
  onPointerLeave,
  ...rest
}: TactileButtonProps) {
  const prefersReduced = useReducedMotion();
  const isFinePointer = useFinePointer();
  const rawX = useMotionValue(0);
  const rawY = useMotionValue(0);
  const springX = useSpring(rawX, MOTION_TOKENS.springs.snappy);
  const springY = useSpring(rawY, MOTION_TOKENS.springs.snappy);

  const allowMagnetic = magnetic && isFinePointer && !prefersReduced;

  const handlePointerMove = (e: PointerEvent<HTMLButtonElement>) => {
    onPointerMove?.(e);
    if (!allowMagnetic || e.pointerType !== 'mouse') return;
    const rect = e.currentTarget.getBoundingClientRect();
    const dx = (e.clientX - (rect.left + rect.width / 2)) * 0.14;
    const dy = (e.clientY - (rect.top + rect.height / 2)) * 0.14;
    const cap = MOTION_TOKENS.magneticMaxPx;
    rawX.set(Math.max(-cap, Math.min(cap, dx)));
    rawY.set(Math.max(-cap, Math.min(cap, dy)));
  };

  const handlePointerLeave = (e: PointerEvent<HTMLButtonElement>) => {
    onPointerLeave?.(e);
    rawX.set(0);
    rawY.set(0);
  };

  const variantClasses =
    variant === 'primary'
      ? 'bg-amber-800 text-amber-50 hover:bg-amber-900 shadow-[inset_0_1px_0_rgba(255,255,255,0.28)]'
      : variant === 'secondary'
        ? 'bg-white dark:bg-stone-900 text-stone-900 dark:text-stone-100 border border-stone-900/15 dark:border-stone-100/15'
        : 'bg-stone-900/5 dark:bg-stone-100/10 text-stone-900 dark:text-stone-100';

  return (
    <motion.button
      type="button"
      style={allowMagnetic ? { x: springX, y: springY } : undefined}
      whileTap={prefersReduced ? undefined : { scale: MOTION_TOKENS.scalePress }}
      transition={
        prefersReduced
          ? { duration: MOTION_TOKENS.durations.instant }
          : { duration: MOTION_TOKENS.durations.press, ease: MOTION_TOKENS.easings.snappy }
      }
      onPointerMove={handlePointerMove}
      onPointerLeave={handlePointerLeave}
      className={[
        'inline-flex min-h-[44px] items-center justify-center gap-2 rounded-2xl px-4',
        'text-base font-semibold touch-manipulation select-none',
        'transition-colors duration-150 motion-reduce:transition-none',
        'focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-amber-700',
        variantClasses,
        className,
      ].join(' ')}
      {...rest}
    >
      {children}
    </motion.button>
  );
}

/* ============================================================================
 * 3. SlidingTabs — Pattern 02 (Shared layoutId Sliding Pill Indicator)
 * ========================================================================== */

export interface TabItem {
  id: string;
  label: string;
  content: ReactNode;
}

export interface SlidingTabsProps {
  items: readonly TabItem[];
  activeId: string;
  onChange: (id: string) => void;
  ariaLabel?: string;
  dir?: 'ltr' | 'rtl';
}

export function SlidingTabs({
  items,
  activeId,
  onChange,
  ariaLabel = 'Menu categories',
  dir,
}: SlidingTabsProps) {
  const prefersReduced = useReducedMotion();
  const isRtl = useIsRtl(dir);
  const groupId = useId();
  const tabRefs = useRef<Array<HTMLButtonElement | null>>([]);
  const activeIndex = Math.max(
    0,
    items.findIndex((item) => item.id === activeId),
  );
  const activeItem = items[activeIndex] ?? items[0];

  const handleKeyDown = (e: React.KeyboardEvent<HTMLDivElement>) => {
    const step = isRtl ? -1 : 1;
    let nextIdx: number | null = null;
    if (e.key === 'ArrowRight') nextIdx = (activeIndex + step + items.length) % items.length;
    else if (e.key === 'ArrowLeft') nextIdx = (activeIndex - step + items.length) % items.length;
    else if (e.key === 'Home') nextIdx = 0;
    else if (e.key === 'End') nextIdx = items.length - 1;

    if (nextIdx !== null) {
      e.preventDefault();
      onChange(items[nextIdx].id);
      tabRefs.current[nextIdx]?.focus();
    }
  };

  return (
    <div className="flex flex-col gap-4" dir={dir}>
      <div
        role="tablist"
        aria-label={ariaLabel}
        onKeyDown={handleKeyDown}
        className="relative grid auto-cols-fr grid-flow-col rounded-2xl border border-stone-900/10 bg-stone-900/5 p-1 dark:border-stone-100/10 dark:bg-stone-100/5"
      >
        {items.map((item, idx) => {
          const selected = item.id === activeItem?.id;
          return (
            <button
              key={item.id}
              ref={(el) => {
                tabRefs.current[idx] = el;
              }}
              id={`${groupId}-tab-${item.id}`}
              type="button"
              role="tab"
              aria-selected={selected}
              tabIndex={selected ? 0 : -1}
              onClick={() => onChange(item.id)}
              className={[
                'relative z-10 min-h-[44px] rounded-xl px-3 text-xs font-bold',
                'transition-colors duration-150 motion-reduce:transition-none',
                selected
                  ? 'text-amber-900 dark:text-amber-300'
                  : 'text-stone-600 hover:text-stone-900 dark:text-stone-400 dark:hover:text-stone-100',
              ].join(' ')}
            >
              {selected && (
                <motion.span
                  layoutId={`${groupId}-pill`}
                  aria-hidden="true"
                  transition={
                    prefersReduced
                      ? { duration: MOTION_TOKENS.durations.instant }
                      : MOTION_TOKENS.springs.snappy
                  }
                  className="absolute inset-0 -z-10 rounded-xl border border-amber-700/40 bg-white shadow-sm dark:border-amber-400/40 dark:bg-stone-800"
                />
              )}
              {item.label}
            </button>
          );
        })}
      </div>

      {activeItem && (
        <div
          role="tabpanel"
          aria-labelledby={`${groupId}-tab-${activeItem.id}`}
          className="rounded-2xl border border-stone-900/10 bg-white p-4 dark:border-stone-100/10 dark:bg-stone-900"
        >
          {activeItem.content}
        </div>
      )}
    </div>
  );
}

/* ============================================================================
 * 4. RollingNumber — Pattern 03 (tabular-nums Rolling Digit Counter)
 * ========================================================================== */

export interface RollingNumberProps {
  value: number;
  prefix?: string;
  suffix?: string;
  locale?: string;
  className?: string;
}

const DIGITS = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9] as const;

export function RollingNumber({
  value,
  prefix = '',
  suffix = '',
  locale = 'en-US',
  className = '',
}: RollingNumberProps) {
  const prefersReduced = useReducedMotion();
  const formatted = useMemo(
    () => `${prefix}${value.toLocaleString(locale)}${suffix}`,
    [value, prefix, suffix, locale],
  );

  return (
    <span
      aria-label={formatted}
      style={{ fontVariantNumeric: 'tabular-nums' }}
      className={[
        'inline-flex items-baseline font-bold tracking-tight tabular-nums leading-[1.1]',
        className,
      ].join(' ')}
    >
      {Array.from(formatted).map((char, idx) => {
        const isDigit = char >= '0' && char <= '9';
        if (!isDigit) {
          return (
            <span key={`sep-${idx}-${char}`} aria-hidden="true">
              {char}
            </span>
          );
        }
        const digit = Number(char);
        return (
          <span
            key={`slot-${formatted.length - idx}`}
            aria-hidden="true"
            className="inline-block h-[1.1em] overflow-hidden align-bottom"
          >
            <motion.span
              animate={{ y: `${-digit * 1.1}em` }}
              transition={
                prefersReduced
                  ? { duration: MOTION_TOKENS.durations.instant }
                  : {
                      duration: MOTION_TOKENS.durations.emphasis,
                      ease: MOTION_TOKENS.easings.out,
                    }
              }
              className="flex flex-col"
            >
              {DIGITS.map((d) => (
                <span key={d} className="h-[1.1em] min-w-[0.62em] text-center leading-[1.1em]">
                  {d}
                </span>
              ))}
            </motion.span>
          </span>
        );
      })}
    </span>
  );
}

/* ============================================================================
 * 5. ExpandingProductCard — Pattern 04 (Origin layoutId + Follow-Through)
 * ========================================================================== */

export interface ProductCardData {
  id: string;
  name: string;
  subtitle: string;
  price: string;
  description: string;
  calories: string;
}

export interface ExpandingProductCardProps {
  product: ProductCardData;
  onAddToBasket?: (product: ProductCardData) => void;
}

export function ExpandingProductCard({
  product,
  onAddToBasket,
}: ExpandingProductCardProps) {
  const [isOpen, setIsOpen] = useState(false);
  const prefersReduced = useReducedMotion();
  const baseId = useId();

  useEffect(() => {
    if (!isOpen) return;
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setIsOpen(false);
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [isOpen]);

  const cardTransition = prefersReduced
    ? { duration: MOTION_TOKENS.durations.instant }
    : MOTION_TOKENS.springs.gentle;

  return (
    <>
      <motion.button
        type="button"
        layoutId={`${baseId}-card-${product.id}`}
        onClick={() => setIsOpen(true)}
        whileTap={prefersReduced ? undefined : { scale: MOTION_TOKENS.scalePress }}
        transition={cardTransition}
        aria-haspopup="dialog"
        aria-expanded={isOpen}
        className="flex w-full items-center justify-between gap-4 rounded-2xl border border-stone-900/10 bg-white p-4 text-start shadow-sm dark:border-stone-100/10 dark:bg-stone-900"
      >
        <div>
          <motion.div
            layoutId={`${baseId}-title-${product.id}`}
            className="text-base font-semibold text-stone-900 dark:text-stone-100"
          >
            {product.name}
          </motion.div>
          <p className="text-xs text-stone-500 dark:text-stone-400">{product.subtitle}</p>
        </div>
        <span className="font-mono text-sm font-bold tabular-nums text-amber-800 dark:text-amber-300">
          {product.price}
        </span>
      </motion.button>

      <AnimatePresence>
        {isOpen && (
          <motion.div
            role="dialog"
            aria-modal="true"
            aria-labelledby={`${baseId}-modal-title`}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{
              duration: prefersReduced
                ? MOTION_TOKENS.durations.instant
                : MOTION_TOKENS.durations.fast,
              ease: MOTION_TOKENS.easings.out,
            }}
            onClick={() => setIsOpen(false)}
            className="fixed inset-0 z-50 grid place-items-center bg-stone-950/50 p-4"
          >
            <motion.div
              layoutId={`${baseId}-card-${product.id}`}
              transition={cardTransition}
              onClick={(e) => e.stopPropagation()}
              className="w-full max-w-md rounded-3xl border border-stone-900/10 bg-white p-6 shadow-2xl dark:border-stone-100/10 dark:bg-stone-900"
            >
              <div className="mb-4 flex items-start justify-between gap-4">
                <div>
                  <motion.h3
                    id={`${baseId}-modal-title`}
                    layoutId={`${baseId}-title-${product.id}`}
                    className="text-xl font-bold text-stone-900 dark:text-stone-100"
                  >
                    {product.name}
                  </motion.h3>
                  <p className="text-xs text-stone-500 dark:text-stone-400">{product.subtitle}</p>
                </div>
                <button
                  type="button"
                  onClick={() => setIsOpen(false)}
                  aria-label="Close product details"
                  className="grid h-11 w-11 place-items-center rounded-xl bg-stone-900/5 text-sm font-bold dark:bg-stone-100/10"
                >
                  ✕
                </button>
              </div>

              {/* Follow-Through: secondary details settle 45ms after container lands */}
              <motion.div
                initial={prefersReduced ? false : { opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0 }}
                transition={
                  prefersReduced
                    ? { duration: MOTION_TOKENS.durations.instant }
                    : {
                        delay: 0.045,
                        duration: MOTION_TOKENS.durations.normal,
                        ease: MOTION_TOKENS.easings.out,
                      }
                }
                className="flex flex-col gap-4"
              >
                <p className="text-sm text-stone-700 dark:text-stone-300">{product.description}</p>
                <div className="flex items-center justify-between gap-4">
                  <span className="text-xs font-medium text-stone-500 dark:text-stone-400">
                    {product.calories}
                  </span>
                  <TactileButton
                    onClick={() => {
                      onAddToBasket?.(product);
                      setIsOpen(false);
                    }}
                  >
                    Add · {product.price}
                  </TactileButton>
                </div>
              </motion.div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}

/* ============================================================================
 * 6. MorphingIconButton — Pattern 07 & Secondary Action (Menu↔Close, Copy↔Check)
 * ========================================================================== */

export interface MorphingIconButtonProps {
  mode: 'menu' | 'copy';
  active?: boolean;
  onToggle?: (next: boolean) => void;
  copyText?: string;
  copiedFeedbackText?: string;
}

export function MorphingIconButton({
  mode,
  active: controlledActive,
  onToggle,
  copyText = 'Atelier Crème Recipe',
  copiedFeedbackText = '✓ Copiado',
}: MorphingIconButtonProps) {
  const [internalActive, setInternalActive] = useState(false);
  const prefersReduced = useReducedMotion();
  const resetTimer = useRef<number | null>(null);
  const isActive = controlledActive ?? internalActive;

  useEffect(() => {
    return () => {
      if (resetTimer.current) window.clearTimeout(resetTimer.current);
    };
  }, []);

  const handleClick = () => {
    if (mode === 'copy') {
      if (typeof navigator !== 'undefined' && navigator.clipboard) {
        navigator.clipboard.writeText(copyText).catch(() => {});
      }
      setInternalActive(true);
      onToggle?.(true);
      if (resetTimer.current) window.clearTimeout(resetTimer.current);
      resetTimer.current = window.setTimeout(() => {
        setInternalActive(false);
        onToggle?.(false);
      }, 1800);
      return;
    }

    const next = !isActive;
    setInternalActive(next);
    onToggle?.(next);
  };

  const morphTransition = prefersReduced
    ? { duration: MOTION_TOKENS.durations.instant }
    : { duration: MOTION_TOKENS.durations.normal, ease: MOTION_TOKENS.easings.inOut };

  return (
    <div className="relative inline-flex items-center">
      {/* Secondary Action floating confirmation pill for Copy mode */}
      <AnimatePresence>
        {mode === 'copy' && isActive && (
          <motion.span
            role="status"
            aria-live="polite"
            initial={prefersReduced ? { opacity: 1 } : { opacity: 0, y: 6, scale: 0.92 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: -4 }}
            transition={
              prefersReduced
                ? { duration: MOTION_TOKENS.durations.instant }
                : MOTION_TOKENS.springs.snappy
            }
            className="pointer-events-none absolute -top-9 left-1/2 -translate-x-1/2 whitespace-nowrap rounded-full bg-emerald-700 px-3 py-1 text-xs font-bold text-white shadow"
          >
            {copiedFeedbackText}
          </motion.span>
        )}
      </AnimatePresence>

      <motion.button
        type="button"
        onClick={handleClick}
        aria-pressed={mode === 'menu' ? isActive : undefined}
        whileTap={prefersReduced ? undefined : { scale: MOTION_TOKENS.scalePress }}
        transition={{ duration: MOTION_TOKENS.durations.press, ease: MOTION_TOKENS.easings.snappy }}
        className="inline-flex min-h-[44px] items-center gap-2 rounded-2xl border border-stone-900/15 bg-white px-4 text-sm font-semibold text-stone-900 dark:border-stone-100/15 dark:bg-stone-900 dark:text-stone-100"
      >
        {mode === 'menu' ? (
          <svg
            width="20"
            height="20"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2.2"
            strokeLinecap="round"
            aria-hidden="true"
          >
            <motion.line
              x1="4"
              y1="7"
              x2="20"
              y2="7"
              animate={isActive ? { y: 5, rotate: 45 } : { y: 0, rotate: 0 }}
              transition={morphTransition}
              style={{ originX: '12px', originY: '7px' }}
            />
            <motion.line
              x1="4"
              y1="12"
              x2="20"
              y2="12"
              animate={isActive ? { opacity: 0, scaleX: 0 } : { opacity: 1, scaleX: 1 }}
              transition={morphTransition}
              style={{ originX: '12px', originY: '12px' }}
            />
            <motion.line
              x1="4"
              y1="17"
              x2="20"
              y2="17"
              animate={isActive ? { y: -5, rotate: -45 } : { y: 0, rotate: 0 }}
              transition={morphTransition}
              style={{ originX: '12px', originY: '17px' }}
            />
          </svg>
        ) : (
          <svg
            width="18"
            height="18"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2.2"
            strokeLinecap="round"
            strokeLinejoin="round"
            aria-hidden="true"
          >
            <motion.g
              animate={isActive ? { opacity: 0, scale: 0.5 } : { opacity: 1, scale: 1 }}
              transition={morphTransition}
              style={{ originX: '12px', originY: '12px' }}
            >
              <rect x="9" y="9" width="13" height="13" rx="2" />
              <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" />
            </motion.g>
            <motion.path
              d="M5 13l4 4L19 7"
              className="stroke-emerald-600 dark:stroke-emerald-400"
              initial={false}
              animate={
                isActive
                  ? { pathLength: 1, opacity: 1, scale: MOTION_TOKENS.scaleEmphasis }
                  : { pathLength: 0, opacity: 0, scale: 0.7 }
              }
              transition={morphTransition}
              style={{ originX: '12px', originY: '12px' }}
            />
          </svg>
        )}
        <span>{mode === 'menu' ? (isActive ? 'Close' : 'Menu') : isActive ? 'Copied' : 'Copy'}</span>
      </motion.button>
    </div>
  );
}

/* ============================================================================
 * 7. DirectionalStepFlow — Pattern 09 (RTL-Aware Slide Direction)
 * ========================================================================== */

export interface StepDefinition {
  id: string;
  title: string;
  body: ReactNode;
}

export interface DirectionalStepFlowProps {
  steps: readonly StepDefinition[];
  dir?: 'ltr' | 'rtl';
}

export function DirectionalStepFlow({ steps, dir }: DirectionalStepFlowProps) {
  const [stepIndex, setStepIndex] = useState(0);
  const [navDir, setNavDir] = useState<1 | -1>(1);
  const prefersReduced = useReducedMotion();
  const isRtl = useIsRtl(dir);

  const go = (delta: 1 | -1) => {
    const next = stepIndex + delta;
    if (next < 0 || next >= steps.length) return;
    setNavDir(delta);
    setStepIndex(next);
  };

  /* In LTR, forward enters from +28px (right). In RTL, forward enters from -28px (left). */
  const rtlMultiplier = isRtl ? -1 : 1;
  const enterX = prefersReduced ? 0 : navDir * 28 * rtlMultiplier;
  const exitX = prefersReduced ? 0 : -navDir * 28 * rtlMultiplier;
  const activeStep = steps[stepIndex];

  return (
    <div dir={dir} className="flex flex-col gap-4">
      <div className="relative min-h-[112px] overflow-hidden rounded-2xl border border-stone-900/10 bg-white p-4 dark:border-stone-100/10 dark:bg-stone-900">
        <AnimatePresence mode="popLayout" initial={false}>
          {activeStep && (
            <motion.div
              key={activeStep.id}
              initial={{ opacity: 0, x: enterX }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: exitX }}
              transition={
                prefersReduced
                  ? { duration: MOTION_TOKENS.durations.instant }
                  : {
                      duration: MOTION_TOKENS.durations.normal,
                      ease: MOTION_TOKENS.easings.out,
                    }
              }
            >
              <h3 className="text-base font-bold text-stone-900 dark:text-stone-100">
                {activeStep.title}
              </h3>
              <div className="mt-1 text-sm text-stone-600 dark:text-stone-300">
                {activeStep.body}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <div className="flex items-center justify-between gap-2">
        <TactileButton variant="secondary" disabled={stepIndex === 0} onClick={() => go(-1)}>
          Back
        </TactileButton>
        <span className="font-mono text-xs tabular-nums text-stone-500">
          {stepIndex + 1} / {steps.length} ({isRtl ? 'RTL' : 'LTR'})
        </span>
        <TactileButton
          variant="primary"
          disabled={stepIndex === steps.length - 1}
          onClick={() => go(1)}
        >
          Next
        </TactileButton>
      </div>
    </div>
  );
}

/* ============================================================================
 * 8. SortableMenuList — Pattern 10 (FLIP Layout Animated Sorting)
 * ========================================================================== */

export interface MenuSortItem {
  id: string;
  name: string;
  price: number;
  prepMinutes: number;
}

export interface SortableMenuListProps {
  initialItems: readonly MenuSortItem[];
}

export function SortableMenuList({ initialItems }: SortableMenuListProps) {
  const [sortBy, setSortBy] = useState<'price-asc' | 'price-desc' | 'prep'>('price-asc');
  const prefersReduced = useReducedMotion();

  const sorted = useMemo(() => {
    const copy = [...initialItems];
    copy.sort((a, b) => {
      if (sortBy === 'price-asc') return a.price - b.price;
      if (sortBy === 'price-desc') return b.price - a.price;
      return a.prepMinutes - b.prepMinutes;
    });
    return copy;
  }, [initialItems, sortBy]);

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap gap-2">
        <TactileButton
          variant={sortBy === 'price-asc' ? 'primary' : 'secondary'}
          onClick={() => setSortBy('price-asc')}
        >
          Price ↑
        </TactileButton>
        <TactileButton
          variant={sortBy === 'price-desc' ? 'primary' : 'secondary'}
          onClick={() => setSortBy('price-desc')}
        >
          Price ↓
        </TactileButton>
        <TactileButton
          variant={sortBy === 'prep' ? 'primary' : 'secondary'}
          onClick={() => setSortBy('prep')}
        >
          Fastest Prep
        </TactileButton>
      </div>

      <ul className="flex flex-col gap-2">
        {sorted.map((item) => (
          <motion.li
            key={item.id}
            layout={prefersReduced ? false : 'position'}
            transition={
              prefersReduced
                ? { duration: MOTION_TOKENS.durations.instant }
                : MOTION_TOKENS.springs.gentle
            }
            className="flex min-h-[52px] items-center justify-between rounded-2xl border border-stone-900/10 bg-white px-4 py-2 dark:border-stone-100/10 dark:bg-stone-900"
          >
            <span className="font-semibold text-stone-900 dark:text-stone-100">{item.name}</span>
            <span className="flex items-center gap-4 font-mono text-xs tabular-nums text-stone-600 dark:text-stone-300">
              <span>{item.prepMinutes}m</span>
              <span className="font-bold text-amber-800 dark:text-amber-300">
                ${item.price.toFixed(2)}
              </span>
            </span>
          </motion.li>
        ))}
      </ul>
    </div>
  );
}

/* ============================================================================
 * 9. UndoableBasketList — Pattern 13 (Exact Original Slot Restoration + 6s Bar)
 * ========================================================================== */

export interface BasketItem {
  id: string;
  name: string;
  price: string;
}

interface PendingUndo {
  item: BasketItem;
  originalIndex: number;
  expiresAt: number;
}

export interface UndoableBasketListProps {
  initialItems: readonly BasketItem[];
}

export function UndoableBasketList({ initialItems }: UndoableBasketListProps) {
  const [items, setItems] = useState<BasketItem[]>(() => [...initialItems]);
  const [pendingUndo, setPendingUndo] = useState<PendingUndo | null>(null);
  const [remainingMs, setRemainingMs] = useState(0);
  const prefersReduced = useReducedMotion();

  const clearUndo = useCallback(() => {
    setPendingUndo(null);
    setRemainingMs(0);
  }, []);

  useEffect(() => {
    if (!pendingUndo) return;
    let frameId = 0;

    const tick = () => {
      const left = Math.max(0, pendingUndo.expiresAt - performance.now());
      setRemainingMs(left);
      if (left <= 0) {
        clearUndo();
        return;
      }
      frameId = window.requestAnimationFrame(tick);
    };

    frameId = window.requestAnimationFrame(tick);
    return () => window.cancelAnimationFrame(frameId);
  }, [pendingUndo, clearUndo]);

  const removeItem = (id: string) => {
    const idx = items.findIndex((entry) => entry.id === id);
    if (idx === -1) return;
    const removed = items[idx];
    setItems((prev) => prev.filter((entry) => entry.id !== id));
    setPendingUndo({
      item: removed,
      originalIndex: idx,
      expiresAt: performance.now() + MOTION_TOKENS.undoTimeoutMs,
    });
    setRemainingMs(MOTION_TOKENS.undoTimeoutMs);
  };

  const restoreToOriginalSlot = () => {
    if (!pendingUndo) return;
    const { item, originalIndex } = pendingUndo;
    clearUndo();
    setItems((prev) => {
      const next = [...prev];
      const clampedIndex = Math.min(originalIndex, next.length);
      next.splice(clampedIndex, 0, item);
      return next;
    });
  };

  const progressRatio = pendingUndo
    ? Math.max(0, Math.min(1, remainingMs / MOTION_TOKENS.undoTimeoutMs))
    : 0;

  return (
    <div className="flex flex-col gap-4">
      <ul className="flex flex-col gap-2">
        <AnimatePresence mode="popLayout" initial={false}>
          {items.map((item, idx) => (
            <motion.li
              key={item.id}
              layout={prefersReduced ? false : 'position'}
              initial={prefersReduced ? { opacity: 1 } : { opacity: 0, scale: 0.96, y: -6 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={prefersReduced ? { opacity: 0 } : { opacity: 0, scale: 0.95 }}
              transition={
                prefersReduced
                  ? { duration: MOTION_TOKENS.durations.instant }
                  : {
                      duration: MOTION_TOKENS.durations.normal,
                      ease: MOTION_TOKENS.easings.out,
                    }
              }
              className="flex min-h-[52px] items-center justify-between rounded-2xl border border-stone-900/10 bg-white px-4 py-2 dark:border-stone-100/10 dark:bg-stone-900"
            >
              <div>
                <div className="text-sm font-semibold text-stone-900 dark:text-stone-100">
                  #{idx + 1} · {item.name}
                </div>
                <div className="font-mono text-xs tabular-nums text-stone-500">{item.price}</div>
              </div>
              <TactileButton
                variant="subtle"
                aria-label={`Remove ${item.name}`}
                onClick={() => removeItem(item.id)}
              >
                Remove
              </TactileButton>
            </motion.li>
          ))}
        </AnimatePresence>
      </ul>

      <AnimatePresence>
        {pendingUndo && (
          <motion.div
            role="status"
            aria-live="polite"
            initial={prefersReduced ? { opacity: 1 } : { opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={prefersReduced ? { opacity: 0 } : { opacity: 0, y: 8 }}
            transition={{
              duration: prefersReduced
                ? MOTION_TOKENS.durations.instant
                : MOTION_TOKENS.durations.fast,
              ease: MOTION_TOKENS.easings.out,
            }}
            className="relative flex items-center justify-between gap-4 overflow-hidden rounded-2xl bg-stone-900 px-4 py-3 text-sm text-stone-50 dark:bg-stone-100 dark:text-stone-950"
          >
            <span>
              Removed <strong>{pendingUndo.item.name}</strong> (slot #{pendingUndo.originalIndex + 1})
            </span>
            <button
              type="button"
              onClick={restoreToOriginalSlot}
              className="min-h-[44px] rounded-full bg-amber-600 px-4 text-xs font-bold text-white tabular-nums"
            >
              Undo ({(remainingMs / 1000).toFixed(1)}s)
            </button>
            <div
              aria-hidden="true"
              style={{ transform: `scaleX(${progressRatio})` }}
              className="absolute inset-x-0 bottom-0 h-[3px] origin-left bg-amber-500 rtl:origin-right"
            />
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
