# Mobile Motion Craft Implementations: Flutter & React Native / Expo

Complete, production-grade mobile implementations of the **UI Motion Craft** doctrine (*Fast, Quiet, Physical*) across **Flutter (Dart / Material 3)** and **React Native / Expo (`react-native-reanimated` + `react-native-gesture-handler`)** using the **Atelier Crème** café product experience.

Both implementations align 100% with `assets/motion-tokens.json` and `assets/motion-tokens.css`:

| Pattern / Law | Canonical Token / Budget | Flutter (Dart / Material 3) | React Native / Expo (Reanimated v3+) |
| :--- | :--- | :--- | :--- |
| **Timing & Springs** | `100 / 150 / 220 / 300ms`, `snappy (500/35/0.8)`, `gentle (300/30/1.0)`, `bouncy (420/22/0.9)` | `MotionTokens` + `SpringDescription` + `Cubic(...)` | `MOTION_TOKENS` + `SPRING_PRESETS` + `Easing.bezier(...)` |
| **01 · Button Press** | `scale: 0.97`, `100ms`, snappy recovery | `AnimatedScale` (`0.97`, `100ms`) | `GestureDetector` / `Pressable` + `useSharedValue` `scale` |
| **02 · Sliding Tab Indicator** | Single shared pill, `220ms` / `snappy` | `AnimatedAlign` sliding pill in `Stack` | Shared `translateX` pill via `withSpring` |
| **03 · Rolling Number Counter** | `tabular-nums`, roll changed digits only | `FontFeature.tabularFigures()` + digit `SlideTransition` | `fontVariant: ['tabular-nums']` + per-digit `Animated.View` |
| **04 · Expanding Card + Arcs** | Origin-aware expand + curved path + follow-through | `Hero` + `MaterialRectArcTween` | See [`../references/03-platform-adapters.md`](../references/03-platform-adapters.md) |
| **09 · Slide Direction + RTL** | Invert vector automatically in RTL | `Directionality.of(context) == TextDirection.rtl` | `I18nManager.isRTL` |
| **10 · Animated Sorting** | FLIP / layout glide (`gentle` spring) | `AnimatedList` / implicit keyed layout | `LinearTransition.springify()` |
| **11 · Drag & Drop + A11y** | Live displacement + non-drag accessible fallback | `ReorderableListView` + `CustomSemanticsAction` Move Up/Down | `LinearTransition.springify()` + accessible `Move ↑ / ↓` buttons |
| **12 · Interruptible Motion** | Preserve position + velocity mid-flight | `AnimationController.animateWith(SpringSimulation)` | `Gesture.Pan()` + `withSpring` inheriting gesture velocity |
| **13 · Animated Undo** | Collapse + `6000ms` bar + restore to **exact index** | `AnimatedList.insertItem(originalIndex)` + `6s` `SnackBar` | `splice(originalIndex, 0, item)` + `LinearTransition` + `6000ms` bar |
| **Reduced Motion** | Instant / crossfade-only fallback | `MediaQuery.disableAnimationsOf(context)` | `useReducedMotion()` |

---

## Section A: Flutter (Dart / Material 3)

### 1. Canonical Motion Tokens & Spring Presets (`lib/motion/motion_tokens.dart`)

Every duration, easing curve, and spring constant matches `assets/motion-tokens.json` exactly. Never use `Curves.linear` for interactive UI transitions.

```dart
import 'package:flutter/animation.dart';
import 'package:flutter/physics.dart';
import 'package:flutter/widgets.dart';

/// Canonical UI Motion Craft tokens aligned with assets/motion-tokens.json.
abstract final class MotionTokens {
  // Durations (standard interactive UI transitions stay strictly <= 300ms)
  static const Duration instant = Duration.zero;
  static const Duration press = Duration(milliseconds: 100);
  static const Duration fast = Duration(milliseconds: 150);
  static const Duration normal = Duration(milliseconds: 220);
  static const Duration emphasis = Duration(milliseconds: 300);
  static const Duration undoWindow = Duration(milliseconds: 6000);

  // Choreography & physical caps
  static const Duration staggerStep = Duration(milliseconds: 35);
  static const Duration staggerMax = Duration(milliseconds: 240);
  static const double scalePress = 0.97;
  static const double scaleEmphasis = 1.2;

  // Canonical non-linear cubic-bezier curves
  static const Curve easeOut = Cubic(0.22, 1.0, 0.36, 1.0);
  static const Curve easeInOut = Cubic(0.45, 0.0, 0.55, 1.0);
  static const Curve easeSpring = Cubic(0.34, 1.56, 0.64, 1.0);
  static const Curve easeOvershoot = Cubic(0.175, 0.885, 0.32, 1.275);
  static const Curve easeSnappy = Cubic(0.2, 0.0, 0.0, 1.0);

  // Physics SpringDescriptions (mass, stiffness, damping)
  static const SpringDescription snappySpring = SpringDescription(
    mass: 0.8,
    stiffness: 500.0,
    damping: 35.0,
  );

  static const SpringDescription gentleSpring = SpringDescription(
    mass: 1.0,
    stiffness: 300.0,
    damping: 30.0,
  );

  static const SpringDescription bouncySpring = SpringDescription(
    mass: 0.9,
    stiffness: 420.0,
    damping: 22.0,
  );

  /// Returns [instant] when the OS requests reduced motion.
  static Duration resolveDuration(BuildContext context, Duration target) {
    return MediaQuery.disableAnimationsOf(context) ? instant : target;
  }

  /// Caps stagger delay so long lists never exceed [staggerMax] (240ms).
  static Duration staggerDelay(int index) {
    final int rawMs = index * staggerStep.inMilliseconds;
    final int cappedMs =
        rawMs > staggerMax.inMilliseconds ? staggerMax.inMilliseconds : rawMs;
    return Duration(milliseconds: cappedMs);
  }
}
```

### 2. Core Flutter Motion Primitives (`lib/motion/cafe_motion_primitives.dart`)

Includes:
- **`TactilePressButton`** (Pattern 01 — `AnimatedScale` `0.97` in `100ms`)
- **`SlidingCafeTabs`** (Pattern 02 — single shared sliding pill)
- **`RollingTabularCounter`** (Pattern 03 — `FontFeature.tabularFigures()` rolling digits)
- **`InterruptibleOrderDrawer`** (Pattern 12 — velocity-preserving `SpringSimulation`)
- **`RtlAwareStepSwitcher`** (Pattern 09 — flips horizontal slide vector when `Directionality.of(context) == TextDirection.rtl`)
- **`CroissantHeroCard` & `CroissantDetailPage`** (Pattern 04 + Arcs — `Hero` with `MaterialRectArcTween` + Follow-Through inner settle)

```dart
import 'dart:ui' show FontFeature;
import 'package:flutter/material.dart';
import 'package:flutter/physics.dart';
import 'motion_tokens.dart';

/// Pattern 01: Tactile Button Press (scale 0.97 in 100ms, reduced-motion safe).
class TactilePressButton extends StatefulWidget {
  const TactilePressButton({
    super.key,
    required this.onPressed,
    required this.child,
  });

  final VoidCallback onPressed;
  final Widget child;

  @override
  State<TactilePressButton> createState() => _TactilePressButtonState();
}

class _TactilePressButtonState extends State<TactilePressButton> {
  bool _pressed = false;

  @override
  Widget build(BuildContext context) {
    final bool reduced = MediaQuery.disableAnimationsOf(context);
    return GestureDetector(
      onTapDown: (_) => setState(() => _pressed = true),
      onTapUp: (_) {
        setState(() => _pressed = false);
        widget.onPressed();
      },
      onTapCancel: () => setState(() => _pressed = false),
      child: AnimatedScale(
        scale: (_pressed && !reduced) ? MotionTokens.scalePress : 1.0,
        duration: MotionTokens.resolveDuration(context, MotionTokens.press),
        curve: MotionTokens.easeSnappy,
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: 48, minWidth: 48),
          child: DecoratedBox(
            decoration: BoxDecoration(
              color: Theme.of(context).colorScheme.primary,
              borderRadius: BorderRadius.circular(16),
            ),
            child: Center(
              child: Padding(
                padding: const EdgeInsets.symmetric(horizontal: 16),
                child: DefaultTextStyle.merge(
                  style: TextStyle(
                    color: Theme.of(context).colorScheme.onPrimary,
                    fontWeight: FontWeight.w600,
                  ),
                  child: widget.child,
                ),
              ),
            ),
          ),
        ),
      ),
    );
  }
}

/// Pattern 02: Sliding Tab Indicator (single shared pill across 4 categories).
class SlidingCafeTabs extends StatelessWidget {
  const SlidingCafeTabs({
    super.key,
    required this.labels,
    required this.selectedIndex,
    required this.onChanged,
  });

  final List<String> labels;
  final int selectedIndex;
  final ValueChanged<int> onChanged;

  @override
  Widget build(BuildContext context) {
    final bool isRtl = Directionality.of(context) == TextDirection.rtl;
    final double fraction = labels.length <= 1
        ? 0.0
        : -1.0 + (2.0 * selectedIndex / (labels.length - 1));
    final double alignX = isRtl ? -fraction : fraction;

    return Container(
      height: 52,
      padding: const EdgeInsets.all(4),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surfaceContainerHighest,
        borderRadius: BorderRadius.circular(16),
      ),
      child: Stack(
        children: [
          AnimatedAlign(
            alignment: Alignment(alignX, 0),
            duration: MotionTokens.resolveDuration(context, MotionTokens.normal),
            curve: MotionTokens.easeSpring,
            child: FractionallySizedBox(
              widthFactor: 1 / labels.length,
              heightFactor: 1,
              child: DecoratedBox(
                decoration: BoxDecoration(
                  color: Theme.of(context).colorScheme.surface,
                  borderRadius: BorderRadius.circular(12),
                ),
              ),
            ),
          ),
          Row(
            children: List.generate(labels.length, (int i) {
              final bool selected = i == selectedIndex;
              return Expanded(
                child: Semantics(
                  button: true,
                  selected: selected,
                  child: InkWell(
                    borderRadius: BorderRadius.circular(12),
                    onTap: () => onChanged(i),
                    child: Center(
                      child: Text(
                        labels[i],
                        style: TextStyle(
                          fontWeight: FontWeight.w700,
                          color: selected
                              ? Theme.of(context).colorScheme.primary
                              : Theme.of(context).colorScheme.onSurfaceVariant,
                        ),
                      ),
                    ),
                  ),
                ),
              );
            }),
          ),
        ],
      ),
    );
  }
}

/// Pattern 03: Rolling Number Counter with FontFeature.tabularFigures().
class RollingTabularCounter extends StatelessWidget {
  const RollingTabularCounter({
    super.key,
    required this.formattedValue,
    this.style,
  });

  final String formattedValue;
  final TextStyle? style;

  @override
  Widget build(BuildContext context) {
    final bool reduced = MediaQuery.disableAnimationsOf(context);
    final TextStyle effectiveStyle = (style ??
            Theme.of(context).textTheme.displaySmall ??
            const TextStyle(fontSize: 36, fontWeight: FontWeight.w800))
        .copyWith(fontFeatures: const [FontFeature.tabularFigures()]);

    final List<String> chars = formattedValue.split('');

    return Semantics(
      label: formattedValue,
      excludeSemantics: true,
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: List.generate(chars.length, (int idx) {
          final String char = chars[idx];
          final int slotFromRight = chars.length - idx;
          return ClipRect(
            child: AnimatedSwitcher(
              duration:
                  MotionTokens.resolveDuration(context, MotionTokens.emphasis),
              switchInCurve: MotionTokens.easeOut,
              switchOutCurve: MotionTokens.easeSnappy,
              transitionBuilder: (Widget child, Animation<double> animation) {
                if (reduced) return child;
                final Animation<Offset> slide = Tween<Offset>(
                  begin: const Offset(0, 0.75),
                  end: Offset.zero,
                ).animate(animation);
                return FadeTransition(
                  opacity: animation,
                  child: SlideTransition(position: slide, child: child),
                );
              },
              child: Text(
                char,
                key: ValueKey<String>('$slotFromRight-$char'),
                style: effectiveStyle,
              ),
            ),
          );
        }),
      ),
    );
  }
}

/// Pattern 12: Interruptible Drawer preserving position & velocity via SpringSimulation.
class InterruptibleOrderDrawer extends StatefulWidget {
  const InterruptibleOrderDrawer({super.key});

  @override
  State<InterruptibleOrderDrawer> createState() =>
      _InterruptibleOrderDrawerState();
}

class _InterruptibleOrderDrawerState extends State<InterruptibleOrderDrawer>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController.unbounded(
    vsync: this,
    value: 0.0,
  );
  bool _isOpen = false;

  void _toggle() {
    final bool reduced = MediaQuery.disableAnimationsOf(context);
    setState(() => _isOpen = !_isOpen);
    final double target = _isOpen ? 1.0 : 0.0;

    if (reduced) {
      _controller.value = target;
      return;
    }

    // Inherit current position and velocity so mid-flight taps reverse smoothly!
    final SpringSimulation sim = SpringSimulation(
      MotionTokens.snappySpring,
      _controller.value,
      target,
      _controller.velocity,
    );
    _controller.animateWith(sim);
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        TactilePressButton(
          onPressed: _toggle,
          child: Text(_isOpen ? 'Close Drawer (Interruptible)' : 'Open Drawer'),
        ),
        const SizedBox(height: 12),
        SizedBox(
          height: 120,
          child: ClipRRect(
            borderRadius: BorderRadius.circular(16),
            child: AnimatedBuilder(
              animation: _controller,
              builder: (BuildContext context, Widget? child) {
                final double progress = _controller.value.clamp(0.0, 1.15);
                return Transform.translate(
                  offset: Offset(0, (1.0 - progress) * 120),
                  child: child,
                );
              },
              child: ColoredBox(
                color: Theme.of(context).colorScheme.primaryContainer,
                child: const Padding(
                  padding: EdgeInsets.all(16),
                  child: Text('2 items · Butter Croissant + Flat White'),
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }
}

/// Pattern 09: RTL-Aware Slide Direction (reads Directionality.of(context)).
class RtlAwareStepSwitcher extends StatelessWidget {
  const RtlAwareStepSwitcher({
    super.key,
    required this.stepIndex,
    required this.isForward,
    required this.child,
  });

  final int stepIndex;
  final bool isForward;
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final bool reduced = MediaQuery.disableAnimationsOf(context);
    final bool isRtl = Directionality.of(context) == TextDirection.rtl;
    final double rtlSign = isRtl ? -1.0 : 1.0;
    final double dx = (isForward ? 0.14 : -0.14) * rtlSign;

    return ClipRect(
      child: AnimatedSwitcher(
        duration: MotionTokens.resolveDuration(context, MotionTokens.normal),
        switchInCurve: MotionTokens.easeOut,
        switchOutCurve: MotionTokens.easeSnappy,
        transitionBuilder: (Widget current, Animation<double> animation) {
          if (reduced) return current;
          final bool entering = current.key == ValueKey<int>(stepIndex);
          final Offset beginOffset = Offset(entering ? dx : -dx, 0);
          return FadeTransition(
            opacity: animation,
            child: SlideTransition(
              position: Tween<Offset>(
                begin: beginOffset,
                end: Offset.zero,
              ).animate(animation),
              child: current,
            ),
          );
        },
        child: KeyedSubtree(
          key: ValueKey<int>(stepIndex),
          child: child,
        ),
      ),
    );
  }
}

/// Pattern 04 + Arcs: Origin-Aware Hero Card using MaterialRectArcTween.
class CroissantHeroCard extends StatelessWidget {
  const CroissantHeroCard({super.key, required this.tag});
  final String tag;

  @override
  Widget build(BuildContext context) {
    final bool reduced = MediaQuery.disableAnimationsOf(context);
    return Hero(
      tag: tag,
      createRectTween: (Rect? begin, Rect? end) =>
          MaterialRectArcTween(begin: begin, end: end),
      child: Material(
        color: Theme.of(context).colorScheme.surfaceContainerLow,
        borderRadius: BorderRadius.circular(16),
        child: InkWell(
          borderRadius: BorderRadius.circular(16),
          onTap: () {
            Navigator.of(context).push(
              PageRouteBuilder<void>(
                transitionDuration: reduced
                    ? MotionTokens.instant
                    : MotionTokens.normal,
                reverseTransitionDuration: reduced
                    ? MotionTokens.instant
                    : MotionTokens.fast,
                pageBuilder: (_, __, ___) => CroissantDetailPage(tag: tag),
              ),
            );
          },
          child: const Padding(
            padding: EdgeInsets.all(16),
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text('Butter Croissant',
                    style: TextStyle(fontWeight: FontWeight.w700)),
                Text('\$4.80'),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

class CroissantDetailPage extends StatelessWidget {
  const CroissantDetailPage({super.key, required this.tag});
  final String tag;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Butter Croissant')),
      body: Padding(
        padding: const EdgeInsets.all(24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Hero(
              tag: tag,
              createRectTween: (Rect? begin, Rect? end) =>
                  MaterialRectArcTween(begin: begin, end: end),
              child: Material(
                color: Theme.of(context).colorScheme.surfaceContainerLow,
                borderRadius: BorderRadius.circular(24),
                child: const Padding(
                  padding: EdgeInsets.all(24),
                  child: Text(
                    '72-hour French butter lamination · Baked fresh at 07:30',
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
```

### 3. Exact-Index Animated Undo & Accessible Reorder (`lib/motion/cafe_lists_motion.dart`)

Demonstrates:
- **Pattern 13 (`UndoableCafeBasket`)**: `AnimatedList` smoothly collapses the deleted row, displays a `6s` (`MotionTokens.undoWindow`) `SnackBar`, and restores the item to its **exact `originalIndex`** via `insertItem(clampedIndex)`.
- **Pattern 11 (`AccessibleBaristaQueue`)**: `ReorderableListView` paired with `Semantics(customSemanticsActions: ...)` so VoiceOver, TalkBack, and switch-control users can move items up or down without dragging.

```dart
import 'package:flutter/material.dart';
import 'package:flutter/semantics.dart';
import 'motion_tokens.dart';

class BasketItemModel {
  const BasketItemModel({required this.id, required this.name, required this.price});
  final String id;
  final String name;
  final String price;
}

/// Pattern 13: Animated Undo restoring into the exact original index.
class UndoableCafeBasket extends StatefulWidget {
  const UndoableCafeBasket({super.key});

  @override
  State<UndoableCafeBasket> createState() => _UndoableCafeBasketState();
}

class _UndoableCafeBasketState extends State<UndoableCafeBasket> {
  final GlobalKey<AnimatedListState> _listKey = GlobalKey<AnimatedListState>();
  final List<BasketItemModel> _items = <BasketItemModel>[
    const BasketItemModel(id: '1', name: 'Espresso Tonic', price: '\$5.80'),
    const BasketItemModel(id: '2', name: 'Butter Croissant', price: '\$4.80'),
    const BasketItemModel(id: '3', name: 'Matcha Kouign-Amann', price: '\$5.50'),
  ];

  void _removeById(String id) {
    final int index = _items.indexWhere((BasketItemModel e) => e.id == id);
    if (index == -1) return;

    final Duration duration =
        MotionTokens.resolveDuration(context, MotionTokens.normal);
    final BasketItemModel removed = _items.removeAt(index);

    _listKey.currentState?.removeItem(
      index,
      (BuildContext ctx, Animation<double> animation) =>
          _buildAnimatedRow(ctx, removed, animation, onDelete: null),
      duration: duration,
    );

    ScaffoldMessenger.of(context)
      ..hideCurrentSnackBar()
      ..showSnackBar(
        SnackBar(
          duration: MotionTokens.undoWindow,
          content: Text('Removed ${removed.name} (slot #${index + 1})'),
          action: SnackBarAction(
            label: 'Undo',
            onPressed: () {
              final int restoreIdx = index.clamp(0, _items.length);
              _items.insert(restoreIdx, removed);
              _listKey.currentState?.insertItem(restoreIdx, duration: duration);
            },
          ),
        ),
      );
  }

  Widget _buildAnimatedRow(
    BuildContext context,
    BasketItemModel item,
    Animation<double> animation, {
    VoidCallback? onDelete,
  }) {
    final bool reduced = MediaQuery.disableAnimationsOf(context);
    final Widget tile = Card(
      child: ListTile(
        title: Text(item.name),
        subtitle: Text(item.price),
        trailing: IconButton(
          icon: const Icon(Icons.delete_outline),
          tooltip: 'Remove ${item.name}',
          onPressed: onDelete,
        ),
      ),
    );
    if (reduced) return tile;
    final CurvedAnimation curved = CurvedAnimation(
      parent: animation,
      curve: MotionTokens.easeOut,
    );
    return FadeTransition(
      opacity: curved,
      child: SizeTransition(sizeFactor: curved, child: tile),
    );
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedList(
      key: _listKey,
      shrinkWrap: true,
      initialItemCount: _items.length,
      itemBuilder: (BuildContext ctx, int idx, Animation<double> anim) {
        final BasketItemModel item = _items[idx];
        return _buildAnimatedRow(
          ctx,
          item,
          anim,
          onDelete: () => _removeById(item.id),
        );
      },
    );
  }
}

/// Pattern 11: ReorderableListView with Semantics custom Move Up/Down fallback.
class AccessibleBaristaQueue extends StatefulWidget {
  const AccessibleBaristaQueue({super.key});

  @override
  State<AccessibleBaristaQueue> createState() => _AccessibleBaristaQueueState();
}

class _AccessibleBaristaQueueState extends State<AccessibleBaristaQueue> {
  final List<String> _tickets = <String>[
    'Table 4 · Oat Cortado',
    'Pickup #18 · Almond Croissant',
    'Table 9 · Cold Brew Tonic',
  ];

  void _moveItem(int oldIndex, int newIndex) {
    if (newIndex < 0 || newIndex >= _tickets.length || oldIndex == newIndex) {
      return;
    }
    setState(() {
      final String item = _tickets.removeAt(oldIndex);
      _tickets.insert(newIndex, item);
    });
  }

  @override
  Widget build(BuildContext context) {
    final bool reduced = MediaQuery.disableAnimationsOf(context);
    return ReorderableListView.builder(
      shrinkWrap: true,
      buildDefaultDragHandles: false,
      itemCount: _tickets.length,
      onReorder: (int oldIndex, int newIndex) {
        final int target = newIndex > oldIndex ? newIndex - 1 : newIndex;
        _moveItem(oldIndex, target);
      },
      proxyDecorator: (Widget child, int index, Animation<double> anim) {
        return AnimatedScale(
          scale: reduced ? 1.0 : 1.02,
          duration: MotionTokens.resolveDuration(context, MotionTokens.fast),
          curve: MotionTokens.easeOut,
          child: Material(elevation: 8, borderRadius: BorderRadius.circular(12), child: child),
        );
      },
      itemBuilder: (BuildContext context, int index) {
        final String label = _tickets[index];
        final Map<CustomSemanticsAction, VoidCallback> actions =
            <CustomSemanticsAction, VoidCallback>{
          if (index > 0)
            const CustomSemanticsAction(label: 'Move up'): () =>
                _moveItem(index, index - 1),
          if (index < _tickets.length - 1)
            const CustomSemanticsAction(label: 'Move down'): () =>
                _moveItem(index, index + 1),
        };

        return Semantics(
          key: ValueKey<String>(label),
          customSemanticsActions: actions,
          child: ListTile(
            leading: ReorderableDragStartListener(
              index: index,
              child: const Icon(Icons.drag_handle, semanticLabel: 'Drag handle'),
            ),
            title: Text(label),
            trailing: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                IconButton(
                  tooltip: 'Move $label up',
                  icon: const Icon(Icons.arrow_upward),
                  onPressed: index > 0 ? () => _moveItem(index, index - 1) : null,
                ),
                IconButton(
                  tooltip: 'Move $label down',
                  icon: const Icon(Icons.arrow_downward),
                  onPressed: index < _tickets.length - 1
                      ? () => _moveItem(index, index + 1)
                      : null,
                ),
              ],
            ),
          ),
        );
      },
    );
  }
}
```

---

## Section B: React Native / Expo (`react-native-reanimated` + `react-native-gesture-handler`)

### 1. Canonical Motion Tokens (`src/motion/motionTokens.ts`)

Shared UI-thread Reanimated spring presets and cubic-bezier timing configs aligned 1:1 with `assets/motion-tokens.json`. Never use `Easing.linear` for interactive UI transitions.

```ts
import { Easing, type WithSpringConfig, type WithTimingConfig } from 'react-native-reanimated';

export const MOTION_DURATIONS = {
  instant: 0,
  press: 100,
  fast: 150,
  normal: 220,
  emphasis: 300,
  undoTimeoutMs: 6000,
} as const;

export const MOTION_SCALES = {
  press: 0.97,
  emphasis: 1.2,
  staggerStepMs: 35,
  staggerMaxMs: 240,
} as const;

export const MOTION_EASINGS = {
  out: Easing.bezier(0.22, 1, 0.36, 1),
  inOut: Easing.bezier(0.45, 0, 0.55, 1),
  spring: Easing.bezier(0.34, 1.56, 0.64, 1),
  overshoot: Easing.bezier(0.175, 0.885, 0.32, 1.275),
  snappy: Easing.bezier(0.2, 0, 0, 1),
} as const;

export const SPRING_PRESETS: Record<'snappy' | 'gentle' | 'bouncy', WithSpringConfig> = {
  snappy: { stiffness: 500, damping: 35, mass: 0.8 },
  gentle: { stiffness: 300, damping: 30, mass: 1.0 },
  bouncy: { stiffness: 420, damping: 22, mass: 0.9 },
};

export const TIMING_PRESETS: Record<'press' | 'fast' | 'normal' | 'emphasis', WithTimingConfig> = {
  press: { duration: MOTION_DURATIONS.press, easing: MOTION_EASINGS.snappy },
  fast: { duration: MOTION_DURATIONS.fast, easing: MOTION_EASINGS.out },
  normal: { duration: MOTION_DURATIONS.normal, easing: MOTION_EASINGS.out },
  emphasis: { duration: MOTION_DURATIONS.emphasis, easing: MOTION_EASINGS.out },
};
```

### 2. Core React Native Motion Primitives (`src/motion/CafeMotionPrimitives.tsx`)

Implements UI-thread 60/120fps patterns with automatic `useReducedMotion()` support:
- **`TactilePressable`** (`scale: 0.97`, `snappy` spring)
- **`SlidingTabBar`** (shared sliding pill, `I18nManager.isRTL`-aware)
- **`RollingMetricCounter`** (`fontVariant: ['tabular-nums']` per-digit rolling reel)
- **`InterruptibleDrawerSheet`** (`Gesture.Pan()` inheriting gesture velocity into `withSpring`!)
- **`RtlDirectionalStepper`** (`I18nManager.isRTL` flipping slide vectors automatically)
- **`SortableAndUndoableBasket`** (`LinearTransition.springify()` animated sorting + accessible `Move ↑ / ↓` reorder buttons + `6000ms` Animated Undo restoring to **exact original index**)

```tsx
import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  I18nManager,
  Pressable,
  StyleSheet,
  Text,
  View,
  type LayoutChangeEvent,
} from 'react-native';
import { Gesture, GestureDetector } from 'react-native-gesture-handler';
import Animated, {
  FadeIn,
  FadeOut,
  LinearTransition,
  useAnimatedStyle,
  useReducedMotion,
  useSharedValue,
  withSpring,
  withTiming,
} from 'react-native-reanimated';
import {
  MOTION_DURATIONS,
  MOTION_SCALES,
  SPRING_PRESETS,
  TIMING_PRESETS,
} from './motionTokens';

/* ============================================================================
 * 1. TactilePressable — Pattern 01 (scale 0.97, 100ms snappy)
 * ========================================================================== */

interface TactilePressableProps {
  label: string;
  onPress: () => void;
}

export function TactilePressable({ label, onPress }: TactilePressableProps) {
  const reducedMotion = useReducedMotion();
  const scale = useSharedValue(1);

  const animatedStyle = useAnimatedStyle(() => ({
    transform: [{ scale: scale.value }],
  }));

  return (
    <Pressable
      accessibilityRole="button"
      onPress={onPress}
      onPressIn={() => {
        scale.value = reducedMotion
          ? 1
          : withTiming(MOTION_SCALES.press, TIMING_PRESETS.press);
      }}
      onPressOut={() => {
        scale.value = reducedMotion ? 1 : withSpring(1, SPRING_PRESETS.snappy);
      }}
    >
      <Animated.View style={[styles.primaryBtn, animatedStyle]}>
        <Text style={styles.primaryBtnText}>{label}</Text>
      </Animated.View>
    </Pressable>
  );
}

/* ============================================================================
 * 2. SlidingTabBar — Pattern 02 (Shared Sliding Tab Pill, RTL-aware)
 * ========================================================================== */

interface SlidingTabBarProps {
  tabs: readonly string[];
  activeIndex: number;
  onChange: (index: number) => void;
}

export function SlidingTabBar({ tabs, activeIndex, onChange }: SlidingTabBarProps) {
  const reducedMotion = useReducedMotion();
  const [barWidth, setBarWidth] = useState(0);
  const translateX = useSharedValue(0);
  const tabWidth = tabs.length > 0 ? Math.max(0, (barWidth - 8) / tabs.length) : 0;

  useEffect(() => {
    const rtlFactor = I18nManager.isRTL ? -1 : 1;
    const targetX = activeIndex * tabWidth * rtlFactor;
    translateX.value = reducedMotion
      ? targetX
      : withSpring(targetX, SPRING_PRESETS.snappy);
  }, [activeIndex, tabWidth, reducedMotion, translateX]);

  const pillStyle = useAnimatedStyle(() => ({
    width: tabWidth,
    transform: [{ translateX: translateX.value }],
  }));

  const handleLayout = (e: LayoutChangeEvent) => {
    setBarWidth(e.nativeEvent.layout.width);
  };

  return (
    <View style={styles.tabBar} onLayout={handleLayout} accessibilityRole="tablist">
      {tabWidth > 0 && <Animated.View style={[styles.tabPill, pillStyle]} />}
      {tabs.map((label, idx) => {
        const selected = idx === activeIndex;
        return (
          <Pressable
            key={label}
            accessibilityRole="tab"
            accessibilityState={{ selected }}
            style={styles.tabBtn}
            onPress={() => onChange(idx)}
          >
            <Text style={[styles.tabText, selected && styles.tabTextActive]}>{label}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

/* ============================================================================
 * 3. RollingMetricCounter — Pattern 03 (tabular-nums Rolling Digits)
 * ========================================================================== */

const DIGIT_HEIGHT = 42;
const DIGIT_STRIP = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9];

function RollingDigit({ digit }: { digit: number }) {
  const reducedMotion = useReducedMotion();
  const offsetY = useSharedValue(-digit * DIGIT_HEIGHT);

  useEffect(() => {
    const nextY = -digit * DIGIT_HEIGHT;
    offsetY.value = reducedMotion
      ? nextY
      : withTiming(nextY, TIMING_PRESETS.emphasis);
  }, [digit, reducedMotion, offsetY]);

  const stripStyle = useAnimatedStyle(() => ({
    transform: [{ translateY: offsetY.value }],
  }));

  return (
    <View style={styles.digitViewport}>
      <Animated.View style={stripStyle}>
        {DIGIT_STRIP.map((d) => (
          <Text key={d} style={styles.counterText}>
            {d}
          </Text>
        ))}
      </Animated.View>
    </View>
  );
}

export function RollingMetricCounter({ formatted }: { formatted: string }) {
  return (
    <View
      style={styles.counterRow}
      accessible
      accessibilityLabel={`Daily revenue ${formatted}`}
    >
      {Array.from(formatted).map((ch, idx) =>
        ch >= '0' && ch <= '9' ? (
          <RollingDigit key={`slot-${formatted.length - idx}`} digit={Number(ch)} />
        ) : (
          <Text key={`sep-${idx}`} style={styles.counterText}>
            {ch}
          </Text>
        ),
      )}
    </View>
  );
}

/* ============================================================================
 * 4. InterruptibleDrawerSheet — Pattern 12 (Gesture.Pan + Velocity Spring)
 * ========================================================================== */

const DRAWER_MAX_TRANSLATE = 160;

export function InterruptibleDrawerSheet() {
  const reducedMotion = useReducedMotion();
  const translateY = useSharedValue(DRAWER_MAX_TRANSLATE);
  const startY = useSharedValue(DRAWER_MAX_TRANSLATE);

  const panGesture = Gesture.Pan()
    .onBegin(() => {
      startY.value = translateY.value;
    })
    .onUpdate((event) => {
      const next = startY.value + event.translationY;
      translateY.value = Math.max(0, Math.min(DRAWER_MAX_TRANSLATE, next));
    })
    .onEnd((event) => {
      const shouldOpen =
        translateY.value < DRAWER_MAX_TRANSLATE * 0.5 || event.velocityY < -400;
      const target = shouldOpen ? 0 : DRAWER_MAX_TRANSLATE;
      translateY.value = reducedMotion
        ? target
        : withSpring(target, {
            ...SPRING_PRESETS.snappy,
            velocity: event.velocityY,
          });
    });

  const sheetStyle = useAnimatedStyle(() => ({
    transform: [{ translateY: translateY.value }],
  }));

  return (
    <GestureDetector gesture={panGesture}>
      <Animated.View style={[styles.drawerSheet, sheetStyle]}>
        <View style={styles.drawerGrabber} />
        <Text style={styles.drawerTitle}>Active Café Order · 2 items</Text>
      </Animated.View>
    </GestureDetector>
  );
}

/* ============================================================================
 * 5. RtlDirectionalStepper — Pattern 09 (I18nManager.isRTL Flip)
 * ========================================================================== */

const STEPS = ['Choose Roast', 'Select Milk', 'Pickup Window'] as const;

export function RtlDirectionalStepper() {
  const reducedMotion = useReducedMotion();
  const [step, setStep] = useState(0);
  const translateX = useSharedValue(0);
  const opacity = useSharedValue(1);

  const navigate = (delta: 1 | -1) => {
    const next = step + delta;
    if (next < 0 || next >= STEPS.length) return;
    setStep(next);

    if (reducedMotion) return;
    const rtlSign = I18nManager.isRTL ? -1 : 1;
    translateX.value = delta * 28 * rtlSign;
    opacity.value = 0;
    translateX.value = withTiming(0, TIMING_PRESETS.normal);
    opacity.value = withTiming(1, TIMING_PRESETS.fast);
  };

  const contentStyle = useAnimatedStyle(() => ({
    opacity: opacity.value,
    transform: [{ translateX: translateX.value }],
  }));

  return (
    <View style={styles.card}>
      <Animated.View style={contentStyle}>
        <Text style={styles.stepTitle}>
          Step {step + 1} of {STEPS.length} · {STEPS[step]}
        </Text>
      </Animated.View>
      <View style={styles.rowBetween}>
        <TactilePressable label="Back" onPress={() => navigate(-1)} />
        <TactilePressable label="Next" onPress={() => navigate(1)} />
      </View>
    </View>
  );
}

/* ============================================================================
 * 6. SortableAndUndoableBasket — Patterns 10, 11 & 13 (Sorting, A11y Reorder & Exact Undo)
 * ========================================================================== */

interface CafeRow {
  id: string;
  name: string;
  price: number;
}

const INITIAL_ROWS: CafeRow[] = [
  { id: '1', name: 'Espresso Tonic', price: 5.8 },
  { id: '2', name: 'Butter Croissant', price: 4.8 },
  { id: '3', name: 'Matcha Kouign-Amann', price: 5.5 },
];

export function SortableAndUndoableBasket() {
  const reducedMotion = useReducedMotion();
  const [rows, setRows] = useState<CafeRow[]>(INITIAL_ROWS);
  const [pendingUndo, setPendingUndo] = useState<{ item: CafeRow; originalIndex: number } | null>(
    null,
  );
  const undoTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  useEffect(() => {
    return () => {
      if (undoTimerRef.current) clearTimeout(undoTimerRef.current);
    };
  }, []);

  const layoutTransition = useMemo(
    () =>
      reducedMotion
        ? undefined
        : LinearTransition.springify()
            .stiffness(SPRING_PRESETS.gentle.stiffness!)
            .damping(SPRING_PRESETS.gentle.damping!)
            .mass(SPRING_PRESETS.gentle.mass!),
    [reducedMotion],
  );

  const sortByPrice = (asc: boolean) => {
    setRows((prev) => [...prev].sort((a, b) => (asc ? a.price - b.price : b.price - a.price)));
  };

  const moveRow = (id: string, delta: -1 | 1) => {
    setRows((prev) => {
      const idx = prev.findIndex((r) => r.id === id);
      const nextIdx = idx + delta;
      if (idx === -1 || nextIdx < 0 || nextIdx >= prev.length) return prev;
      const next = [...prev];
      const [moved] = next.splice(idx, 1);
      next.splice(nextIdx, 0, moved);
      return next;
    });
  };

  const removeRow = (id: string) => {
    const idx = rows.findIndex((r) => r.id === id);
    if (idx === -1) return;
    const removed = rows[idx];
    setRows((prev) => prev.filter((r) => r.id !== id));
    setPendingUndo({ item: removed, originalIndex: idx });

    if (undoTimerRef.current) clearTimeout(undoTimerRef.current);
    undoTimerRef.current = setTimeout(() => {
      setPendingUndo(null);
    }, MOTION_DURATIONS.undoTimeoutMs);
  };

  const undoRemove = () => {
    if (!pendingUndo) return;
    if (undoTimerRef.current) clearTimeout(undoTimerRef.current);
    const { item, originalIndex } = pendingUndo;
    setPendingUndo(null);
    setRows((prev) => {
      const next = [...prev];
      next.splice(Math.min(originalIndex, next.length), 0, item);
      return next;
    });
  };

  return (
    <View style={styles.stack}>
      <View style={styles.rowBetween}>
        <TactilePressable label="Price ↑" onPress={() => sortByPrice(true)} />
        <TactilePressable label="Price ↓" onPress={() => sortByPrice(false)} />
      </View>

      {rows.map((item, idx) => (
        <Animated.View
          key={item.id}
          layout={layoutTransition}
          entering={reducedMotion ? undefined : FadeIn.duration(MOTION_DURATIONS.fast)}
          exiting={reducedMotion ? undefined : FadeOut.duration(MOTION_DURATIONS.fast)}
          style={styles.listRow}
        >
          <View style={styles.rowMeta}>
            <Text style={styles.rowTitle}>
              #{idx + 1} · {item.name}
            </Text>
            <Text style={styles.rowPrice}>${item.price.toFixed(2)}</Text>
          </View>
          <View style={styles.rowActions}>
            <Pressable
              accessibilityRole="button"
              accessibilityLabel={`Move ${item.name} up`}
              accessibilityState={{ disabled: idx === 0 }}
              disabled={idx === 0}
              style={[styles.moveBtn, idx === 0 && styles.moveBtnDisabled]}
              onPress={() => moveRow(item.id, -1)}
            >
              <Text style={styles.moveBtnText}>↑</Text>
            </Pressable>
            <Pressable
              accessibilityRole="button"
              accessibilityLabel={`Move ${item.name} down`}
              accessibilityState={{ disabled: idx === rows.length - 1 }}
              disabled={idx === rows.length - 1}
              style={[styles.moveBtn, idx === rows.length - 1 && styles.moveBtnDisabled]}
              onPress={() => moveRow(item.id, 1)}
            >
              <Text style={styles.moveBtnText}>↓</Text>
            </Pressable>
            <Pressable
              accessibilityRole="button"
              accessibilityLabel={`Remove ${item.name}`}
              style={styles.removeBtn}
              onPress={() => removeRow(item.id)}
            >
              <Text style={styles.removeBtnText}>Remove</Text>
            </Pressable>
          </View>
        </Animated.View>
      ))}

      {pendingUndo && (
        <Animated.View
          accessibilityLiveRegion="polite"
          entering={reducedMotion ? undefined : FadeIn.duration(MOTION_DURATIONS.fast)}
          exiting={reducedMotion ? undefined : FadeOut.duration(MOTION_DURATIONS.fast)}
          style={styles.undoBar}
        >
          <Text style={styles.undoText}>
            Removed {pendingUndo.item.name} (slot #{pendingUndo.originalIndex + 1})
          </Text>
          <Pressable accessibilityRole="button" onPress={undoRemove} style={styles.undoBtn}>
            <Text style={styles.undoBtnText}>Undo (6s)</Text>
          </Pressable>
        </Animated.View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  stack: { gap: 12 },
  card: { padding: 16, borderRadius: 16, backgroundColor: '#fffdf9', gap: 12 },
  rowBetween: { flexDirection: 'row', justifyContent: 'space-between', gap: 12 },
  primaryBtn: {
    minHeight: 48,
    paddingHorizontal: 16,
    borderRadius: 16,
    backgroundColor: '#9c4a1a',
    alignItems: 'center',
    justifyContent: 'center',
  },
  primaryBtnText: { color: '#fffdf9', fontWeight: '700', fontSize: 16 },
  tabBar: {
    flexDirection: 'row',
    padding: 4,
    borderRadius: 16,
    backgroundColor: '#efe7dc',
    position: 'relative',
  },
  tabPill: {
    position: 'absolute',
    top: 4,
    bottom: 4,
    start: 4,
    borderRadius: 12,
    backgroundColor: '#fffdf9',
  },
  tabBtn: { flex: 1, minHeight: 44, alignItems: 'center', justifyContent: 'center' },
  tabText: { fontSize: 12, fontWeight: '700', color: '#534034' },
  tabTextActive: { color: '#9c4a1a' },
  counterRow: { flexDirection: 'row', alignItems: 'center' },
  digitViewport: { height: DIGIT_HEIGHT, overflow: 'hidden' },
  counterText: {
    height: DIGIT_HEIGHT,
    lineHeight: DIGIT_HEIGHT,
    fontSize: 36,
    fontWeight: '800',
    fontVariant: ['tabular-nums'],
    color: '#1e1510',
  },
  drawerSheet: {
    height: 160,
    padding: 16,
    borderTopLeftRadius: 24,
    borderTopRightRadius: 24,
    backgroundColor: '#9c4a1a',
  },
  drawerGrabber: {
    width: 40,
    height: 4,
    borderRadius: 999,
    backgroundColor: 'rgba(255,255,255,0.45)',
    alignSelf: 'center',
    marginBottom: 12,
  },
  drawerTitle: { color: '#fffdf9', fontSize: 16, fontWeight: '700' },
  stepTitle: { fontSize: 16, fontWeight: '700', color: '#1e1510' },
  listRow: {
    minHeight: 56,
    paddingHorizontal: 16,
    paddingVertical: 10,
    borderRadius: 16,
    backgroundColor: '#fffdf9',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 8,
  },
  rowMeta: { flex: 1 },
  rowActions: { flexDirection: 'row', alignItems: 'center', gap: 6 },
  moveBtn: {
    minWidth: 44,
    minHeight: 44,
    borderRadius: 12,
    backgroundColor: '#f3ece2',
    alignItems: 'center',
    justifyContent: 'center',
  },
  moveBtnDisabled: { opacity: 0.4 },
  moveBtnText: { fontSize: 16, fontWeight: '700', color: '#534034' },
  rowTitle: { fontSize: 16, fontWeight: '600', color: '#1e1510' },
  rowPrice: { fontSize: 12, fontVariant: ['tabular-nums'], color: '#6e594b' },
  removeBtn: {
    minHeight: 44,
    paddingHorizontal: 12,
    borderRadius: 12,
    backgroundColor: '#f3ece2',
    justifyContent: 'center',
  },
  removeBtnText: { fontSize: 12, fontWeight: '700', color: '#534034' },
  undoBar: {
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 16,
    backgroundColor: '#1e1510',
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    gap: 12,
  },
  undoText: { color: '#faf3ea', fontSize: 12, fontWeight: '600', flex: 1 },
  undoBtn: {
    minHeight: 44,
    paddingHorizontal: 16,
    borderRadius: 999,
    backgroundColor: '#e8914f',
    justifyContent: 'center',
  },
  undoBtnText: { color: '#1a110b', fontSize: 12, fontWeight: '800' },
});
```
