/**
 * UI/UX Polish — Production React + TypeScript + Tailwind Patterns (Web & PWA)
 *
 * Implements all 6 passes with strict canonical constraints:
 * - Pass 1 (Visual Hierarchy): Single dominant focal anchor (`MetricDisplay`), borderless tonal grouping.
 * - Pass 2 (8pt Spatial Grid): Strict 8px Tailwind multiples (`p-2`, `p-4`, `p-6`, `gap-2`, `gap-4`, `gap-6`)
 *   with `1` (4px) reserved strictly for micro-gaps, concentric outer/inner corner radii, and >= 48px tap targets.
 * - Pass 3 (4-Size Type Scale): Strictly 4 font sizes across the entire screen:
 *   Display (`text-[40px]`), Heading (`text-xl`), Body (`text-base`), Caption (`text-xs`) + `tabular-nums`.
 * - Pass 4 (Full-Bleed Hero): Edge-to-edge visual canvas behind PWA safe-area insets + smooth gradient scrims,
 *   plus a `tonal-header` variant for data-dense utility/SaaS screens.
 * - Pass 5 (Layered Glass): Calibrated Light/Dark translucent fills, `backdrop-blur-md backdrop-saturate-150`,
 *   1px specular border, color-tinted shadows, `prefers-reduced-transparency` & `contrast-more` fallbacks,
 *   and zero glass-on-glass nesting.
 * - Pass 6 (Ambient Light): Palette-derived 6-15% radial atmospheric glow + top-edge specular inset highlight.
 *
 * Tailwind v4 calibration note: Map `--blur-md: 16px;` in `@theme` to match the canonical `blur(16px)` token.
 */

import type { CSSProperties, ReactNode } from 'react';

/* ============================================================================
 * CANONICAL TYPE SCALE & CONCENTRIC RADIUS HELPERS
 * ========================================================================== */

/** Strictly 4 semantic font-size roles (NEVER add a 5th ad-hoc text-* size). */
export const TYPE_ROLES = {
  display: 'text-[40px] font-bold leading-[1.08] tracking-[-0.025em] tabular-nums',
  heading: 'text-xl font-semibold leading-[1.25] tracking-[-0.01em]',
  body: 'text-base font-normal leading-normal',
  caption: 'text-xs font-medium leading-[1.3] tracking-[0.01em]',
  captionUpper: 'text-xs font-medium leading-[1.3] tracking-[0.04em] uppercase',
} as const;

export type ConcentricOuterRadius = 'xl' | 'lg' | 'md';
export type SheetPadding = 'p-4' | 'p-6';

const OUTER_RADIUS_PX: Record<ConcentricOuterRadius, number> = {
  xl: 32,
  lg: 24,
  md: 16,
};

const PADDING_PX: Record<SheetPadding, number> = {
  'p-4': 16,
  'p-6': 24,
};

const OUTER_RADIUS_CLASS: Record<ConcentricOuterRadius, string> = {
  xl: 'rounded-[32px]',
  lg: 'rounded-3xl', // 24px
  md: 'rounded-2xl', // 16px
};

/**
 * Computes concentric inner corner radius: R_inner = max(8px, R_outer - padding).
 * Prevents visual corner "pinching" inside padded floating sheets.
 */
export function getConcentricInnerRadiusClass(
  outerRadius: ConcentricOuterRadius,
  padding: SheetPadding,
): 'rounded-2xl' | 'rounded-lg' {
  const innerPx = Math.max(8, OUTER_RADIUS_PX[outerRadius] - PADDING_PX[padding]);
  return innerPx >= 16 ? 'rounded-2xl' : 'rounded-lg';
}

/**
 * Shared Pass 5 + Pass 6 calibrated glass surface recipe.
 * Centralizing blur utilities keeps GPU blur layers bounded and ensures
 * consistent reduced-transparency, high-contrast, and reduced-motion fallbacks.
 */
const GLASS_SURFACE_CLASSES = [
  'border border-white/60 dark:border-white/15',
  'bg-white/75 dark:bg-slate-900/65',
  'backdrop-blur-md backdrop-saturate-150',
  'shadow-[inset_0_1px_0_rgba(255,255,255,0.88),0_20px_44px_-16px_rgba(14,50,92,0.16)]',
  'dark:shadow-[inset_0_1px_0_rgba(255,255,255,0.22),0_24px_52px_-16px_rgba(2,10,24,0.44)]',
  '[@media(prefers-reduced-transparency:reduce)]:bg-white/95',
  '[@media(prefers-reduced-transparency:reduce)]:dark:bg-slate-950/95',
  '[@media(prefers-reduced-transparency:reduce)]:backdrop-blur-none',
  'contrast-more:bg-white contrast-more:dark:bg-slate-950 contrast-more:backdrop-blur-none',
  'contrast-more:border-slate-900 contrast-more:dark:border-white',
  'motion-reduce:transition-none',
].join(' ');

/* ============================================================================
 * PRIMITIVE 1: FullBleedHeroShell (Passes 2, 4, 6 + PWA Safe Areas)
 * ========================================================================== */

export interface FullBleedHeroShellProps {
  /** Edge-to-edge hero visual (map, photography, custom SVG) behind the header. */
  hero?: ReactNode;
  /** Floating top navigation / status controls placed inside top safe area. */
  header?: ReactNode;
  /** Primary screen content (e.g. floating GlassSheet). */
  children: ReactNode;
  /** Use `'tonal-header'` for dense utility/SaaS screens without hero imagery. */
  variant?: 'hero' | 'tonal-header';
  /** Enables palette-derived 6-15% radial ambient light wash (Pass 6). */
  ambientLight?: boolean;
  className?: string;
}

export function FullBleedHeroShell({
  hero,
  header,
  children,
  variant = 'hero',
  ambientLight = true,
  className = '',
}: FullBleedHeroShellProps) {
  const safeAreaStyle: CSSProperties = {
    paddingTop: 'max(16px, env(safe-area-inset-top))',
    paddingBottom: 'max(24px, env(safe-area-inset-bottom))',
    paddingLeft: 'max(16px, env(safe-area-inset-left))',
    paddingRight: 'max(16px, env(safe-area-inset-right))',
  };

  return (
    <div
      className={[
        'relative isolate flex min-h-dvh w-full flex-col overflow-x-clip',
        'bg-[#edf4fb] text-slate-950 dark:bg-[#071222] dark:text-slate-50',
        className,
      ].join(' ')}
    >
      {/* Pass 6: Palette-derived Ambient Light (6-15% sky & horizon wash) */}
      {ambientLight && (
        <div
          aria-hidden="true"
          className="pointer-events-none fixed inset-0 z-0"
          style={{
            backgroundImage:
              'radial-gradient(ellipse 90% 48% at 50% 6%, rgba(56, 152, 236, 0.14), transparent 68%), ' +
              'radial-gradient(ellipse 75% 42% at 88% 82%, rgba(242, 168, 76, 0.09), transparent 64%)',
          }}
        />
      )}

      {/* Pass 4: Edge-to-Edge Full-Bleed Hero OR Utility Tonal Header Band */}
      {variant === 'hero' && hero ? (
        <div className="pointer-events-none absolute inset-x-0 top-0 z-0 h-[384px] overflow-hidden">
          {hero}
          {/* Smooth multi-stop top & bottom scrims (no harsh cut line) */}
          <div
            aria-hidden="true"
            className="absolute inset-x-0 top-0 h-28 bg-gradient-to-b from-[#d6ecff]/60 via-[#d6ecff]/20 to-transparent dark:from-[#061122]/60 dark:via-[#061122]/20"
          />
          <div
            aria-hidden="true"
            className="absolute inset-x-0 bottom-0 h-32 bg-gradient-to-t from-[#edf4fb] via-[#edf4fb]/70 to-transparent dark:from-[#071222] dark:via-[#071222]/70"
          />
        </div>
      ) : (
        <div
          aria-hidden="true"
          className="pointer-events-none absolute inset-x-0 top-0 z-0 h-48 bg-gradient-to-b from-sky-500/[0.10] to-transparent dark:from-sky-400/[0.12]"
        />
      )}

      {/* Foreground Content Respecting PWA Safe-Area Insets */}
      <div
        style={safeAreaStyle}
        className="relative z-10 mx-auto flex w-full max-w-md flex-1 flex-col justify-between gap-6"
      >
        {header && <header className="w-full">{header}</header>}
        <main className="flex flex-1 flex-col justify-end gap-6">{children}</main>
      </div>
    </div>
  );
}

/* ============================================================================
 * PRIMITIVE 2: MetricDisplay (Pass 1 Hierarchy + Pass 3 Display & Value/Unit)
 * ========================================================================== */

export interface MetricPart {
  value: string;
  unit?: string;
}

export interface MetricDisplayProps {
  label: string;
  parts: ReadonlyArray<MetricPart>;
  supportingText?: string;
  ariaLabel?: string;
  className?: string;
}

export function MetricDisplay({
  label,
  parts,
  supportingText,
  ariaLabel,
  className = '',
}: MetricDisplayProps) {
  return (
    <div className={['flex flex-col gap-1', className].join(' ')}>
      <span className={`${TYPE_ROLES.captionUpper} text-slate-600 dark:text-slate-400`}>
        {label}
      </span>

      {/* Value uses Display (`text-[40px]`), unit uses Heading (`text-xl`) — zero 5th size */}
      <p
        aria-label={ariaLabel}
        className="flex items-baseline gap-1 text-slate-950 dark:text-slate-50"
      >
        {parts.map((part, index) => (
          <span key={`${part.value}-${part.unit ?? index}`} className="inline-flex items-baseline">
            <span className={TYPE_ROLES.display}>{part.value}</span>
            {part.unit && (
              <span className={`${TYPE_ROLES.heading} mr-1 font-medium text-slate-600 dark:text-slate-300`}>
                {part.unit}
              </span>
            )}
          </span>
        ))}
      </p>

      {supportingText && (
        <p className={`${TYPE_ROLES.caption} text-slate-600 dark:text-slate-400`}>
          {supportingText}
        </p>
      )}
    </div>
  );
}

/* ============================================================================
 * PRIMITIVE 3: GlassSheet & GlassPill (Pass 2 Concentric + Pass 5 Glass)
 * ========================================================================== */

export interface GlassSheetProps {
  children: ReactNode;
  outerRadius?: ConcentricOuterRadius;
  padding?: SheetPadding;
  ariaLabel?: string;
  className?: string;
}

/**
 * Floating translucent detail sheet.
 * IMPORTANT: Never nest a `GlassSheet` inside another `GlassSheet` (no glass-on-glass).
 * Style child tiles with tonal fills and `getConcentricInnerRadiusClass(outerRadius, padding)`.
 */
export function GlassSheet({
  children,
  outerRadius = 'xl',
  padding = 'p-4',
  ariaLabel,
  className = '',
}: GlassSheetProps) {
  return (
    <section
      aria-label={ariaLabel}
      className={[
        'flex flex-col gap-6',
        OUTER_RADIUS_CLASS[outerRadius],
        padding,
        GLASS_SURFACE_CLASSES,
        className,
      ].join(' ')}
    >
      {children}
    </section>
  );
}

export interface GlassPillProps {
  children: ReactNode;
  tone?: 'neutral' | 'positive' | 'warning';
  className?: string;
}

const PILL_TONE_CLASSES: Record<NonNullable<GlassPillProps['tone']>, string> = {
  neutral: 'text-slate-900 dark:text-slate-100',
  positive: 'text-emerald-800 dark:text-emerald-300',
  warning: 'text-amber-800 dark:text-amber-300',
};

export function GlassPill({
  children,
  tone = 'neutral',
  className = '',
}: GlassPillProps) {
  return (
    <span
      className={[
        'inline-flex items-center gap-1 rounded-full px-4 py-1',
        TYPE_ROLES.caption,
        GLASS_SURFACE_CLASSES,
        PILL_TONE_CLASSES[tone],
        className,
      ].join(' ')}
    >
      {children}
    </span>
  );
}

/* ============================================================================
 * EXAMPLE SCREEN: FlightStatusScreen (Composing All 6 Passes)
 * ========================================================================== */

export interface FlightTelemetry {
  flightCode: string;
  originCode: string;
  originCity: string;
  destinationCode: string;
  destinationCity: string;
  remainingHours: string;
  remainingMinutes: string;
  statusLabel: string;
  arrivalTime: string;
  arrivalDetail: string;
  progressPercent: number;
  speedKmh: string;
  altitudeMeters: string;
  outsideCelsius: string;
  seat: string;
  belt: string;
}

export const DEFAULT_FLIGHT_TELEMETRY: FlightTelemetry = {
  flightCode: 'EK 001',
  originCode: 'DXB',
  originCity: 'Dubai',
  destinationCode: 'LHR',
  destinationCity: 'London',
  remainingHours: '2',
  remainingMinutes: '14',
  statusLabel: 'On time',
  arrivalTime: '14:35',
  arrivalDetail: 'GMT · Terminal 3',
  progressPercent: 68,
  speedKmh: '906',
  altitudeMeters: '11,910',
  outsideCelsius: '-56°C',
  seat: '24A',
  belt: '7',
};

function FlightHorizonArtwork() {
  return (
    <svg
      viewBox="0 0 400 384"
      preserveAspectRatio="xMidYMid slice"
      aria-hidden="true"
      className="h-full w-full"
    >
      <defs>
        <linearGradient id="rt-sky-light" x1="0.5" y1="0" x2="0.5" y2="1">
          <stop offset="0%" stopColor="#6eb2f0" />
          <stop offset="60%" stopColor="#b2d9fc" />
          <stop offset="100%" stopColor="#e6f2fc" />
        </linearGradient>
        <linearGradient id="rt-earth" x1="0.5" y1="0" x2="0.5" y2="1">
          <stop offset="0%" stopColor="#3c7fc7" stopOpacity="0.9" />
          <stop offset="100%" stopColor="#123661" stopOpacity="0.96" />
        </linearGradient>
      </defs>
      <rect width="400" height="384" fill="url(#rt-sky-light)" className="dark:opacity-25" />
      <ellipse cx="200" cy="482" rx="348" ry="266" fill="url(#rt-earth)" />
      <path
        d="M-32 270 Q200 192 432 270"
        fill="none"
        stroke="rgba(255,255,255,0.72)"
        strokeWidth="2.5"
      />
      <path
        d="M64 228 Q202 122 338 210"
        fill="none"
        stroke="rgba(15,23,42,0.25)"
        strokeWidth="2.25"
        strokeDasharray="5 6"
        strokeLinecap="round"
      />
      <path
        d="M64 228 Q162 152 250 176"
        fill="none"
        stroke="#005fcc"
        strokeWidth="3"
        strokeLinecap="round"
      />
      <circle cx="64" cy="228" r="5" fill="#005fcc" stroke="#ffffff" strokeWidth="2" />
      <circle cx="338" cy="210" r="5" fill="#ffffff" stroke="#005fcc" strokeWidth="2.5" />
      <g transform="translate(250, 176) rotate(14)">
        <path
          d="M14 0 C14 1.3 12 2.2 9.5 2.2 L2.5 2.2 L-3.5 11.5 L-6.2 11.5 L-2.6 2.2 L-8.6 2.2 L-11.2 5.4 L-13.2 5.4 L-11.7 0 L-13.2 -5.4 L-11.2 -5.4 L-8.6 -2.2 L-2.6 -2.2 L-6.2 -11.5 L-3.5 -11.5 L2.5 -2.2 L9.5 -2.2 C12 -2.2 14 -1.3 14 0 Z"
          fill="#0b172a"
          className="dark:fill-slate-50"
        />
      </g>
    </svg>
  );
}

export interface FlightStatusScreenProps {
  flight?: FlightTelemetry;
  onBack?: () => void;
  onShare?: () => void;
}

export function FlightStatusScreen({
  flight = DEFAULT_FLIGHT_TELEMETRY,
  onBack,
  onShare,
}: FlightStatusScreenProps) {
  const sheetRadius: ConcentricOuterRadius = 'xl';
  const sheetPadding: SheetPadding = 'p-4';
  const innerTileRadius = getConcentricInnerRadiusClass(sheetRadius, sheetPadding);

  const headerControls = (
    <div className="flex items-center justify-between gap-2">
      <button
        type="button"
        onClick={onBack}
        aria-label="Back to flights"
        className={[
          'inline-flex min-h-12 min-w-12 items-center justify-center rounded-full',
          'text-slate-950 dark:text-slate-50',
          'focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sky-600',
          GLASS_SURFACE_CLASSES,
        ].join(' ')}
      >
        <svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true">
          <path
            d="M12.5 4.5L7 10L12.5 15.5"
            stroke="currentColor"
            strokeWidth="1.8"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      </button>

      <div className="flex flex-col items-center gap-1">
        <span className={`${TYPE_ROLES.captionUpper} tabular-nums text-slate-900 dark:text-slate-100`}>
          {flight.flightCode}
        </span>
        <GlassPill tone="positive">
          <span
            aria-hidden="true"
            className="h-2 w-2 rounded-full bg-emerald-600 dark:bg-emerald-400"
          />
          {flight.statusLabel}
        </GlassPill>
      </div>

      <button
        type="button"
        onClick={onShare}
        aria-label="Share flight status"
        className={[
          'inline-flex min-h-12 min-w-12 items-center justify-center rounded-full',
          'text-slate-950 dark:text-slate-50',
          'focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-sky-600',
          GLASS_SURFACE_CLASSES,
        ].join(' ')}
      >
        <svg width="20" height="20" viewBox="0 0 20 20" fill="none" aria-hidden="true">
          <path
            d="M10 3.5V12.5M10 3.5L6.5 7M10 3.5L13.5 7"
            stroke="currentColor"
            strokeWidth="1.8"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <path
            d="M4.5 11.5V15C4.5 15.83 5.17 16.5 6 16.5H14C14.83 16.5 15.5 15.83 15.5 15V11.5"
            stroke="currentColor"
            strokeWidth="1.8"
            strokeLinecap="round"
          />
        </svg>
      </button>
    </div>
  );

  return (
    <FullBleedHeroShell hero={<FlightHorizonArtwork />} header={headerControls}>
      <GlassSheet
        outerRadius={sheetRadius}
        padding={sheetPadding}
        ariaLabel={`Flight ${flight.flightCode} status details`}
        className="py-6"
      >
        {/* Pass 1 Primary Anchor: Remaining Time */}
        <div className="flex items-end justify-between gap-4">
          <MetricDisplay
            label="Remaining"
            ariaLabel={`${flight.remainingHours} hours ${flight.remainingMinutes} minutes remaining`}
            parts={[
              { value: flight.remainingHours, unit: 'h' },
              { value: flight.remainingMinutes, unit: 'm' },
            ]}
          />

          <div className="flex flex-col items-end gap-1 text-right">
            <span className={`${TYPE_ROLES.captionUpper} text-slate-600 dark:text-slate-400`}>
              Arrival
            </span>
            <p className={`${TYPE_ROLES.heading} tabular-nums text-slate-950 dark:text-slate-50`}>
              {flight.arrivalTime}
            </p>
            <p className={`${TYPE_ROLES.caption} text-slate-600 dark:text-slate-400`}>
              {flight.arrivalDetail}
            </p>
          </div>
        </div>

        {/* Route Summary: Dubai (DXB) -> London (LHR) */}
        <div className="flex flex-col gap-2">
          <div className="flex items-baseline justify-between gap-4">
            <div className="flex flex-col gap-1">
              <h1 className={`${TYPE_ROLES.heading} text-slate-950 dark:text-slate-50`}>
                {flight.originCode}
              </h1>
              <span className={`${TYPE_ROLES.body} text-slate-700 dark:text-slate-300`}>
                {flight.originCity}
              </span>
            </div>

            <div className="flex flex-col items-end gap-1 text-right">
              <span className={`${TYPE_ROLES.heading} text-slate-950 dark:text-slate-50`}>
                {flight.destinationCode}
              </span>
              <span className={`${TYPE_ROLES.body} text-slate-700 dark:text-slate-300`}>
                {flight.destinationCity}
              </span>
            </div>
          </div>

          <div
            role="progressbar"
            aria-label="Flight route completion"
            aria-valuenow={flight.progressPercent}
            aria-valuemin={0}
            aria-valuemax={100}
            className="h-1 w-full overflow-hidden rounded-full bg-slate-950/10 dark:bg-white/15"
          >
            <div
              className="h-full rounded-full bg-sky-600 dark:bg-sky-400"
              style={{ width: `${flight.progressPercent}%` }}
            />
          </div>
        </div>

        {/* Telemetry Row: Tonal Inner Tiles (Concentric 16px radius, NO glass-on-glass) */}
        <div className="grid grid-cols-3 gap-2">
          <div
            className={[
              'flex flex-col gap-1 bg-slate-950/[0.04] px-2 py-4 dark:bg-white/[0.06]',
              innerTileRadius,
            ].join(' ')}
          >
            <span className={`${TYPE_ROLES.captionUpper} text-slate-600 dark:text-slate-400`}>
              Speed
            </span>
            <div className="flex flex-wrap items-baseline gap-1 tabular-nums">
              <span className={`${TYPE_ROLES.heading} text-slate-950 dark:text-slate-50`}>
                {flight.speedKmh}
              </span>
              <span className={`${TYPE_ROLES.caption} text-slate-600 dark:text-slate-300`}>
                km/h
              </span>
            </div>
          </div>

          <div
            className={[
              'flex flex-col gap-1 bg-slate-950/[0.04] px-2 py-4 dark:bg-white/[0.06]',
              innerTileRadius,
            ].join(' ')}
          >
            <span className={`${TYPE_ROLES.captionUpper} text-slate-600 dark:text-slate-400`}>
              Altitude
            </span>
            <div className="flex flex-wrap items-baseline gap-1 tabular-nums">
              <span className={`${TYPE_ROLES.heading} text-slate-950 dark:text-slate-50`}>
                {flight.altitudeMeters}
              </span>
              <span className={`${TYPE_ROLES.caption} text-slate-600 dark:text-slate-300`}>
                m
              </span>
            </div>
          </div>

          <div
            className={[
              'flex flex-col gap-1 bg-slate-950/[0.04] px-2 py-4 dark:bg-white/[0.06]',
              innerTileRadius,
            ].join(' ')}
          >
            <span className={`${TYPE_ROLES.captionUpper} text-slate-600 dark:text-slate-400`}>
              Outside
            </span>
            <span className={`${TYPE_ROLES.heading} tabular-nums text-slate-950 dark:text-slate-50`}>
              {flight.outsideCelsius}
            </span>
          </div>
        </div>

        {/* Boarding Details: Seat 24A / Belt 7 */}
        <div className="grid grid-cols-2 gap-2">
          <div
            className={[
              'flex items-center justify-between gap-2 bg-slate-950/[0.04] p-4 dark:bg-white/[0.06]',
              innerTileRadius,
            ].join(' ')}
          >
            <span className={`${TYPE_ROLES.captionUpper} text-slate-600 dark:text-slate-400`}>
              Seat
            </span>
            <span className={`${TYPE_ROLES.heading} tabular-nums text-slate-950 dark:text-slate-50`}>
              {flight.seat}
            </span>
          </div>

          <div
            className={[
              'flex items-center justify-between gap-2 bg-slate-950/[0.04] p-4 dark:bg-white/[0.06]',
              innerTileRadius,
            ].join(' ')}
          >
            <span className={`${TYPE_ROLES.captionUpper} text-slate-600 dark:text-slate-400`}>
              Belt
            </span>
            <span className={`${TYPE_ROLES.heading} tabular-nums text-slate-950 dark:text-slate-50`}>
              {flight.belt}
            </span>
          </div>
        </div>
      </GlassSheet>
    </FullBleedHeroShell>
  );
}

export default FlightStatusScreen;
