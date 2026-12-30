# Mobile Implementations: Flutter & React Native / Expo

Complete, production-grade mobile implementations of all **6 UI/UX Polish Passes** on the same **FlightTracker (`EK 001` — Dubai `DXB` → London `LHR`)** screen.

Both implementations enforce the exact canonical token contract:

| Pass | Contract Rule | Flutter Implementation | React Native / Expo Implementation |
| :--- | :--- | :--- | :--- |
| **1. Hierarchy** | `2h 14m` promoted first; muted metadata; borderless tonal grouping | Primary `Text.rich` anchor at sheet top; tonal `DecoratedBox` tiles | Primary `Text` anchor at sheet top; tonal `View` tiles |
| **2. 8pt Grid** | `8, 16, 24, 32, 48, 64` (`4` micro only); `R_outer = R_inner + pad`; `>= 48dp` targets | `PolishTokens` spacing + `innerRadius()`; `48×48` `IconButton` constraints | `spacing` + `concentricRadius()`; `minWidth/minHeight: 48` + `hitSlop` |
| **3. 4-Size Type** | Strictly 4 sizes (`40`, `20`, `16`, `12`) + tabular numerals | 4-role `TextTheme` + `FontFeature.tabularFigures()` | 4-role `typography` + `fontVariant: ['tabular-nums']` |
| **4. Full-Bleed Hero** | Edge-to-edge horizon behind status bar + smooth scrims | `extendBodyBehindAppBar: true` + `AnnotatedRegion` + `SafeArea` | `StatusBar translucent` + `useSafeAreaInsets()` + `LinearGradient` |
| **5. Layered Glass** | Calibrated Light/Dark `blur(16)`, 1px border, high-contrast/reduced-transparency fallback | `RepaintBoundary` → `ClipRRect` → `BackdropFilter` + `MediaQuery.highContrastOf` | `expo-blur` `BlurView` (iOS) + Android high-opacity fallback + `AccessibilityInfo.isReduceTransparencyEnabled()` |
| **6. Ambient Light** | Palette-derived 6–15% glow + top-edge specular rim + color-tinted shadow | `RadialGradient` ambient layer + top specular hairline + tinted `BoxShadow` | Layered `LinearGradient` atmospheric wash + top specular hairline + tinted shadow |

---

## Section A: Flutter (Dart / Material 3)

### 1. Canonical Design Tokens (`lib/theme/polish_tokens.dart`)

Define spacing, concentric radii, glass surfaces, and palette-derived ambient light inside a strongly typed `ThemeExtension` alongside a strict 4-size Material 3 `TextTheme`.

```dart
import 'dart:math' as math;
import 'dart:ui' show FontFeature, lerpDouble;
import 'package:flutter/material.dart';

@immutable
class PolishTokens extends ThemeExtension<PolishTokens> {
  const PolishTokens({
    // Pass 2: 8pt spacing (space1 = 4.0 strictly for micro-gaps)
    this.space1 = 4.0,
    this.space2 = 8.0,
    this.space4 = 16.0,
    this.space6 = 24.0,
    this.space8 = 32.0,
    this.space12 = 48.0,
    this.space16 = 64.0,
    // Pass 2: Concentric corner radii
    this.radiusSm = 8.0,
    this.radiusMd = 16.0,
    this.radiusLg = 24.0,
    this.radiusXl = 32.0,
    this.radiusPill = 9999.0,
    // Pass 5: Glass & elevation tokens
    required this.glassFill,
    required this.glassFillHighContrast,
    required this.glassBorder,
    required this.glassSpecular,
    this.glassBlurSigma = 16.0,
    required this.glassShadowColor,
    // Pass 6: Ambient light & scrims
    required this.canvasBg,
    required this.tonalTileBg,
    required this.ambientPrimary,
    required this.ambientSecondary,
    required this.scrimTop,
    required this.scrimBottom,
    // Semantic foregrounds & status (WCAG AA >= 4.5:1)
    required this.textPrimary,
    required this.textSecondary,
    required this.textMuted,
    required this.accentPrimary,
    required this.statusPositive,
  });

  final double space1;
  final double space2;
  final double space4;
  final double space6;
  final double space8;
  final double space12;
  final double space16;

  final double radiusSm;
  final double radiusMd;
  final double radiusLg;
  final double radiusXl;
  final double radiusPill;

  final Color glassFill;
  final Color glassFillHighContrast;
  final Color glassBorder;
  final Color glassSpecular;
  final double glassBlurSigma;
  final Color glassShadowColor;

  final Color canvasBg;
  final Color tonalTileBg;
  final Color ambientPrimary;
  final Color ambientSecondary;
  final Color scrimTop;
  final Color scrimBottom;

  final Color textPrimary;
  final Color textSecondary;
  final Color textMuted;
  final Color accentPrimary;
  final Color statusPositive;

  /// Concentric radius helper: R_inner = max(radiusSm, R_outer - padding).
  double innerRadius(double outerRadius, double padding) =>
      math.max(radiusSm, outerRadius - padding);

  factory PolishTokens.light() => const PolishTokens(
        glassFill: Color(0xC2FFFFFF), // ~76% white
        glassFillHighContrast: Color(0xFFFFFFFF),
        glassBorder: Color(0xADFFFFFF), // ~68% crisp highlight
        glassSpecular: Color(0xEBFFFFFF), // ~92% top specular rim
        glassShadowColor: Color(0x290E325C), // Color-tinted navy shadow (16%)
        canvasBg: Color(0xFFEDF4FB),
        tonalTileBg: Color(0x0D0F2644), // 5% slate tint (no glass-on-glass)
        ambientPrimary: Color(0x243898EC), // 14% sky cerulean wash
        ambientSecondary: Color(0x1AF2A84C), // 10% warm horizon wash
        scrimTop: Color(0x8FD6ECFF),
        scrimBottom: Color(0xFFEDF4FB),
        textPrimary: Color(0xFF0B172A),
        textSecondary: Color(0xFF304763),
        textMuted: Color(0xFF4B617C),
        accentPrimary: Color(0xFF005FCC),
        statusPositive: Color(0xFF0A7449),
      );

  factory PolishTokens.dark() => const PolishTokens(
        glassFill: Color(0xA80D192C), // ~66% deep slate glass
        glassFillHighContrast: Color(0xFF0E1C31),
        glassBorder: Color(0x26FFFFFF), // ~15% crisp rim
        glassSpecular: Color(0x3DFFFFFF), // ~24% top specular rim
        glassShadowColor: Color(0x70020A18), // Color-tinted deep navy shadow
        canvasBg: Color(0xFF071222),
        tonalTileBg: Color(0x12BADAFF), // 7% pale sky tint
        ambientPrimary: Color(0x263898EC), // 15% stratosphere wash
        ambientSecondary: Color(0x14F2A84C), // 8% warm dawn horizon wash
        scrimTop: Color(0x85061122),
        scrimBottom: Color(0xFF071222),
        textPrimary: Color(0xFFF1F6FD),
        textSecondary: Color(0xFFBDD0E6),
        textMuted: Color(0xFF8EA7C4),
        accentPrimary: Color(0xFF63B3FF),
        statusPositive: Color(0xFF34D399),
      );

  @override
  PolishTokens copyWith({
    Color? glassFill,
    Color? glassFillHighContrast,
    Color? glassBorder,
    Color? glassSpecular,
    double? glassBlurSigma,
    Color? glassShadowColor,
    Color? canvasBg,
    Color? tonalTileBg,
    Color? ambientPrimary,
    Color? ambientSecondary,
    Color? scrimTop,
    Color? scrimBottom,
    Color? textPrimary,
    Color? textSecondary,
    Color? textMuted,
    Color? accentPrimary,
    Color? statusPositive,
  }) {
    return PolishTokens(
      glassFill: glassFill ?? this.glassFill,
      glassFillHighContrast: glassFillHighContrast ?? this.glassFillHighContrast,
      glassBorder: glassBorder ?? this.glassBorder,
      glassSpecular: glassSpecular ?? this.glassSpecular,
      glassBlurSigma: glassBlurSigma ?? this.glassBlurSigma,
      glassShadowColor: glassShadowColor ?? this.glassShadowColor,
      canvasBg: canvasBg ?? this.canvasBg,
      tonalTileBg: tonalTileBg ?? this.tonalTileBg,
      ambientPrimary: ambientPrimary ?? this.ambientPrimary,
      ambientSecondary: ambientSecondary ?? this.ambientSecondary,
      scrimTop: scrimTop ?? this.scrimTop,
      scrimBottom: scrimBottom ?? this.scrimBottom,
      textPrimary: textPrimary ?? this.textPrimary,
      textSecondary: textSecondary ?? this.textSecondary,
      textMuted: textMuted ?? this.textMuted,
      accentPrimary: accentPrimary ?? this.accentPrimary,
      statusPositive: statusPositive ?? this.statusPositive,
    );
  }

  @override
  PolishTokens lerp(ThemeExtension<PolishTokens>? other, double t) {
    if (other is! PolishTokens) return this;
    return PolishTokens(
      glassFill: Color.lerp(glassFill, other.glassFill, t)!,
      glassFillHighContrast:
          Color.lerp(glassFillHighContrast, other.glassFillHighContrast, t)!,
      glassBorder: Color.lerp(glassBorder, other.glassBorder, t)!,
      glassSpecular: Color.lerp(glassSpecular, other.glassSpecular, t)!,
      glassBlurSigma: lerpDouble(glassBlurSigma, other.glassBlurSigma, t)!,
      glassShadowColor: Color.lerp(glassShadowColor, other.glassShadowColor, t)!,
      canvasBg: Color.lerp(canvasBg, other.canvasBg, t)!,
      tonalTileBg: Color.lerp(tonalTileBg, other.tonalTileBg, t)!,
      ambientPrimary: Color.lerp(ambientPrimary, other.ambientPrimary, t)!,
      ambientSecondary: Color.lerp(ambientSecondary, other.ambientSecondary, t)!,
      scrimTop: Color.lerp(scrimTop, other.scrimTop, t)!,
      scrimBottom: Color.lerp(scrimBottom, other.scrimBottom, t)!,
      textPrimary: Color.lerp(textPrimary, other.textPrimary, t)!,
      textSecondary: Color.lerp(textSecondary, other.textSecondary, t)!,
      textMuted: Color.lerp(textMuted, other.textMuted, t)!,
      accentPrimary: Color.lerp(accentPrimary, other.accentPrimary, t)!,
      statusPositive: Color.lerp(statusPositive, other.statusPositive, t)!,
    );
  }
}

/// Pass 3: Strictly 4 font sizes across the entire Material 3 TextTheme.
/// Never introduce a 5th ad-hoc `fontSize` inside widgets.
TextTheme buildPolishTextTheme(PolishTokens tokens) {
  const tabular = [FontFeature.tabularFigures()];

  return TextTheme(
    // Role 1: Display (40px) — single focal metric (e.g., "2h 14m")
    displayLarge: TextStyle(
      fontSize: 40.0,
      fontWeight: FontWeight.w700,
      height: 1.08,
      letterSpacing: -1.0, // -0.025em
      color: tokens.textPrimary,
      fontFeatures: tabular,
    ),
    // Role 2: Heading (20px) — route codes, metric values, sheet headers
    titleLarge: TextStyle(
      fontSize: 20.0,
      fontWeight: FontWeight.w600,
      height: 1.25,
      letterSpacing: -0.2,
      color: tokens.textPrimary,
      fontFeatures: tabular,
    ),
    // Role 3: Body (16px) — city names, primary readable copy
    bodyLarge: TextStyle(
      fontSize: 16.0,
      fontWeight: FontWeight.w400,
      height: 1.5,
      letterSpacing: 0.0,
      color: tokens.textSecondary,
    ),
    // Role 4: Caption (12px) — uppercase field labels, units, status pills
    labelMedium: TextStyle(
      fontSize: 12.0,
      fontWeight: FontWeight.w500,
      height: 1.3,
      letterSpacing: 0.48, // +0.04em for uppercase clarity
      color: tokens.textMuted,
      fontFeatures: tabular,
    ),
  );
}

ThemeData buildPolishTheme(Brightness brightness) {
  final tokens =
      brightness == Brightness.dark ? PolishTokens.dark() : PolishTokens.light();
  return ThemeData(
    useMaterial3: true,
    brightness: brightness,
    scaffoldBackgroundColor: tokens.canvasBg,
    textTheme: buildPolishTextTheme(tokens),
    extensions: [tokens],
  );
}
```

### 2. GPU-Safe Layered Glass Widget (`lib/widgets/glass_surface.dart`)

Isolates `BackdropFilter` inside a `RepaintBoundary`, applies a crisp 1px border and top-edge specular highlight, and automatically drops blur for opaque high-contrast legibility when `MediaQuery.highContrastOf(context)` is enabled.

```dart
import 'dart:ui' show ImageFilter;
import 'package:flutter/material.dart';
import '../theme/polish_tokens.dart';

class GlassSurface extends StatelessWidget {
  const GlassSurface({
    super.key,
    required this.child,
    this.borderRadius,
    this.padding,
    this.reduceTransparency = false,
  });

  final Widget child;
  final double? borderRadius;
  final EdgeInsetsGeometry? padding;
  final bool reduceTransparency;

  @override
  Widget build(BuildContext context) {
    final tokens = Theme.of(context).extension<PolishTokens>()!;
    final highContrast = MediaQuery.highContrastOf(context);
    final useSolidFallback = highContrast || reduceTransparency;
    final radius = BorderRadius.circular(borderRadius ?? tokens.radiusXl);

    final surfaceDecoration = BoxDecoration(
      color: useSolidFallback ? tokens.glassFillHighContrast : tokens.glassFill,
      borderRadius: radius,
      border: Border.all(
        color: highContrast ? tokens.textPrimary : tokens.glassBorder,
        width: 1.0,
      ),
      boxShadow: [
        BoxShadow(
          color: tokens.glassShadowColor,
          blurRadius: 40.0,
          offset: const Offset(0, 16),
          spreadRadius: -12.0,
        ),
      ],
    );

    final innerContent = Stack(
      children: [
        // Pass 6: Top-edge specular inset highlight
        Positioned(
          top: 0,
          left: 0,
          right: 0,
          child: IgnorePointer(
            child: Container(
              height: 1.0,
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  colors: [
                    tokens.glassSpecular.withValues(alpha: 0.0),
                    tokens.glassSpecular,
                    tokens.glassSpecular.withValues(alpha: 0.0),
                  ],
                ),
              ),
            ),
          ),
        ),
        Padding(
          padding: padding ?? EdgeInsets.zero,
          child: child,
        ),
      ],
    );

    if (useSolidFallback) {
      return DecoratedBox(
        decoration: surfaceDecoration,
        child: ClipRRect(borderRadius: radius, child: innerContent),
      );
    }

    // RepaintBoundary prevents sibling animations from re-blurring this layer.
    // GPU budget: keep <= 2-3 live BackdropFilter surfaces visible simultaneously.
    return RepaintBoundary(
      child: DecoratedBox(
        decoration: BoxDecoration(
          borderRadius: radius,
          boxShadow: surfaceDecoration.boxShadow,
        ),
        child: ClipRRect(
          borderRadius: radius,
          child: BackdropFilter(
            filter: ImageFilter.blur(
              sigmaX: tokens.glassBlurSigma,
              sigmaY: tokens.glassBlurSigma,
              tileMode: TileMode.clamp,
            ),
            child: DecoratedBox(
              decoration: surfaceDecoration.copyWith(boxShadow: const []),
              child: innerContent,
            ),
          ),
        ),
      ),
    );
  }
}
```

### 3. Complete FlightTracker Screen (`lib/screens/flight_tracker_screen.dart`)

```dart
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import '../theme/polish_tokens.dart';
import '../widgets/glass_surface.dart';

class FlightTrackerScreen extends StatelessWidget {
  const FlightTrackerScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final tokens = theme.extension<PolishTokens>()!;
    final text = theme.textTheme;
    final isDark = theme.brightness == Brightness.dark;

    // Concentric math: outer 32 - padding 16 = inner 16
    final sheetRadius = tokens.radiusXl;
    final sheetPadding = tokens.space4;
    final innerTileRadius = tokens.innerRadius(sheetRadius, sheetPadding);

    return AnnotatedRegion<SystemUiOverlayStyle>(
      value: isDark ? SystemUiOverlayStyle.light : SystemUiOverlayStyle.dark,
      child: Scaffold(
        extendBodyBehindAppBar: true,
        backgroundColor: tokens.canvasBg,
        body: Stack(
          fit: StackFit.expand,
          children: [
            // Pass 6: Palette-derived Ambient Radial Light (6-15% opacity)
            DecoratedBox(
              decoration: BoxDecoration(
                color: tokens.canvasBg,
                gradient: RadialGradient(
                  center: const Alignment(0.0, -0.85),
                  radius: 1.15,
                  colors: [tokens.ambientPrimary, tokens.canvasBg],
                ),
              ),
            ),
            DecoratedBox(
              decoration: BoxDecoration(
                gradient: RadialGradient(
                  center: const Alignment(0.85, 0.72),
                  radius: 0.9,
                  colors: [tokens.ambientSecondary, Colors.transparent],
                ),
              ),
            ),

            // Pass 4: Full-Bleed Edge-to-Edge Horizon Hero + Multi-Stop Easing Scrims
            Positioned(
              top: 0,
              left: 0,
              right: 0,
              height: 384.0,
              child: Stack(
                fit: StackFit.expand,
                children: [
                  CustomPaint(
                    painter: _HorizonArcPainter(
                      isDark: isDark,
                      accent: tokens.accentPrimary,
                    ),
                  ),
                  // 3-stop top scrim for status bar contrast
                  Align(
                    alignment: Alignment.topCenter,
                    child: Container(
                      height: 112.0,
                      decoration: BoxDecoration(
                        gradient: LinearGradient(
                          begin: Alignment.topCenter,
                          end: Alignment.bottomCenter,
                          stops: const [0.0, 0.45, 1.0],
                          colors: [
                            tokens.scrimTop,
                            tokens.scrimTop.withValues(alpha: 0.24),
                            Colors.transparent,
                          ],
                        ),
                      ),
                    ),
                  ),
                  // 4-stop bottom scrim melting hero smoothly into canvas
                  Align(
                    alignment: Alignment.bottomCenter,
                    child: Container(
                      height: 128.0,
                      decoration: BoxDecoration(
                        gradient: LinearGradient(
                          begin: Alignment.topCenter,
                          end: Alignment.bottomCenter,
                          stops: const [0.0, 0.38, 0.74, 1.0],
                          colors: [
                            tokens.scrimBottom.withValues(alpha: 0.0),
                            tokens.scrimBottom.withValues(alpha: 0.38),
                            tokens.scrimBottom.withValues(alpha: 0.84),
                            tokens.scrimBottom,
                          ],
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),

            // Foreground SafeArea Layer: Floating Nav + Floating Glass Sheet
            // Live BackdropFilter budget: strictly 3 regions (Back, Share, Detail Sheet).
            SafeArea(
              child: Padding(
                padding: EdgeInsets.symmetric(
                  horizontal: tokens.space4,
                  vertical: tokens.space2,
                ),
                child: Column(
                  children: [
                    // Floating Top Controls (48x48 touch targets)
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        GlassSurface(
                          borderRadius: tokens.radiusPill,
                          child: IconButton(
                            onPressed: () => Navigator.maybePop(context),
                            tooltip: 'Back to flights',
                            constraints: BoxConstraints(
                              minWidth: tokens.space12,
                              minHeight: tokens.space12,
                            ),
                            icon: Icon(
                              Icons.chevron_left_rounded,
                              color: tokens.textPrimary,
                            ),
                          ),
                        ),
                        Column(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            Text('EK 001', style: text.labelMedium),
                            SizedBox(height: tokens.space1),
                            // Non-blurred elevated status pill keeps live blurs <= 3
                            Container(
                              padding: EdgeInsets.symmetric(
                                horizontal: tokens.space4,
                                vertical: tokens.space1,
                              ),
                              decoration: BoxDecoration(
                                color: tokens.glassFillHighContrast
                                    .withValues(alpha: 0.92),
                                borderRadius:
                                    BorderRadius.circular(tokens.radiusPill),
                                border: Border.all(
                                  color: tokens.glassBorder,
                                  width: 1.0,
                                ),
                                boxShadow: [
                                  BoxShadow(
                                    color: tokens.glassShadowColor,
                                    blurRadius: 16.0,
                                    offset: const Offset(0, 4),
                                    spreadRadius: -4.0,
                                  ),
                                ],
                              ),
                              child: Row(
                                mainAxisSize: MainAxisSize.min,
                                children: [
                                  Container(
                                    width: tokens.space2,
                                    height: tokens.space2,
                                    decoration: BoxDecoration(
                                      color: tokens.statusPositive,
                                      shape: BoxShape.circle,
                                    ),
                                  ),
                                  SizedBox(width: tokens.space1),
                                  Text(
                                    'On time',
                                    style: text.labelMedium?.copyWith(
                                      color: tokens.statusPositive,
                                      letterSpacing: 0.12,
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          ],
                        ),
                        GlassSurface(
                          borderRadius: tokens.radiusPill,
                          child: IconButton(
                            onPressed: () {},
                            tooltip: 'Share flight status',
                            constraints: BoxConstraints(
                              minWidth: tokens.space12,
                              minHeight: tokens.space12,
                            ),
                            icon: Icon(
                              Icons.ios_share_rounded,
                              color: tokens.textPrimary,
                            ),
                          ),
                        ),
                      ],
                    ),

                    const Spacer(),

                    // Pass 5: Floating Layered Glass Sheet (Outer 32px, Pad 16px)
                    GlassSurface(
                      borderRadius: sheetRadius,
                      padding: EdgeInsets.symmetric(
                        horizontal: sheetPadding,
                        vertical: tokens.space6,
                      ),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          // Pass 1 Primary Anchor: Remaining Time (2h 14m)
                          Row(
                            crossAxisAlignment: CrossAxisAlignment.end,
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text('REMAINING', style: text.labelMedium),
                                  SizedBox(height: tokens.space1),
                                  Semantics(
                                    label: '2 hours 14 minutes remaining',
                                    child: Text.rich(
                                      TextSpan(
                                        children: [
                                          TextSpan(text: '2', style: text.displayLarge),
                                          TextSpan(
                                            text: 'h ',
                                            style: text.titleLarge?.copyWith(
                                              color: tokens.textSecondary,
                                              fontWeight: FontWeight.w500,
                                            ),
                                          ),
                                          TextSpan(text: '14', style: text.displayLarge),
                                          TextSpan(
                                            text: 'm',
                                            style: text.titleLarge?.copyWith(
                                              color: tokens.textSecondary,
                                              fontWeight: FontWeight.w500,
                                            ),
                                          ),
                                        ],
                                      ),
                                    ),
                                  ),
                                ],
                              ),
                              Column(
                                crossAxisAlignment: CrossAxisAlignment.end,
                                children: [
                                  Text('ARRIVAL', style: text.labelMedium),
                                  SizedBox(height: tokens.space1),
                                  Text('14:35', style: text.titleLarge),
                                  Text(
                                    'GMT · Terminal 3',
                                    style: text.labelMedium?.copyWith(
                                      letterSpacing: 0.12,
                                    ),
                                  ),
                                ],
                              ),
                            ],
                          ),

                          SizedBox(height: tokens.space6),

                          // Route Header: Dubai DXB -> London LHR
                          Row(
                            mainAxisAlignment: MainAxisAlignment.spaceBetween,
                            children: [
                              Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Text('DXB', style: text.titleLarge),
                                  SizedBox(height: tokens.space1),
                                  Text('Dubai', style: text.bodyLarge),
                                ],
                              ),
                              Column(
                                crossAxisAlignment: CrossAxisAlignment.end,
                                children: [
                                  Text('LHR', style: text.titleLarge),
                                  SizedBox(height: tokens.space1),
                                  Text('London', style: text.bodyLarge),
                                ],
                              ),
                            ],
                          ),
                          SizedBox(height: tokens.space2),
                          ClipRRect(
                            borderRadius: BorderRadius.circular(tokens.radiusPill),
                            child: LinearProgressIndicator(
                              value: 0.68,
                              minHeight: tokens.space1,
                              backgroundColor: tokens.tonalTileBg,
                              valueColor: AlwaysStoppedAnimation(tokens.accentPrimary),
                            ),
                          ),

                          SizedBox(height: tokens.space6),

                          // Telemetry Row (Tonal inner tiles — NO glass-on-glass)
                          Row(
                            children: [
                              Expanded(
                                child: _MetricTile(
                                  label: 'SPEED',
                                  value: '906',
                                  unit: 'km/h',
                                  radius: innerTileRadius,
                                ),
                              ),
                              SizedBox(width: tokens.space2),
                              Expanded(
                                child: _MetricTile(
                                  label: 'ALTITUDE',
                                  value: '11,910',
                                  unit: 'm',
                                  radius: innerTileRadius,
                                ),
                              ),
                              SizedBox(width: tokens.space2),
                              Expanded(
                                child: _MetricTile(
                                  label: 'OUTSIDE',
                                  value: '-56°C',
                                  radius: innerTileRadius,
                                ),
                              ),
                            ],
                          ),

                          SizedBox(height: tokens.space2),

                          // Boarding Details: Seat 24A / Belt 7
                          Row(
                            children: [
                              Expanded(
                                child: _BoardingTile(
                                  label: 'SEAT',
                                  value: '24A',
                                  radius: innerTileRadius,
                                ),
                              ),
                              SizedBox(width: tokens.space2),
                              Expanded(
                                child: _BoardingTile(
                                  label: 'BELT',
                                  value: '7',
                                  radius: innerTileRadius,
                                ),
                              ),
                            ],
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _MetricTile extends StatelessWidget {
  const _MetricTile({
    required this.label,
    required this.value,
    this.unit,
    required this.radius,
  });

  final String label;
  final String value;
  final String? unit;
  final double radius;

  @override
  Widget build(BuildContext context) {
    final tokens = Theme.of(context).extension<PolishTokens>()!;
    final text = Theme.of(context).textTheme;

    return Container(
      padding: EdgeInsets.symmetric(
        horizontal: tokens.space2,
        vertical: tokens.space4,
      ),
      decoration: BoxDecoration(
        color: tokens.tonalTileBg,
        borderRadius: BorderRadius.circular(radius),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(label, style: text.labelMedium),
          SizedBox(height: tokens.space1),
          Wrap(
            crossAxisAlignment: WrapCrossAlignment.baseline,
            textBaseline: TextBaseline.alphabetic,
            spacing: tokens.space1,
            children: [
              Text(value, style: text.titleLarge),
              if (unit != null)
                Text(
                  unit!,
                  style: text.labelMedium?.copyWith(
                    color: tokens.textSecondary,
                    letterSpacing: 0.12,
                  ),
                ),
            ],
          ),
        ],
      ),
    );
  }
}

class _BoardingTile extends StatelessWidget {
  const _BoardingTile({
    required this.label,
    required this.value,
    required this.radius,
  });

  final String label;
  final String value;
  final double radius;

  @override
  Widget build(BuildContext context) {
    final tokens = Theme.of(context).extension<PolishTokens>()!;
    final text = Theme.of(context).textTheme;

    return Container(
      padding: EdgeInsets.all(tokens.space4),
      decoration: BoxDecoration(
        color: tokens.tonalTileBg,
        borderRadius: BorderRadius.circular(radius),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Text(label, style: text.labelMedium),
          Text(value, style: text.titleLarge),
        ],
      ),
    );
  }
}

/// Offline vector painter for the curved Earth limb and DXB -> LHR geodesic arc.
class _HorizonArcPainter extends CustomPainter {
  const _HorizonArcPainter({required this.isDark, required this.accent});

  final bool isDark;
  final Color accent;

  @override
  void paint(Canvas canvas, Size size) {
    final skyPaint = Paint()
      ..shader = LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: isDark
            ? const [Color(0xFF041022), Color(0xFF0C2647), Color(0xFF18436E)]
            : const [Color(0xFF73B6F2), Color(0xFFB4DAFC), Color(0xFFE6F2FC)],
      ).createShader(Offset.zero & size);
    canvas.drawRect(Offset.zero & size, skyPaint);

    // Curved Earth limb
    final earthRect = Rect.fromCenter(
      center: Offset(size.width * 0.5, size.height * 1.28),
      width: size.width * 1.75,
      height: size.height * 1.38,
    );
    final earthPaint = Paint()
      ..shader = LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: isDark
            ? const [Color(0xFF103258), Color(0xFF061426)]
            : const [Color(0xFF4D8FD6), Color(0xFF1E4D82)],
      ).createShader(earthRect);
    canvas.drawOval(earthRect, earthPaint);

    // Geodesic flight arc (DXB -> LHR)
    final fullArc = Path()
      ..moveTo(size.width * 0.16, size.height * 0.58)
      ..quadraticBezierTo(
        size.width * 0.50,
        size.height * 0.30,
        size.width * 0.84,
        size.height * 0.53,
      );
    final trackPaint = Paint()
      ..color = (isDark ? Colors.white : const Color(0xFF0B172A))
          .withValues(alpha: 0.24)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.0;
    canvas.drawPath(fullArc, trackPaint);

    final activeArc = Path()
      ..moveTo(size.width * 0.16, size.height * 0.58)
      ..quadraticBezierTo(
        size.width * 0.40,
        size.height * 0.38,
        size.width * 0.62,
        size.height * 0.44,
      );
    final activePaint = Paint()
      ..color = accent
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round
      ..strokeWidth = 3.0;
    canvas.drawPath(activeArc, activePaint);
  }

  @override
  bool shouldRepaint(_HorizonArcPainter oldDelegate) =>
      oldDelegate.isDark != isDark || oldDelegate.accent != accent;
}
```

> **Flutter Performance & Accessibility Guardrails**
> - Wrap every `BackdropFilter` inside a `RepaintBoundary` and limit screens to **2–3 simultaneous live blur regions**. Never place `BackdropFilter` inside fast-scrolling `ListView.builder` cells.
> - Respect `MediaQuery.highContrastOf(context)` to switch glass surfaces to crisp opaque high-contrast fills automatically.

---

## Section B: React Native / Expo (TypeScript)

Required Expo packages: `react-native-safe-area-context`, `expo-blur`, `expo-linear-gradient`.

### 1. Canonical Design Tokens (`src/theme/designTokens.ts`)

```ts
import type { TextStyle } from 'react-native';

/** Pass 2: Strict 8pt Spatial Grid (`space1` = 4px micro-gaps ONLY). */
export const spacing = {
  space1: 4,
  space2: 8,
  space4: 16,
  space6: 24,
  space8: 32,
  space12: 48,
  space16: 64,
} as const;

/** Pass 2: Concentric Corner Radii (R_outer = R_inner + padding). */
export const radii = {
  sm: 8,
  md: 16,
  lg: 24,
  xl: 32,
  pill: 9999,
} as const;

export function concentricRadius(outerRadius: number, padding: number): number {
  return Math.max(radii.sm, outerRadius - padding);
}

/**
 * Pass 3: Strictly 4 Semantic Font Sizes across the entire app.
 * Numeric roles enforce `fontVariant: ['tabular-nums']` on both iOS and Android.
 */
export const typography = {
  display: {
    fontSize: 40,
    fontWeight: '700',
    lineHeight: 44, // ~1.08x
    letterSpacing: -1.0, // -0.025em
    fontVariant: ['tabular-nums'],
  } satisfies TextStyle,

  heading: {
    fontSize: 20,
    fontWeight: '600',
    lineHeight: 25, // 1.25x
    letterSpacing: -0.2,
    fontVariant: ['tabular-nums'],
  } satisfies TextStyle,

  body: {
    fontSize: 16,
    fontWeight: '400',
    lineHeight: 24, // 1.5x
    letterSpacing: 0,
  } satisfies TextStyle,

  caption: {
    fontSize: 12,
    fontWeight: '500',
    lineHeight: 16, // ~1.3x
    letterSpacing: 0.12,
    fontVariant: ['tabular-nums'],
  } satisfies TextStyle,

  captionUpper: {
    fontSize: 12,
    fontWeight: '500',
    lineHeight: 16,
    letterSpacing: 0.48, // +0.04em uppercase
    textTransform: 'uppercase',
    fontVariant: ['tabular-nums'],
  } satisfies TextStyle,
} as const;

export interface ThemePalette {
  mode: 'light' | 'dark';
  canvasBg: string;
  tonalTileBg: string;
  textPrimary: string;
  textSecondary: string;
  textMuted: string;
  accentPrimary: string;
  statusPositive: string;
  // Pass 5: Calibrated Glass + Android / ReduceTransparency high-opacity fallback
  glassTint: 'light' | 'dark';
  glassOverlayIos: string;
  glassFallbackOpaque: string;
  glassBorder: string;
  glassSpecular: string;
  glassShadowColor: string;
  // Pass 4 & 6: Atmospheric sky & multi-stop scrim / ambient wash stops
  skyGradient: readonly [string, string, string];
  scrimTop: readonly [string, string, string];
  scrimBottom: readonly [string, string, string, string];
  ambientWash: readonly [string, string];
}

export const themes: Record<'light' | 'dark', ThemePalette> = {
  light: {
    mode: 'light',
    canvasBg: '#EDF4FB',
    tonalTileBg: 'rgba(15, 38, 68, 0.05)',
    textPrimary: '#0B172A',
    textSecondary: '#304763',
    textMuted: '#4B617C',
    accentPrimary: '#005FCC',
    statusPositive: '#0A7449',
    glassTint: 'light',
    glassOverlayIos: 'rgba(255, 255, 255, 0.62)',
    glassFallbackOpaque: 'rgba(255, 255, 255, 0.94)',
    glassBorder: 'rgba(255, 255, 255, 0.68)',
    glassSpecular: 'rgba(255, 255, 255, 0.92)',
    glassShadowColor: '#0E325C',
    skyGradient: ['#73B6F2', '#B4DAFC', '#E6F2FC'],
    scrimTop: [
      'rgba(214, 236, 255, 0.58)',
      'rgba(214, 236, 255, 0.24)',
      'rgba(214, 236, 255, 0)',
    ],
    scrimBottom: [
      'rgba(237, 244, 251, 0)',
      'rgba(237, 244, 251, 0.35)',
      'rgba(237, 244, 251, 0.82)',
      '#EDF4FB',
    ],
    ambientWash: ['rgba(56, 152, 236, 0.14)', 'rgba(242, 168, 76, 0.09)'],
  },
  dark: {
    mode: 'dark',
    canvasBg: '#071222',
    tonalTileBg: 'rgba(186, 218, 255, 0.07)',
    textPrimary: '#F1F6FD',
    textSecondary: '#BDD0E6',
    textMuted: '#8EA7C4',
    accentPrimary: '#63B3FF',
    statusPositive: '#34D399',
    glassTint: 'dark',
    glassOverlayIos: 'rgba(13, 25, 44, 0.54)',
    glassFallbackOpaque: 'rgba(14, 28, 49, 0.92)',
    glassBorder: 'rgba(255, 255, 255, 0.15)',
    glassSpecular: 'rgba(255, 255, 255, 0.24)',
    glassShadowColor: '#020A18',
    skyGradient: ['#041022', '#0C2647', '#18436E'],
    scrimTop: [
      'rgba(6, 17, 34, 0.58)',
      'rgba(6, 17, 34, 0.24)',
      'rgba(6, 17, 34, 0)',
    ],
    scrimBottom: [
      'rgba(7, 18, 34, 0)',
      'rgba(7, 18, 34, 0.42)',
      'rgba(7, 18, 34, 0.86)',
      '#071222',
    ],
    ambientWash: ['rgba(56, 152, 236, 0.15)', 'rgba(242, 168, 76, 0.08)'],
  },
};
```

### 2. Accessibility Hook & Cross-Platform Glass Surface (`src/components/GlassSurface.tsx`)

Uses `BlurView` from `expo-blur` on iOS while automatically engaging a high-opacity frosted fallback on Android (avoiding GPU jank and OEM blur inconsistencies) AND whenever `AccessibilityInfo.isReduceTransparencyEnabled()` is active.

```tsx
import React, { useEffect, useState } from 'react';
import {
  AccessibilityInfo,
  Platform,
  StyleSheet,
  View,
  type StyleProp,
  type ViewStyle,
} from 'react-native';
import { BlurView } from 'expo-blur';
import { radii, type ThemePalette } from '../theme/designTokens';

export function useReduceTransparency(): boolean {
  const [reduced, setReduced] = useState(false);

  useEffect(() => {
    let mounted = true;
    AccessibilityInfo.isReduceTransparencyEnabled().then((enabled) => {
      if (mounted) setReduced(enabled);
    });

    const subscription = AccessibilityInfo.addEventListener(
      'reduceTransparencyChanged',
      (enabled) => setReduced(enabled),
    );

    return () => {
      mounted = false;
      subscription.remove();
    };
  }, []);

  return reduced;
}

export interface GlassSurfaceProps {
  theme: ThemePalette;
  borderRadius?: number;
  style?: StyleProp<ViewStyle>;
  contentStyle?: StyleProp<ViewStyle>;
  children: React.ReactNode;
}

export function GlassSurface({
  theme,
  borderRadius = radii.xl,
  style,
  contentStyle,
  children,
}: GlassSurfaceProps) {
  const reduceTransparency = useReduceTransparency();
  // Live BlurView is hardware-accelerated on iOS; use calibrated high-opacity
  // fallback on Android and whenever Reduce Transparency is enabled.
  const useFallbackSurface = Platform.OS === 'android' || reduceTransparency;

  return (
    <View
      style={[
        styles.shadowWrapper,
        {
          borderRadius,
          shadowColor: theme.glassShadowColor,
          shadowOpacity: theme.mode === 'dark' ? 0.42 : 0.16,
        },
        style,
      ]}
    >
      <View
        style={[
          styles.clipContainer,
          {
            borderRadius,
            borderColor: theme.glassBorder,
            backgroundColor: useFallbackSurface
              ? theme.glassFallbackOpaque
              : theme.glassOverlayIos,
          },
        ]}
      >
        {!useFallbackSurface && (
          <BlurView
            intensity={32}
            tint={theme.glassTint}
            style={StyleSheet.absoluteFill}
          />
        )}

        {/* Pass 6: Crisp 1px top-edge specular rim */}
        <View
          pointerEvents="none"
          style={[styles.specularEdge, { backgroundColor: theme.glassSpecular }]}
        />

        <View style={contentStyle}>{children}</View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  shadowWrapper: {
    shadowOffset: { width: 0, height: 16 },
    shadowRadius: 24,
    elevation: 8,
  },
  clipContainer: {
    overflow: 'hidden',
    borderWidth: 1,
  },
  specularEdge: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    height: 1,
    zIndex: 1,
  },
});
```

### 3. Complete FlightTracker Screen (`src/screens/FlightTrackerScreen.tsx`)

```tsx
import React from 'react';
import {
  Pressable,
  StatusBar,
  StyleSheet,
  Text,
  useColorScheme,
  View,
} from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { useSafeAreaInsets } from 'react-native-safe-area-context';
import { GlassSurface } from '../components/GlassSurface';
import {
  concentricRadius,
  radii,
  spacing,
  themes,
  typography,
} from '../theme/designTokens';

export function FlightTrackerScreen({
  onBack,
  onShare,
}: {
  onBack?: () => void;
  onShare?: () => void;
}) {
  const colorScheme = useColorScheme();
  const theme = themes[colorScheme === 'dark' ? 'dark' : 'light'];
  const insets = useSafeAreaInsets();

  // Concentric radius math: 32 - 16 = 16
  const sheetRadius = radii.xl;
  const sheetPadding = spacing.space4;
  const innerRadius = concentricRadius(sheetRadius, sheetPadding);

  return (
    <View style={[styles.root, { backgroundColor: theme.canvasBg }]}>
      {/* Pass 4: Translucent StatusBar for true edge-to-edge hero */}
      <StatusBar
        translucent
        backgroundColor="transparent"
        barStyle={theme.mode === 'dark' ? 'light-content' : 'dark-content'}
      />

      {/* Pass 6: Subtle Palette-Derived Ambient Atmospheric Backdrop */}
      <LinearGradient
        colors={theme.ambientWash}
        start={{ x: 0.15, y: 0.0 }}
        end={{ x: 0.85, y: 0.9 }}
        style={StyleSheet.absoluteFill}
      />

      {/* Pass 4: Full-Bleed Atmospheric Sky Hero + Smooth Scrims */}
      <View style={styles.heroContainer} pointerEvents="none">
        <LinearGradient
          colors={theme.skyGradient}
          start={{ x: 0.5, y: 0 }}
          end={{ x: 0.5, y: 1 }}
          style={StyleSheet.absoluteFill}
        />

        {/* Curved Earth horizon silhouette */}
        <View
          style={[
            styles.earthHorizon,
            {
              backgroundColor:
                theme.mode === 'dark' ? '#103258' : '#4D8FD6',
              borderColor:
                theme.mode === 'dark'
                  ? 'rgba(125, 200, 255, 0.55)'
                  : 'rgba(255, 255, 255, 0.82)',
            },
          ]}
        />

        {/* Top (3-stop) & bottom (4-stop) multi-stop easing scrims */}
        <LinearGradient
          colors={theme.scrimTop}
          locations={[0, 0.45, 1]}
          style={styles.scrimTop}
        />
        <LinearGradient
          colors={theme.scrimBottom}
          locations={[0, 0.38, 0.74, 1]}
          style={styles.scrimBottom}
        />
      </View>

      {/* Safe-Area Foreground Layout (Strictly 3 live GlassSurface blur regions) */}
      <View
        style={[
          styles.foreground,
          {
            paddingTop: Math.max(spacing.space4, insets.top + spacing.space2),
            paddingBottom: Math.max(spacing.space6, insets.bottom + spacing.space4),
            paddingHorizontal: spacing.space4,
          },
        ]}
      >
        {/* Floating Top Navigation Controls (48x48 touch targets) */}
        <View style={styles.topBar}>
          <GlassSurface theme={theme} borderRadius={radii.pill}>
            <Pressable
              onPress={onBack}
              accessibilityRole="button"
              accessibilityLabel="Back to flights"
              hitSlop={spacing.space2}
              style={styles.iconButton}
            >
              <Text style={[typography.heading, { color: theme.textPrimary }]}>
                ‹
              </Text>
            </Pressable>
          </GlassSurface>

          <View style={styles.flightBadgeGroup}>
            <Text style={[typography.captionUpper, { color: theme.textPrimary }]}>
              EK 001
            </Text>
            {/* Non-blurred elevated status pill keeps live BlurView count <= 3 */}
            <View
              style={[
                styles.statusPill,
                {
                  backgroundColor: theme.glassFallbackOpaque,
                  borderColor: theme.glassBorder,
                  shadowColor: theme.glassShadowColor,
                },
              ]}
            >
              <View
                style={[styles.statusDot, { backgroundColor: theme.statusPositive }]}
              />
              <Text style={[typography.caption, { color: theme.statusPositive }]}>
                On time
              </Text>
            </View>
          </View>

          <GlassSurface theme={theme} borderRadius={radii.pill}>
            <Pressable
              onPress={onShare}
              accessibilityRole="button"
              accessibilityLabel="Share flight status"
              hitSlop={spacing.space2}
              style={styles.iconButton}
            >
              <Text style={[typography.heading, { color: theme.textPrimary }]}>
                ↗
              </Text>
            </Pressable>
          </GlassSurface>
        </View>

        {/* Pass 5: Floating Layered Glass Sheet */}
        <GlassSurface
          theme={theme}
          borderRadius={sheetRadius}
          contentStyle={styles.sheetContent}
        >
          {/* Pass 1 Primary Anchor: Remaining Time (2h 14m) */}
          <View style={styles.etaRow}>
            <View style={styles.gapMicro}>
              <Text style={[typography.captionUpper, { color: theme.textMuted }]}>
                Remaining
              </Text>
              <Text
                accessibilityLabel="2 hours 14 minutes remaining"
                style={[typography.display, { color: theme.textPrimary }]}
              >
                2
                <Text style={[typography.heading, { color: theme.textSecondary }]}>
                  h{' '}
                </Text>
                14
                <Text style={[typography.heading, { color: theme.textSecondary }]}>
                  m
                </Text>
              </Text>
            </View>

            <View style={[styles.gapMicro, styles.alignEnd]}>
              <Text style={[typography.captionUpper, { color: theme.textMuted }]}>
                Arrival
              </Text>
              <Text style={[typography.heading, { color: theme.textPrimary }]}>
                14:35
              </Text>
              <Text style={[typography.caption, { color: theme.textMuted }]}>
                GMT · Terminal 3
              </Text>
            </View>
          </View>

          {/* Route Summary: Dubai (DXB) -> London (LHR) */}
          <View style={styles.gapTight}>
            <View style={styles.routeEndpoints}>
              <View style={styles.gapMicro}>
                <Text style={[typography.heading, { color: theme.textPrimary }]}>
                  DXB
                </Text>
                <Text style={[typography.body, { color: theme.textSecondary }]}>
                  Dubai
                </Text>
              </View>

              <View style={[styles.gapMicro, styles.alignEnd]}>
                <Text style={[typography.heading, { color: theme.textPrimary }]}>
                  LHR
                </Text>
                <Text style={[typography.body, { color: theme.textSecondary }]}>
                  London
                </Text>
              </View>
            </View>

            <View
              accessible
              accessibilityRole="progressbar"
              accessibilityValue={{ min: 0, max: 100, now: 68 }}
              style={[styles.progressTrack, { backgroundColor: theme.tonalTileBg }]}
            >
              <View
                style={[
                  styles.progressFill,
                  { backgroundColor: theme.accentPrimary, width: '68%' },
                ]}
              />
            </View>
          </View>

          {/* Live Telemetry (Tonal inner cards — NO glass-on-glass) */}
          <View style={styles.tileRow}>
            {[
              { label: 'Speed', value: '906', unit: 'km/h' },
              { label: 'Altitude', value: '11,910', unit: 'm' },
              { label: 'Outside', value: '-56°C', unit: undefined },
            ].map((item) => (
              <View
                key={item.label}
                style={[
                  styles.metricTile,
                  {
                    backgroundColor: theme.tonalTileBg,
                    borderRadius: innerRadius,
                  },
                ]}
              >
                <Text style={[typography.captionUpper, { color: theme.textMuted }]}>
                  {item.label}
                </Text>
                <View style={styles.metricValueRow}>
                  <Text style={[typography.heading, { color: theme.textPrimary }]}>
                    {item.value}
                  </Text>
                  {item.unit ? (
                    <Text
                      style={[typography.caption, { color: theme.textSecondary }]}
                    >
                      {item.unit}
                    </Text>
                  ) : null}
                </View>
              </View>
            ))}
          </View>

          {/* Boarding Details: Seat 24A / Belt 7 */}
          <View style={styles.tileRow}>
            {[
              { label: 'Seat', value: '24A' },
              { label: 'Belt', value: '7' },
            ].map((item) => (
              <View
                key={item.label}
                style={[
                  styles.boardingTile,
                  {
                    backgroundColor: theme.tonalTileBg,
                    borderRadius: innerRadius,
                  },
                ]}
              >
                <Text style={[typography.captionUpper, { color: theme.textMuted }]}>
                  {item.label}
                </Text>
                <Text style={[typography.heading, { color: theme.textPrimary }]}>
                  {item.value}
                </Text>
              </View>
            ))}
          </View>
        </GlassSurface>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  root: {
    flex: 1,
  },
  heroContainer: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    height: 384,
    overflow: 'hidden',
  },
  earthHorizon: {
    position: 'absolute',
    bottom: -240,
    left: -140,
    right: -140,
    height: 400,
    borderRadius: 400,
    borderTopWidth: 2,
  },
  scrimTop: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    height: 112,
  },
  scrimBottom: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    height: 128,
  },
  foreground: {
    flex: 1,
    justifyContent: 'space-between',
    gap: spacing.space6,
  },
  topBar: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: spacing.space2,
  },
  iconButton: {
    minWidth: spacing.space12, // 48dp touch target
    minHeight: spacing.space12,
    alignItems: 'center',
    justifyContent: 'center',
  },
  flightBadgeGroup: {
    alignItems: 'center',
    gap: spacing.space1,
  },
  statusPill: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: spacing.space1,
    paddingHorizontal: spacing.space4,
    paddingVertical: spacing.space1,
    borderRadius: radii.pill,
    borderWidth: 1,
    shadowOffset: { width: 0, height: 4 },
    shadowRadius: 12,
    shadowOpacity: 0.14,
    elevation: 4,
  },
  statusDot: {
    width: spacing.space2,
    height: spacing.space2,
    borderRadius: radii.pill,
  },
  sheetContent: {
    paddingHorizontal: spacing.space4,
    paddingVertical: spacing.space6,
    gap: spacing.space6,
  },
  etaRow: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    justifyContent: 'space-between',
    gap: spacing.space4,
  },
  gapMicro: {
    gap: spacing.space1,
  },
  gapTight: {
    gap: spacing.space2,
  },
  alignEnd: {
    alignItems: 'flex-end',
  },
  routeEndpoints: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    gap: spacing.space4,
  },
  progressTrack: {
    height: spacing.space1,
    borderRadius: radii.pill,
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    borderRadius: radii.pill,
  },
  tileRow: {
    flexDirection: 'row',
    gap: spacing.space2,
  },
  metricTile: {
    flex: 1,
    paddingHorizontal: spacing.space2,
    paddingVertical: spacing.space4,
    gap: spacing.space1,
  },
  metricValueRow: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    alignItems: 'baseline',
    gap: spacing.space1,
  },
  boardingTile: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    padding: spacing.space4,
    gap: spacing.space2,
  },
});
```

> **React Native / Expo Guardrails**
> - Wrap the application root in `<SafeAreaProvider>` from `react-native-safe-area-context` so `useSafeAreaInsets()` returns accurate notch, Dynamic Island, and gesture-bar insets.
> - Keep live `BlurView` regions to `<= 3` per screen on iOS and rely on `glassFallbackOpaque` on Android unless you have profiled `experimentalBlurMethod="dimezisBlurView"` on mid-range Android devices.
