#!/usr/bin/env python3
"""
UI Motion Craft Automated Auditor.

Zero-dependency Python 3 CLI that audits Web, PWA, React/Tailwind, Flutter,
and React Native UI source files against UI Motion Craft guardrails:
  - motion-linear-ui       : Flag linear easing on interactive UI transitions
  - motion-duration-budget : Enforce <= 300ms interactive UI timing budget
  - motion-layout-thrash   : Flag transition: all and layout-triggering animations
  - motion-reduced-motion  : Require reduced-motion accessibility support
  - motion-pointer-guard   : Require fine-pointer guards on hover/pointer tracking
  - motion-rtl-slide       : Advisory RTL awareness check for directional slides
  - motion-tabular-counter : Require tabular numerals on animated numeric counters

Usage:
  python3 scripts/audit_motion.py <path_or_file> [--platform auto|web|pwa|flutter|rn] [--format markdown|json] [--strict] [--version]
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
import json
import math
import os
from pathlib import Path
import re
import sys
from typing import Optional


VERSION = "1.0.0"
TARGET_SCORE = 85

SUPPORTED_EXTENSIONS = {
    ".css",
    ".scss",
    ".html",
    ".tsx",
    ".jsx",
    ".vue",
    ".svelte",
    ".dart",
    ".ts",
    ".js",
}

SKIP_DIRS = {
    "node_modules",
    ".git",
    "dist",
    "build",
    ".next",
    ".dart_tool",
    "__pycache__",
    ".nuxt",
    ".svelte-kit",
    ".turbo",
    "coverage",
    "vendor",
    ".venv",
    "venv",
}

LAYOUT_THRASH_CSS_PROPS = {
    "width",
    "height",
    "top",
    "left",
    "right",
    "bottom",
    "margin",
    "margin-top",
    "margin-right",
    "margin-bottom",
    "margin-left",
    "margin-inline",
    "margin-inline-start",
    "margin-inline-end",
    "margin-block",
    "margin-block-start",
    "margin-block-end",
    "padding",
    "padding-top",
    "padding-right",
    "padding-bottom",
    "padding-left",
    "padding-inline",
    "padding-inline-start",
    "padding-inline-end",
    "padding-block",
    "padding-block-start",
    "padding-block-end",
    "font-size",
}

LAYOUT_THRASH_JS_PROPS = {
    "width",
    "height",
    "top",
    "left",
    "right",
    "bottom",
    "margin",
    "marginTop",
    "marginRight",
    "marginBottom",
    "marginLeft",
    "marginInline",
    "marginBlock",
    "padding",
    "paddingTop",
    "paddingRight",
    "paddingBottom",
    "paddingLeft",
    "paddingInline",
    "paddingBlock",
    "fontSize",
}

CSS_TIMING_KEYWORDS = {
    "ease",
    "ease-in",
    "ease-out",
    "ease-in-out",
    "linear",
    "step-start",
    "step-end",
}

CSS_TRANSITION_NON_PROP_KEYWORDS = {
    "none",
    "inherit",
    "initial",
    "unset",
    "revert",
    "revert-layer",
    "normal",
    "allow-discrete",
    "!important",
}

# Context markers indicating continuous ambient/loader/progress motion where
# linear easing or longer loop periods are intentional rather than UI bugs.
CONTINUOUS_MOTION_RE = re.compile(
    r"(?:\binfinite\b|\binfinity\b|\bwithrepeat\b|\.repeat\s*\(|"
    r"\bspin(?:ner|ning)?\b|\bload(?:er|ing)\b|\bmarquee\b|\bticker\b|"
    r"\bshimmer\b|\bskeleton\b|\bprogress(?:[-_]?bar|[-_]?fill|[-_]?ring|indicator)?\b|"
    r"\bcountdown\b|\bpulse\b|\bping\b|\bbounce\b|\bambient\b|\borbit\b|\bbreathe\b|"
    r"\bindeterminate\b|\blinearprogressindicator\b|\bcircularprogressindicator\b|"
    r"\banimate-(?:spin|pulse|ping|bounce)\b|\bundo(?:[-_]?(?:bar|progress|timer|fill|drain|window|duration))?\b|"
    r"--duration-undo\b|linear-gradient\s*\(|repeating-linear-gradient\s*\()",
    re.IGNORECASE,
)

# Context markers indicating non-UI timer / undo / debounce durations.
NON_UI_TIMER_RE = re.compile(
    r"(?:\bundo\b|\bsnack[-_]?bar\b|\btoast\b|\btimeout\b|\bdebounce\b|\bthrottle\b|"
    r"\binterval\b|\bsettimeout\b|\bsetinterval\b|future\.delayed\b|\btimer\s*\(|"
    r"--duration-undo\b|\bundo_?(?:ms|duration|window|timeout)\b|"
    r"\bshowsnackbar\b|\bnotification[-_]?duration\b|\bauto[-_]?dismiss\b)",
    re.IGNORECASE,
)

RULE_CATEGORIES: list[tuple[str, str]] = [
    ("motion-linear-ui", "Easing & Physics"),
    ("motion-duration-budget", "Timing Budget (<= 300ms)"),
    ("motion-layout-thrash", "Compositor Performance"),
    ("motion-reduced-motion", "Reduced-Motion Accessibility"),
    ("motion-pointer-guard", "Fine-Pointer Ergonomics"),
    ("motion-rtl-slide", "RTL Spatial Continuity"),
    ("motion-tabular-counter", "Tabular Counter Stability"),
]

SCORE_FORMULA_DOC = (
    "Starts at 100 (target >= 85). Capped deductions per rule keep each motion dimension balanced: "
    "`motion-linear-ui` (ERROR -8, WARN -4; cap -16); "
    "`motion-duration-budget` (ERROR >500ms -8, WARN 301-500ms -4; cap -20); "
    "`motion-layout-thrash` (ERROR layout property -10, WARN transition:all -6; cap -24); "
    "`motion-reduced-motion` (ERROR -16; cap -16); "
    "`motion-pointer-guard` (WARN -8; cap -8); "
    "`motion-rtl-slide` (WARN -8; cap -8); "
    "`motion-tabular-counter` (WARN -8; cap -8). "
    "Total possible deductions = 100; score floored at 0."
)


@dataclass
class Finding:
    rule_id: str
    category: str
    severity: str  # ERROR | WARN | INFO
    file: str
    line: int
    message: str
    evidence: str = ""
    suggestion: str = ""


@dataclass
class FileAudit:
    path: str
    platform: str
    has_motion: bool = False
    first_motion_line: int = 1
    durations_checked: int = 0
    max_duration_ms: float = 0.0
    has_reduced_motion: bool = False
    has_pointer_effect: bool = False
    has_js_pointer_listener: bool = False
    first_pointer_line: int = 1
    pointer_evidence: str = ""
    has_pointer_guard: bool = False
    has_pointer_helper_ref: bool = False
    has_directional_slide: bool = False
    first_slide_line: int = 1
    slide_evidence: str = ""
    has_rtl_awareness: bool = False
    has_animated_counter: bool = False
    first_counter_line: int = 1
    counter_evidence: str = ""
    has_tabular_nums: bool = False
    has_embedded_styles: bool = False
    ignored_lines: int = 0
    findings: list[Finding] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Line-Preserving Preprocessing, Ignore Directives & Comment Stripping
# ---------------------------------------------------------------------------


def line_number_at(text: str, index: int) -> int:
    """Return 1-indexed line number for a character offset."""
    return text.count("\n", 0, index) + 1


def line_slice_context(text: str, line_num: int, before: int = 2, after: int = 1) -> str:
    """Return a small window of surrounding lines (1-indexed) for context checks."""
    lines = text.splitlines()
    start = max(0, line_num - 1 - before)
    end = min(len(lines), line_num + after)
    return "\n".join(lines[start:end])


def _brace_delta_outside_strings(line: str) -> int:
    """Count net `{` minus `}` on a single line outside quotes/comments."""
    depth = 0
    i = 0
    n = len(line)
    in_quote: Optional[str] = None
    while i < n:
        ch = line[i]
        nxt = line[i + 1] if i + 1 < n else ""
        if in_quote:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == in_quote:
                in_quote = None
            i += 1
            continue
        if ch == "/" and nxt == "/":
            break
        if ch == "/" and nxt == "*":
            end = line.find("*/", i + 2)
            if end == -1:
                break
            i = end + 2
            continue
        if ch in ("'", '"', "`"):
            in_quote = ch
            i += 1
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
        i += 1
    return depth


def _is_standalone_ignore_comment(line: str) -> bool:
    """Return True if the line contains ONLY a motion-ignore directive comment."""
    stripped = line.strip()
    patterns = (
        r"^/\*\s*motion-ignore(?:-next-line)?\b[^*]*\*/$",
        r"^//\s*motion-ignore(?:-next-line)?\b.*$",
        r"^<!--\s*motion-ignore(?:-next-line)?\b.*?-->$",
    )
    return any(re.match(p, stripped, re.IGNORECASE) for p in patterns)


def compute_ignored_lines(raw_text: str) -> set[int]:
    """
    Identify 1-indexed line numbers covered by `motion-ignore` directives.

    Supported directives:
      - Range:      /* motion-ignore-start */ ... /* motion-ignore-end */
                    // motion-ignore-start    ... // motion-ignore-end
                    <!-- motion-ignore-start --> ... <!-- motion-ignore-end -->
      - Inline:     transition: all 650ms linear; /* motion-ignore */
                    duration: 800, // motion-ignore
                    <div class="transition-all"> <!-- motion-ignore -->
      - Next/Block: standalone /* motion-ignore */ or // motion-ignore ignores
                    the next non-empty line, or the entire `{ ... }` block if
                    that line opens a brace block.
    """
    ignored: set[int] = set()
    lines = raw_text.splitlines()
    in_explicit_block = False
    ignore_next = False
    brace_block_depth = 0

    for idx, line in enumerate(lines, start=1):
        lower = line.lower()

        if "motion-ignore-start" in lower:
            in_explicit_block = True
            ignored.add(idx)
            continue

        if "motion-ignore-end" in lower:
            ignored.add(idx)
            in_explicit_block = False
            continue

        if in_explicit_block:
            ignored.add(idx)
            continue

        if brace_block_depth > 0:
            ignored.add(idx)
            brace_block_depth += _brace_delta_outside_strings(line)
            if brace_block_depth <= 0:
                brace_block_depth = 0
            continue

        if ignore_next:
            if not line.strip():
                ignored.add(idx)
                continue
            ignored.add(idx)
            ignore_next = False
            delta = _brace_delta_outside_strings(line)
            if delta > 0:
                brace_block_depth = delta
            continue

        if "motion-ignore" in lower:
            if _is_standalone_ignore_comment(line):
                ignored.add(idx)
                ignore_next = True
            else:
                ignored.add(idx)
                delta = _brace_delta_outside_strings(line)
                if delta > 0:
                    brace_block_depth = delta

    return ignored


def mask_ignored_lines(raw_text: str, ignored_lines: set[int]) -> str:
    """Replace ignored lines with spaces while preserving exact line breaks."""
    if not ignored_lines:
        return raw_text
    out: list[str] = []
    for idx, line in enumerate(raw_text.splitlines(keepends=True), start=1):
        if idx in ignored_lines:
            if line.endswith("\r\n"):
                out.append(" " * (len(line) - 2) + "\r\n")
            elif line.endswith("\n"):
                out.append(" " * (len(line) - 1) + "\n")
            else:
                out.append(" " * len(line))
        else:
            out.append(line)
    return "".join(out)


def strip_comments_preserve_lines(
    text: str,
    *,
    allow_line_comments: bool = True,
    allow_html_comments: bool = False,
) -> str:
    """
    Strip comments while preserving exact line numbers and respecting quotes.
    """
    chars = list(text)
    n = len(chars)
    i = 0
    in_quote: Optional[str] = None

    while i < n:
        ch = chars[i]
        nxt = chars[i + 1] if i + 1 < n else ""

        if in_quote:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == in_quote:
                in_quote = None
            i += 1
            continue

        if allow_html_comments and ch == "<" and text[i : i + 4] == "<!--":
            end = text.find("-->", i + 4)
            stop = end + 3 if end != -1 else n
            for k in range(i, stop):
                if chars[k] != "\n":
                    chars[k] = " "
            i = stop
            continue

        if ch in ("'", '"', "`"):
            in_quote = ch
            i += 1
            continue

        if ch == "/" and nxt == "*":
            end = text.find("*/", i + 2)
            stop = end + 2 if end != -1 else n
            for k in range(i, stop):
                if chars[k] != "\n":
                    chars[k] = " "
            i = stop
            continue

        if allow_line_comments and ch == "/" and nxt == "/":
            prev_slice = text[max(0, i - 6) : i].lower()
            if prev_slice.endswith("http:") or prev_slice.endswith("https:"):
                i += 2
                continue
            end = text.find("\n", i + 2)
            stop = end if end != -1 else n
            for k in range(i, stop):
                chars[k] = " "
            i = stop
            continue

        i += 1

    return "".join(chars)


def _blank_span(buf: list[str], start: int, end: int) -> None:
    for k in range(start, end):
        if buf[k] != "\n":
            buf[k] = " "


def split_tag_sections(text: str) -> tuple[str, str, str]:
    """
    Split an HTML/Vue/Svelte document into three line-aligned buffers:
      (markup_only, styles_only, scripts_only)
    """
    markup_buf = list(text)
    styles_buf = ["\n" if c == "\n" else " " for c in text]
    scripts_buf = ["\n" if c == "\n" else " " for c in text]

    for m in re.finditer(
        r"<(style|script)\b[^>]*>([\s\S]*?)</\1\s*>", text, re.IGNORECASE
    ):
        tag = m.group(1).lower()
        inner_start, inner_end = m.span(2)
        _blank_span(markup_buf, m.start(), m.end())
        target = styles_buf if tag == "style" else scripts_buf
        for k in range(inner_start, inner_end):
            target[k] = text[k]

    return "".join(markup_buf), "".join(styles_buf), "".join(scripts_buf)


# ---------------------------------------------------------------------------
# Tokenization, CSS Variable Resolution & Time Normalization
# ---------------------------------------------------------------------------


def _split_top_level_comma(expr: str) -> list[str]:
    parts: list[str] = []
    depth = 0
    start = 0
    in_quote: Optional[str] = None
    for idx, ch in enumerate(expr):
        if in_quote:
            if ch == in_quote:
                in_quote = None
            continue
        if ch in ("'", '"'):
            in_quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif ch == "," and depth == 0:
            parts.append(expr[start:idx])
            start = idx + 1
    parts.append(expr[start:])
    return parts


def _split_css_tokens(expr: str) -> list[str]:
    """Split a CSS value expression on whitespace outside parentheses/quotes."""
    tokens: list[str] = []
    buf: list[str] = []
    depth = 0
    in_quote: Optional[str] = None
    for ch in expr:
        if in_quote:
            buf.append(ch)
            if ch == in_quote:
                in_quote = None
            continue
        if ch in ("'", '"'):
            in_quote = ch
            buf.append(ch)
        elif ch == "(":
            depth += 1
            buf.append(ch)
        elif ch == ")":
            depth = max(0, depth - 1)
            buf.append(ch)
        elif ch.isspace() and depth == 0:
            if buf:
                tokens.append("".join(buf))
                buf = []
        else:
            buf.append(ch)
    if buf:
        tokens.append("".join(buf))
    return tokens


def extract_css_vars(css_text: str) -> dict[str, str]:
    """Extract canonical CSS custom properties (`--name: value;`) from CSS."""
    variables: dict[str, str] = {}
    for m in re.finditer(r"(--[A-Za-z0-9_-]+)\s*:\s*([^;}\n]+)", css_text):
        name = m.group(1).strip()
        val = re.sub(r"\s*!important\s*$", "", m.group(2).strip(), flags=re.IGNORECASE).strip()
        # Keep first declaration (typically canonical `:root` token value, not media overrides)
        if name not in variables and val:
            variables[name] = val
    return variables


def resolve_css_var(
    raw_val: str,
    file_vars: dict[str, str],
    project_vars: dict[str, str],
    depth: int = 0,
) -> str:
    """Resolve `var(--token)` or `var(--token, fallback)` recursively."""
    val = raw_val.strip()
    if depth > 4 or "var(" not in val:
        return val

    def _replace(match: re.Match[str]) -> str:
        inner = match.group(1).strip()
        parts = _split_top_level_comma(inner)
        var_name = parts[0].strip()
        fallback = parts[1].strip() if len(parts) > 1 else None
        resolved = file_vars.get(var_name) or project_vars.get(var_name)
        if resolved is not None:
            return resolve_css_var(resolved, file_vars, project_vars, depth + 1)
        if fallback is not None:
            return resolve_css_var(fallback, file_vars, project_vars, depth + 1)
        return match.group(0)

    pattern = re.compile(r"var\(([^()]+(?:\([^()]*\)[^()]*)*)\)")
    new_val = pattern.sub(_replace, val)
    if new_val != val and "var(" in new_val:
        return resolve_css_var(new_val, file_vars, project_vars, depth + 1)
    return new_val


def parse_css_time_ms(token: str) -> Optional[float]:
    """Parse a CSS time token (`220ms`, `0.6s`, `.35s`) into milliseconds."""
    s = re.sub(r"\s*!important\s*$", "", token.strip(), flags=re.IGNORECASE).strip().lower()
    m = re.fullmatch(r"(\d+(?:\.\d+)?|\.\d+)\s*(ms|s)", s)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2)
    return val if unit == "ms" else val * 1000.0


def format_ms(ms: float) -> str:
    """Format milliseconds cleanly: 220.0 -> '220ms', 650.0 -> '650ms'."""
    rounded = round(ms, 2)
    if math.isclose(rounded, round(rounded), abs_tol=1e-4):
        return f"{int(round(rounded))}ms"
    return f"{rounded:g}ms"


# ---------------------------------------------------------------------------
# File Discovery & Platform Detection
# ---------------------------------------------------------------------------


def collect_files(target: Path) -> list[Path]:
    """Collect target file or recursively scan supported UI files."""
    if target.is_file():
        return [target]
    found: list[Path] = []
    for root, dirs, files in os.walk(target):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for fname in sorted(files):
            if fname.endswith((".min.css", ".min.js")):
                continue
            fpath = Path(root) / fname
            if fpath.suffix.lower() in SUPPORTED_EXTENSIONS:
                found.append(fpath)
    return found


def detect_file_platform(
    path: Path,
    raw_text: str,
    forced_platform: str,
    has_project_manifest: bool,
) -> str:
    """Detect effective platform for a file."""
    if forced_platform != "auto":
        return forced_platform
    ext = path.suffix.lower()
    if ext == ".dart":
        return "flutter"
    if ext in {".tsx", ".jsx", ".ts", ".js"}:
        if re.search(
            r"""(?:from\s+['"]react-native(?:-reanimated|-gesture-handler)?['"]|"""
            r"""require\(\s*['"]react-native(?:-reanimated|-gesture-handler)?['"]\s*\)|"""
            r"""\bStyleSheet\.create\s*\(|\bI18nManager\b|\bAccessibilityInfo\b|"""
            r"""\buseSharedValue\b|\buseAnimatedStyle\b|\bwithSpring\s*\(|\bwithTiming\s*\()""",
            raw_text,
        ):
            return "rn"
    if ext == ".html":
        if has_project_manifest or re.search(
            r"""(?:rel\s*=\s*["']manifest["']|apple-mobile-web-app|viewport-fit|name\s*=\s*["']theme-color["'])""",
            raw_text,
            re.IGNORECASE,
        ):
            return "pwa"
    return "web"


def platform_family(platform: str) -> str:
    """Group platforms that share accessibility/CSS conventions."""
    if platform in ("web", "pwa"):
        return "web"
    return platform


# ---------------------------------------------------------------------------
# Finding Helpers
# ---------------------------------------------------------------------------


def _record_motion(audit: FileAudit, line: int) -> None:
    if not audit.has_motion:
        audit.has_motion = True
        audit.first_motion_line = line
    elif line < audit.first_motion_line:
        audit.first_motion_line = line


def _record_duration(
    audit: FileAudit,
    ms: float,
    line: int,
    evidence: str,
    platform_hint: Optional[str] = None,
) -> None:
    """Evaluate a parsed interactive UI duration against the <= 300ms budget."""
    audit.durations_checked += 1
    if ms > audit.max_duration_ms:
        audit.max_duration_ms = ms
    if ms <= 300.0 + 1e-6:
        return

    plat = platform_hint or audit.platform
    if plat == "flutter":
        hint = "Use `Duration(milliseconds: 100)` for press, `150` for micro-states, `220` for panels, or `<= 300` max."
    elif plat == "rn":
        hint = "Use `withSpring` (`snappy`/`gentle`) or `withTiming(..., { duration: 150..220 })` (strictly `<= 300ms`)."
    else:
        hint = "Keep UI transitions `<= 300ms` (`--duration-press: 100ms`, `--duration-fast: 150ms`, `--duration-normal: 220ms`, `--duration-emphasis: 300ms`)."

    if ms > 500.0 + 1e-6:
        audit.findings.append(
            Finding(
                rule_id="motion-duration-budget",
                category="Timing Budget (<= 300ms)",
                severity="ERROR",
                file=audit.path,
                line=line,
                message=f"Sluggish UI animation duration ({format_ms(ms)} > 500ms budget ceiling).",
                evidence=evidence.strip(),
                suggestion=hint,
            )
        )
    else:
        audit.findings.append(
            Finding(
                rule_id="motion-duration-budget",
                category="Timing Budget (<= 300ms)",
                severity="WARN",
                file=audit.path,
                line=line,
                message=f"Slow UI animation duration ({format_ms(ms)}; target <= 300ms for snappy interactions).",
                evidence=evidence.strip(),
                suggestion=hint,
            )
        )


def _record_pointer_effect(
    audit: FileAudit, line: int, evidence: str, *, is_js_listener: bool = False
) -> None:
    if not audit.has_pointer_effect:
        audit.has_pointer_effect = True
        audit.first_pointer_line = line
        audit.pointer_evidence = evidence
    elif line < audit.first_pointer_line:
        audit.first_pointer_line = line
    if is_js_listener:
        audit.has_js_pointer_listener = True


def _record_directional_slide(audit: FileAudit, line: int, evidence: str) -> None:
    if not audit.has_directional_slide:
        audit.has_directional_slide = True
        audit.first_slide_line = line
        audit.slide_evidence = evidence
    elif line < audit.first_slide_line:
        audit.first_slide_line = line


def _record_animated_counter(audit: FileAudit, line: int, evidence: str) -> None:
    if not audit.has_animated_counter:
        audit.has_animated_counter = True
        audit.first_counter_line = line
        audit.counter_evidence = evidence
    elif line < audit.first_counter_line:
        audit.first_counter_line = line


# ---------------------------------------------------------------------------
# CSS / SCSS / <style> Structural Parsing & Checks
# ---------------------------------------------------------------------------


def extract_keyframes_blocks(css_text: str) -> list[tuple[str, int, int, str]]:
    """
    Extract `(name, body_start_offset, body_end_offset, body_text)` for all
    `@keyframes` (and vendor-prefixed `@-webkit-keyframes`) blocks using
    balanced brace walking.
    """
    blocks: list[tuple[str, int, int, str]] = []
    n = len(css_text)
    for m in re.finditer(
        r"@(?:-[a-z]+-)?keyframes\s+([A-Za-z0-9_-]+|\"[^\"]+\"|'[^']+')\s*\{",
        css_text,
        re.IGNORECASE,
    ):
        name = m.group(1).strip("'\"")
        body_start = m.end()
        depth = 1
        i = body_start
        in_quote: Optional[str] = None
        while i < n and depth > 0:
            ch = css_text[i]
            if in_quote:
                if ch == "\\" and i + 1 < n:
                    i += 2
                    continue
                if ch == in_quote:
                    in_quote = None
                i += 1
                continue
            if ch in ("'", '"'):
                in_quote = ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
            i += 1
        body_end = i - 1 if depth == 0 else n
        blocks.append((name, body_start, body_end, css_text[body_start:body_end]))
    return blocks


def _enclosing_css_block_context(css_text: str, pos: int) -> str:
    """Return the enclosing CSS rule's selector and body text around `pos`."""
    # Walk backward to find the opening `{` of the innermost enclosing rule
    depth = 0
    open_brace = -1
    i = pos - 1
    while i >= 0:
        ch = css_text[i]
        if ch == "}":
            depth += 1
        elif ch == "{":
            if depth == 0:
                open_brace = i
                break
            depth -= 1
        i -= 1

    if open_brace == -1:
        # Inline style or top-level; return local line
        return line_slice_context(css_text, line_number_at(css_text, pos), 1, 1)

    # Find selector start before open_brace
    sel_start = max(
        css_text.rfind("}", 0, open_brace),
        css_text.rfind("{", 0, open_brace),
        css_text.rfind(";", 0, open_brace),
    )
    selector = css_text[sel_start + 1 : open_brace]

    # Find matching closing `}`
    depth = 1
    j = open_brace + 1
    n = len(css_text)
    while j < n and depth > 0:
        if css_text[j] == "{":
            depth += 1
        elif css_text[j] == "}":
            depth -= 1
        j += 1
    body = css_text[open_brace + 1 : min(j, n)]
    return selector + "\n" + body


def _check_css_transition_value(
    raw_value: str,
    line: int,
    context_text: str,
    audit: FileAudit,
    file_vars: dict[str, str],
    project_vars: dict[str, str],
) -> None:
    """Audit a CSS `transition:` shorthand value."""
    stripped = raw_value.strip()
    if not stripped:
        return
    lower_clean = re.sub(r"\s*!important\s*$", "", stripped, flags=re.IGNORECASE).strip().lower()
    if lower_clean in {"none", "inherit", "initial", "unset", "revert", "revert-layer"}:
        return

    _record_motion(audit, line)
    items = _split_top_level_comma(stripped)

    for raw_item in items:
        item = raw_item.strip()
        if not item:
            continue
        item_ctx = f"{item}\n{context_text}"
        is_continuous = bool(CONTINUOUS_MOTION_RE.search(item_ctx))
        is_non_ui_timer = bool(NON_UI_TIMER_RE.search(item_ctx))

        resolved = resolve_css_var(item, file_vars, project_vars)
        tokens = _split_css_tokens(resolved)

        prop_tokens: list[str] = []
        times_ms: list[float] = []
        has_linear = False
        has_unresolved_var = "var(" in resolved

        for tok in tokens:
            clean_tok = re.sub(r"!important$", "", tok, flags=re.IGNORECASE).strip()
            if not clean_tok:
                continue
            low = clean_tok.lower()
            t_ms = parse_css_time_ms(clean_tok)
            if t_ms is not None:
                times_ms.append(t_ms)
                continue
            if low == "linear":
                has_linear = True
                continue
            if low in CSS_TIMING_KEYWORDS or re.match(
                r"^(?:cubic-bezier|steps|linear)\s*\(", low
            ):
                continue
            if low in CSS_TRANSITION_NON_PROP_KEYWORDS:
                continue
            if low.startswith("var("):
                continue
            prop_tokens.append(low)

        # Property check (motion-layout-thrash)
        if prop_tokens:
            for prop in prop_tokens:
                if prop == "all":
                    audit.findings.append(
                        Finding(
                            rule_id="motion-layout-thrash",
                            category="Compositor Performance",
                            severity="WARN",
                            file=audit.path,
                            line=line,
                            message="Avoid `transition: all` — it accidentally animates layout/paint properties and causes jank.",
                            evidence=f"transition: {item}",
                            suggestion="Target explicit compositor-only properties (`transform`, `opacity`, `clip-path`) or explicit paint colors.",
                        )
                    )
                elif prop in LAYOUT_THRASH_CSS_PROPS:
                    audit.findings.append(
                        Finding(
                            rule_id="motion-layout-thrash",
                            category="Compositor Performance",
                            severity="ERROR",
                            file=audit.path,
                            line=line,
                            message=f"Transitioning layout-triggering property `{prop}` forces main-thread reflow every frame.",
                            evidence=f"transition: {item}",
                            suggestion="Animate compositor-only `transform`, `opacity`, or `clip-path` (or use FLIP / View Transitions).",
                        )
                    )
        elif times_ms and not has_unresolved_var:
            # CSS shorthand `transition: 250ms ease-out` implicitly defaults to `all`
            audit.findings.append(
                Finding(
                    rule_id="motion-layout-thrash",
                    category="Compositor Performance",
                    severity="WARN",
                    file=audit.path,
                    line=line,
                    message="CSS `transition` shorthand omits property name, which implicitly defaults to `all`.",
                    evidence=f"transition: {item}",
                    suggestion="Explicitly list compositor properties (e.g., `transition: transform 220ms var(--ease-out), opacity 150ms var(--ease-out)`).",
                )
            )

        # Duration check (first <time> is duration; second is delay)
        if times_ms and not (is_continuous or is_non_ui_timer):
            _record_duration(audit, times_ms[0], line, f"transition: {item}")

        # Linear easing check
        if has_linear and not is_continuous:
            audit.findings.append(
                Finding(
                    rule_id="motion-linear-ui",
                    category="Easing & Physics",
                    severity="ERROR",
                    file=audit.path,
                    line=line,
                    message="Interactive CSS transition uses robotic `linear` easing.",
                    evidence=f"transition: {item}",
                    suggestion="Use `--ease-out` (`cubic-bezier(0.22, 1, 0.36, 1)`), `--ease-snappy`, or `--ease-spring` for UI transitions.",
                )
            )


def check_css_block(
    css_text: str,
    audit: FileAudit,
    file_vars: dict[str, str],
    project_vars: dict[str, str],
    *,
    is_inline_attr: bool = False,
    base_line: int = 1,
) -> None:
    """Run all motion checks on a CSS/SCSS/<style> or inline style buffer."""
    if not css_text.strip():
        return

    def _line(offset: int) -> int:
        return base_line + css_text.count("\n", 0, offset)

    # Accessibility & craft capability signals
    if re.search(r"prefers-reduced-motion", css_text, re.IGNORECASE):
        audit.has_reduced_motion = True
    if re.search(
        r"\(\s*(?:any-)?(?:hover\s*:\s*hover|pointer\s*:\s*fine)\s*\)",
        css_text,
        re.IGNORECASE,
    ):
        audit.has_pointer_guard = True
    if re.search(
        r"(?:\[\s*dir\s*=\s*['\"]?rtl['\"]?\s*\]|:dir\s*\(\s*rtl\s*\))",
        css_text,
        re.IGNORECASE,
    ):
        audit.has_rtl_awareness = True
    if re.search(
        r"(?:font-variant-numeric\s*:[^;}\n]*tabular-nums|font-feature-settings\s*:[^;}\n]*['\"]tnum['\"])",
        css_text,
        re.IGNORECASE,
    ):
        audit.has_tabular_nums = True

    # Pointer-tracking CSS class/selector detection (magnetic / spotlight)
    if not is_inline_attr:
        for m in re.finditer(
            r"(?:(?:\.|\[data-)[A-Za-z0-9_-]*(?:magnetic|spotlight)[A-Za-z0-9_-]*)",
            css_text,
            re.IGNORECASE,
        ):
            _record_pointer_effect(audit, _line(m.start()), m.group(0), is_js_listener=False)

    # Animated counter CSS selector detection
    if not is_inline_attr:
        for m in re.finditer(
            r"\.(?:[A-Za-z0-9_-]*(?:number-counter|rolling-number|rolling-digit|rolling-counter|count-up|animated-counter|tabular-counter|digit-reel|odometer)[A-Za-z0-9_-]*)",
            css_text,
            re.IGNORECASE,
        ):
            _record_animated_counter(audit, _line(m.start()), m.group(0))

    # 1. Inspect @keyframes blocks for layout-thrashing properties & directional slides
    kf_blocks = extract_keyframes_blocks(css_text) if not is_inline_attr else []
    kf_ranges: list[tuple[int, int]] = []
    for kf_name, body_start, body_end, body in kf_blocks:
        kf_ranges.append((body_start, body_end))
        kf_line = _line(body_start)
        _record_motion(audit, kf_line)

        # Directional slide keyframe detection
        if re.search(
            r"(?:slide(?:[-_]?(?:in|out))?[-_]?(?:left|right|next|prev)|step[-_]?(?:next|prev|forward|back))",
            kf_name,
            re.IGNORECASE,
        ) or (
            re.search(r"(?:slide|step|wizard|carousel|page)", kf_name, re.IGNORECASE)
            and re.search(r"translateX\s*\(|translate3d\s*\(\s*-?(?!0(?:px|%|em|rem)?\s*,)", body, re.IGNORECASE)
        ):
            _record_directional_slide(audit, kf_line, f"@keyframes {kf_name}")

        # Check layout-triggering declarations inside @keyframes
        flagged_props: set[str] = set()
        for pm in re.finditer(
            r"(?<![A-Za-z0-9_-])([a-z-]+)\s*:\s*([^;}\n]+)",
            body,
            re.IGNORECASE,
        ):
            prop = pm.group(1).lower()
            if prop in LAYOUT_THRASH_CSS_PROPS and prop not in flagged_props:
                flagged_props.add(prop)
                prop_line = _line(body_start + pm.start())
                audit.findings.append(
                    Finding(
                        rule_id="motion-layout-thrash",
                        category="Compositor Performance",
                        severity="ERROR",
                        file=audit.path,
                        line=prop_line,
                        message=f"`@keyframes {kf_name}` animates layout-triggering property `{prop}` (causes reflow every frame).",
                        evidence=f"@keyframes {kf_name}: {prop}: {pm.group(2).strip()}",
                        suggestion="Replace with compositor-only `transform` (`translate3d`/`scale`), `opacity`, or `clip-path`.",
                    )
                )

    def _inside_keyframes(offset: int) -> bool:
        return any(s <= offset < e for s, e in kf_ranges)

    # Directional slide selectors with translateX outside @keyframes (O(N) scan)
    if not is_inline_attr:
        pos = 0
        while True:
            open_idx = css_text.find("{", pos)
            if open_idx == -1:
                break
            close_idx = css_text.find("}", open_idx + 1)
            if close_idx == -1:
                break
            next_open = css_text.find("{", open_idx + 1, close_idx)
            if next_open != -1:
                # Outer at-rule (@media, @supports, @keyframes); advance to inner rule
                pos = open_idx + 1
                continue
            pos = close_idx + 1
            if _inside_keyframes(open_idx):
                continue
            sel_start = max(
                css_text.rfind("}", 0, open_idx),
                css_text.rfind("{", 0, open_idx),
                css_text.rfind(";", 0, open_idx),
            )
            selector = css_text[sel_start + 1 : open_idx]
            if "@" in selector:
                continue
            body = css_text[open_idx + 1 : close_idx]
            if re.search(
                r"(?:slide[-_]?(?:in|out)?[-_]?(?:left|right|next|prev)|step[-_]?(?:next|prev)|slideIn(?:Left|Right)|slideOut(?:Left|Right))",
                selector,
                re.IGNORECASE,
            ):
                _record_directional_slide(audit, _line(sel_start + 1), selector.strip()[:60])
            elif re.search(r"(?:slide|step|wizard|carousel)", selector, re.IGNORECASE) and re.search(
                r"translateX\s*\(\s*(?!0(?:px|%|em|rem)?\s*\))",
                body,
                re.IGNORECASE,
            ):
                _record_directional_slide(audit, _line(sel_start + 1), selector.strip()[:60])

    # 2. CSS `transition:` shorthand
    for m in re.finditer(
        r"(?<![A-Za-z0-9_-])transition\s*:\s*([^;}\"'\n]+)",
        css_text,
        re.IGNORECASE,
    ):
        line = _line(m.start())
        ctx = _enclosing_css_block_context(css_text, m.start()) if not is_inline_attr else css_text
        _check_css_transition_value(m.group(1), line, ctx, audit, file_vars, project_vars)

    # 3. CSS `transition-property:`
    for m in re.finditer(
        r"(?<![A-Za-z0-9_-])transition-property\s*:\s*([^;}\"'\n]+)",
        css_text,
        re.IGNORECASE,
    ):
        raw_val = m.group(1).strip()
        line = _line(m.start())
        if raw_val.lower() in {"none", "inherit", "initial", "unset"}:
            continue
        _record_motion(audit, line)
        resolved = resolve_css_var(raw_val, file_vars, project_vars)
        for item in _split_top_level_comma(resolved):
            prop = re.sub(r"\s*!important\s*$", "", item.strip(), flags=re.IGNORECASE).strip().lower()
            if prop == "all":
                audit.findings.append(
                    Finding(
                        rule_id="motion-layout-thrash",
                        category="Compositor Performance",
                        severity="WARN",
                        file=audit.path,
                        line=line,
                        message="Avoid `transition-property: all` — it causes accidental layout/paint thrashing.",
                        evidence=f"transition-property: {raw_val}",
                        suggestion="Specify compositor-only properties (`transform`, `opacity`, `clip-path`).",
                    )
                )
            elif prop in LAYOUT_THRASH_CSS_PROPS:
                audit.findings.append(
                    Finding(
                        rule_id="motion-layout-thrash",
                        category="Compositor Performance",
                        severity="ERROR",
                        file=audit.path,
                        line=line,
                        message=f"`transition-property` includes layout-triggering property `{prop}`.",
                        evidence=f"transition-property: {raw_val}",
                        suggestion="Animate `transform`, `opacity`, or `clip-path` instead of layout properties.",
                    )
                )

    # 4. CSS `transition-duration:` and `animation-duration:`
    for m in re.finditer(
        r"(?<![A-Za-z0-9_-])(transition|animation)-duration\s*:\s*([^;}\"'\n]+)",
        css_text,
        re.IGNORECASE,
    ):
        kind = m.group(1).lower()
        raw_val = m.group(2).strip()
        line = _line(m.start())
        ctx = _enclosing_css_block_context(css_text, m.start()) if not is_inline_attr else css_text
        full_ctx = f"{raw_val}\n{ctx}"
        is_exempt = bool(CONTINUOUS_MOTION_RE.search(full_ctx) or NON_UI_TIMER_RE.search(full_ctx))

        resolved = resolve_css_var(raw_val, file_vars, project_vars)
        for item in _split_top_level_comma(resolved):
            ms = parse_css_time_ms(item)
            if ms is None:
                continue
            if ms > 0.05:
                _record_motion(audit, line)
            if not is_exempt:
                _record_duration(audit, ms, line, f"{kind}-duration: {raw_val}")

    # 5. CSS `transition-timing-function:` and `animation-timing-function:`
    for m in re.finditer(
        r"(?<![A-Za-z0-9_-])(transition|animation)-timing-function\s*:\s*([^;}\"'\n]+)",
        css_text,
        re.IGNORECASE,
    ):
        kind = m.group(1).lower()
        raw_val = m.group(2).strip()
        line = _line(m.start())
        ctx = _enclosing_css_block_context(css_text, m.start()) if not is_inline_attr else css_text
        full_ctx = f"{raw_val}\n{ctx}"
        is_continuous = bool(CONTINUOUS_MOTION_RE.search(full_ctx))
        resolved = resolve_css_var(raw_val, file_vars, project_vars)
        for item in _split_top_level_comma(resolved):
            clean = re.sub(r"\s*!important\s*$", "", item.strip(), flags=re.IGNORECASE).strip().lower()
            if clean == "linear" and not is_continuous:
                audit.findings.append(
                    Finding(
                        rule_id="motion-linear-ui",
                        category="Easing & Physics",
                        severity="ERROR" if kind == "transition" else "WARN",
                        file=audit.path,
                        line=line,
                        message=f"UI `{kind}-timing-function` uses robotic `linear` easing.",
                        evidence=f"{kind}-timing-function: {raw_val}",
                        suggestion="Use `--ease-out` (`cubic-bezier(0.22, 1, 0.36, 1)`), `--ease-in-out`, or `--ease-spring`.",
                    )
                )

    # 6. CSS `animation:` shorthand
    for m in re.finditer(
        r"(?<![A-Za-z0-9_-])animation\s*:\s*([^;}\"'\n]+)",
        css_text,
        re.IGNORECASE,
    ):
        raw_val = m.group(1).strip()
        lower_clean = re.sub(r"\s*!important\s*$", "", raw_val, flags=re.IGNORECASE).strip().lower()
        if lower_clean in {"none", "inherit", "initial", "unset", "revert"}:
            continue
        line = _line(m.start())
        _record_motion(audit, line)
        ctx = _enclosing_css_block_context(css_text, m.start()) if not is_inline_attr else css_text

        for raw_item in _split_top_level_comma(raw_val):
            item = raw_item.strip()
            if not item:
                continue
            item_ctx = f"{item}\n{ctx}"
            is_continuous = bool(CONTINUOUS_MOTION_RE.search(item_ctx))
            is_non_ui_timer = bool(NON_UI_TIMER_RE.search(item_ctx))

            resolved = resolve_css_var(item, file_vars, project_vars)
            tokens = _split_css_tokens(resolved)

            times_ms: list[float] = []
            has_linear = False
            for tok in tokens:
                clean_tok = re.sub(r"!important$", "", tok, flags=re.IGNORECASE).strip()
                low = clean_tok.lower()
                t_ms = parse_css_time_ms(clean_tok)
                if t_ms is not None:
                    times_ms.append(t_ms)
                elif low == "linear":
                    has_linear = True

            if times_ms and not (is_continuous or is_non_ui_timer):
                _record_duration(audit, times_ms[0], line, f"animation: {item}")

            if has_linear and not is_continuous:
                audit.findings.append(
                    Finding(
                        rule_id="motion-linear-ui",
                        category="Easing & Physics",
                        severity="WARN",
                        file=audit.path,
                        line=line,
                        message="CSS `animation` uses `linear` easing without an infinite/loader/progress context.",
                        evidence=f"animation: {item}",
                        suggestion="Use `--ease-out` / `--ease-spring` for UI transitions (reserve `linear` for continuous spinners/marquees/progress bars).",
                    )
                )

    # 7. CSS `animation-name:` (for motion presence)
    for m in re.finditer(
        r"(?<![A-Za-z0-9_-])animation-name\s*:\s*([^;}\"'\n]+)",
        css_text,
        re.IGNORECASE,
    ):
        val = m.group(1).strip().lower()
        if val not in {"none", "inherit", "initial", "unset"}:
            _record_motion(audit, _line(m.start()))


# ---------------------------------------------------------------------------
# Tailwind Class Extraction & Checks
# ---------------------------------------------------------------------------


def _looks_like_tailwind_class_list(text: str) -> bool:
    """Verify a JS/TS string literal looks like Tailwind utility classes."""
    stripped = text.strip()
    if not stripped or len(stripped) > 2000:
        return False
    if "://" in stripped or "; " in stripped or ", " in stripped:
        return False
    tokens = stripped.split()
    if not tokens:
        return False
    valid_token_re = re.compile(r"^[!@a-zA-Z0-9\[\]()_./:%#+-]+$")
    tw_signal_re = re.compile(
        r"^(?:[a-z0-9\[\]()_@-]+:)*-?(?:transition|duration|ease|animate|motion-reduce|motion-safe|"
        r"tabular-nums|scale|translate|rotate|opacity|transform|flex|grid|bg|text|p|px|py|m|mx|my|gap|rounded|shadow)(?:-|$)"
    )
    has_signal = False
    for tok in tokens:
        if not valid_token_re.match(tok):
            return False
        if tw_signal_re.match(tok):
            has_signal = True
    return has_signal


def extract_tailwind_class_groups(code_text: str, ext: str) -> list[tuple[int, str]]:
    """Extract `(line_number, class_string)` groups from HTML/JSX/TSX/Vue/Svelte."""
    groups: list[tuple[int, str]] = []
    seen_spans: set[tuple[int, int]] = set()

    attr_re = re.compile(
        r"""(?<![A-Za-z0-9_-])(?:className|class)\s*=\s*(?:"([^"]*)"|'([^']*)'|\{\s*`([^`]*)`\s*\})""",
        re.DOTALL,
    )
    for m in attr_re.finditer(code_text):
        content = m.group(1) if m.group(1) is not None else (m.group(2) if m.group(2) is not None else m.group(3))
        if content is None:
            continue
        seen_spans.add(m.span())
        cleaned = re.sub(r"\$\{[^}]*\}", " ", content)
        if cleaned.strip():
            groups.append((line_number_at(code_text, m.start()), cleaned))

    if ext == ".html":
        return groups

    str_re = re.compile(
        r"""(?:"([^"\n\\]*(?:\\.[^"\n\\]*)*)"|'([^'\n\\]*(?:\\.[^'\n\\]*)*)'|`([^`]*)`)"""
    )
    for m in str_re.finditer(code_text):
        if any(s <= m.start() and m.end() <= e for s, e in seen_spans):
            continue
        raw = m.group(1) if m.group(1) is not None else (m.group(2) if m.group(2) is not None else m.group(3))
        if not raw:
            continue
        cleaned = re.sub(r"\$\{[^}]*\}", " ", raw)
        if _looks_like_tailwind_class_list(cleaned):
            groups.append((line_number_at(code_text, m.start()), cleaned))

    return groups


def _strip_tailwind_variants(token: str) -> tuple[list[str], str]:
    """Split `hover:motion-reduce:duration-500` -> (['hover', 'motion-reduce'], 'duration-500')."""
    variants: list[str] = []
    buf: list[str] = []
    bracket_depth = 0
    for ch in token:
        if ch == "[":
            bracket_depth += 1
            buf.append(ch)
        elif ch == "]":
            bracket_depth = max(0, bracket_depth - 1)
            buf.append(ch)
        elif ch == ":" and bracket_depth == 0:
            variants.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    base = "".join(buf).lstrip("!")
    return variants, base


def check_tailwind_groups(
    groups: list[tuple[int, str]],
    full_text: str,
    audit: FileAudit,
    file_vars: dict[str, str],
    project_vars: dict[str, str],
) -> None:
    """Run motion checks on extracted Tailwind class lists."""
    for line, class_str in groups:
        tokens = class_str.split()
        line_ctx = line_slice_context(full_text, line, before=1, after=1)
        group_ctx = f"{class_str}\n{line_ctx}"
        is_continuous = bool(CONTINUOUS_MOTION_RE.search(group_ctx))
        is_non_ui_timer = bool(NON_UI_TIMER_RE.search(group_ctx))

        for raw_tok in tokens:
            variants, base = _strip_tailwind_variants(raw_tok)

            if any(v in {"motion-reduce", "motion-safe"} for v in variants):
                audit.has_reduced_motion = True
            if any(
                "pointer:fine" in v.replace(" ", "")
                or "hover:hover" in v.replace(" ", "")
                or v in {"pointer-fine", "can-hover"}
                for v in variants
            ):
                audit.has_pointer_guard = True
            if any(v in {"rtl", "ltr"} or "dir=rtl" in v.replace("'", "").replace('"', "") for v in variants):
                audit.has_rtl_awareness = True

            if base == "tabular-nums":
                audit.has_tabular_nums = True
                continue

            if re.search(
                r"(?:^|-)(?:number-counter|rolling-number|rolling-digit|count-up|animated-counter|tabular-counter|odometer)(?:-|$)",
                base,
                re.IGNORECASE,
            ):
                _record_animated_counter(audit, line, base)

            if re.search(r"(?:^|-)(?:magnetic|spotlight)(?:-|$)", base, re.IGNORECASE):
                _record_pointer_effect(audit, line, base, is_js_listener=False)

            if re.search(
                r"(?:^|-)(?:slide-in-right|slide-in-left|slide-out-right|slide-out-left|slide-next|slide-prev)(?:-|$)",
                base,
                re.IGNORECASE,
            ):
                _record_directional_slide(audit, line, base)

            # Motion presence
            if (
                base == "transition"
                or (base.startswith("transition-") and base != "transition-none")
                or (base.startswith("animate-") and base != "animate-none")
            ):
                _record_motion(audit, line)

            # 1. Tailwind transition-all
            if base == "transition-all":
                audit.findings.append(
                    Finding(
                        rule_id="motion-layout-thrash",
                        category="Compositor Performance",
                        severity="WARN",
                        file=audit.path,
                        line=line,
                        message="Avoid Tailwind `transition-all` — it animates unintended layout/paint properties.",
                        evidence=raw_tok,
                        suggestion="Use `transition-transform`, `transition-opacity`, or `transition-colors` instead.",
                    )
                )

            # 2. Tailwind ease-linear
            if base == "ease-linear" and not is_continuous:
                _record_motion(audit, line)
                audit.findings.append(
                    Finding(
                        rule_id="motion-linear-ui",
                        category="Easing & Physics",
                        severity="ERROR",
                        file=audit.path,
                        line=line,
                        message="Tailwind `ease-linear` creates robotic constant-velocity UI motion.",
                        evidence=raw_tok,
                        suggestion="Use `ease-out` or a custom cubic-bezier token (`ease-[cubic-bezier(0.22,1,0.36,1)]`).",
                    )
                )

            # 3. Tailwind duration-<N> / duration-[<val>]
            m_dur_num = re.fullmatch(r"duration-(\d+)", base)
            if m_dur_num:
                ms = float(m_dur_num.group(1))
                if ms > 0:
                    _record_motion(audit, line)
                if not (is_continuous or is_non_ui_timer):
                    _record_duration(audit, ms, line, raw_tok)
                continue

            m_dur_arb = re.fullmatch(r"duration-\[(.+)\]", base)
            if m_dur_arb:
                inner = m_dur_arb.group(1).strip()
                if "--duration-undo" in inner.lower():
                    continue
                resolved = resolve_css_var(inner, file_vars, project_vars)
                ms = parse_css_time_ms(resolved)
                if ms is not None:
                    if ms > 0:
                        _record_motion(audit, line)
                    if not (is_continuous or is_non_ui_timer):
                        _record_duration(audit, ms, line, raw_tok)


# ---------------------------------------------------------------------------
# JS / TS / React / Framer Motion / WAAPI / React Native Checks
# ---------------------------------------------------------------------------


def _parse_js_duration_ms(
    raw_val: str,
    full_text: str,
    match_start: int,
    platform: str,
) -> Optional[float]:
    """
    Parse a JS/TS/Framer/WAAPI/RN `duration: <val>` expression into milliseconds.
    Handles string time units (`'600ms'`, `'0.6s'`), Framer Motion seconds
    (`0.6` -> 600ms), and WAAPI / React Native milliseconds (`600` -> 600ms).
    """
    val = raw_val.strip()
    # Explicit string unit: "600ms", "0.6s"
    if (val.startswith("'") and val.endswith("'")) or (val.startswith('"') and val.endswith('"')):
        return parse_css_time_ms(val[1:-1])

    m_num = re.fullmatch(r"(\d+(?:\.\d+)?|\.\d+)", val)
    if not m_num:
        return None
    num = float(m_num.group(1))
    if math.isclose(num, 0.0, abs_tol=1e-9):
        return 0.0

    local_before = full_text[max(0, match_start - 160) : match_start]
    is_ms_api = (
        platform == "rn"
        or bool(
            re.search(
                r"(?:\.animate\s*\(|\bwithTiming\s*\(|\bAnimated\.timing\s*\(|\bAnimated\.decay\s*\()",
                local_before,
            )
        )
    )
    if is_ms_api:
        return num

    # Framer Motion / Motion / GSAP / CSS-in-JS seconds heuristic:
    # Real UI transition durations in seconds sit in (0, 10]; in ms they are >= 16.
    if num <= 10.0:
        return num * 1000.0
    return num


def check_js_ts_code(
    code_text: str,
    audit: FileAudit,
    file_vars: dict[str, str],
    project_vars: dict[str, str],
) -> None:
    """Run motion checks on JS/TS/JSX/TSX/script code (Web, React, Motion, RN)."""
    if not code_text.strip():
        return

    # 1. Capability / Guardrail presence signals
    if re.search(
        r"(?:prefers-reduced-motion|\bMotionConfig\b|\buseReducedMotion\b|"
        r"\bisReduceMotionEnabled\b|\bReduceMotion\b|reduceMotionChanged)",
        code_text,
    ):
        audit.has_reduced_motion = True

    if re.search(
        r"(?:\(\s*(?:any-)?pointer\s*:\s*fine\s*\)|\(\s*(?:any-)?hover\s*:\s*hover\s*\)|"
        r"matchMedia\s*\([^)]*(?:pointer\s*:\s*fine|hover\s*:\s*hover)|"
        r"pointerType\s*===?\s*['\"]mouse['\"]|pointerType\s*!==?\s*['\"]touch['\"])",
        code_text,
        re.IGNORECASE,
    ):
        audit.has_pointer_guard = True

    if re.search(r"\b(?:useFinePointer|isFinePointer|hasFinePointer|supportsFinePointer|canHover)\b", code_text):
        audit.has_pointer_helper_ref = True

    if re.search(
        r"(?:document(?:\.documentElement)?\.dir\b|getComputedStyle\([^)]*\)\.direction|"
        r"\bI18nManager\.isRTL\b|\bI18nManager\b|\bisRtl\b|\bisRTL\b|"
        r"""\b(?:dir|direction)\s*===?\s*['"]rtl['"]|"""
        r"""dir\s*=\s*['"]rtl['"]|\[dir=['"]?rtl['"]?\])""",
        code_text,
    ):
        audit.has_rtl_awareness = True

    if re.search(r"(?:tabular-nums|fontVariant\s*:\s*\[\s*['\"]tabular-nums['\"]\s*\]|['\"]tnum['\"]|monospacedDigit)", code_text):
        audit.has_tabular_nums = True

    # 2. Motion presence detection
    for m in re.finditer(
        r"(?:\.animate\s*\(|\bstartViewTransition\s*\(|\brequestAnimationFrame\s*\(|"
        r"<motion\.[A-Za-z]+|\bmotion\.[a-z]+\b|\bAnimatePresence\b|\buseSpring\s*\(|"
        r"\bwithSpring\s*\(|\bwithTiming\s*\(|\bAnimated\.(?:timing|spring)\s*\(|"
        r"\bLinearTransition\b|\bLayout\.springify\b)",
        code_text,
    ):
        _record_motion(audit, line_number_at(code_text, m.start()))
        break

    # 3. Pointer-tracking hover effects (Web / PWA only)
    if audit.platform in ("web", "pwa"):
        for m in re.finditer(
            r"\b(?:mousemove|pointermove|onMouseMove|onPointerMove)\b",
            code_text,
        ):
            _record_pointer_effect(
                audit,
                line_number_at(code_text, m.start()),
                m.group(0),
                is_js_listener=True,
            )

        # Also catch magnetic / spotlight JS components or DOM queries (ignore pure token numeric keys like `magneticMax: 6`)
        for m in re.finditer(
            r"\b(?:magneticButton|magneticCta|useMagnetic|initMagnetic|setupMagnetic|"
            r"mouseSpotlight|spotlightCard|useSpotlight|initSpotlight|setupSpotlight)\b",
            code_text,
            re.IGNORECASE,
        ):
            _record_pointer_effect(
                audit,
                line_number_at(code_text, m.start()),
                m.group(0),
                is_js_listener=True,
            )

    # 4. Directional horizontal slide detection
    for m in re.finditer(
        r"\b(?:slideInRight|slideInLeft|slideOutRight|slideOutLeft|slideNext|slidePrev|"
        r"SlideInRight|SlideInLeft|SlideOutRight|SlideOutLeft|slide-next|slide-prev|"
        r"slide-in-right|slide-in-left)\b",
        code_text,
    ):
        _record_directional_slide(audit, line_number_at(code_text, m.start()), m.group(0))

    for m in re.finditer(r"\btranslateX\s*\(", code_text):
        line = line_number_at(code_text, m.start())
        ctx = line_slice_context(code_text, line, before=3, after=2)
        if re.search(r"\b(?:slide|step|wizard|carousel|direction|next|prev|forward|back)\b", ctx, re.IGNORECASE):
            _record_directional_slide(audit, line, "directional translateX")

    # 5. Animated numeric counter detection
    for m in re.finditer(
        r"\b(?:RollingNumber|NumberCounter|AnimatedCounter|AnimatedNumber|CountUp|"
        r"rollingNumber|numberCounter|animatedCounter|animateCount|animateCounter|countUp|"
        r"RollingDigit|rollingDigit|DigitReel|digitReel)\b",
        code_text,
    ):
        _record_animated_counter(audit, line_number_at(code_text, m.start()), m.group(0))

    # 6. Linear easing in Framer Motion / WAAPI / JS / React Native
    # a) ease: "linear" / easing: "linear" / ease: ['linear']
    for m in re.finditer(
        r"""(?<![A-Za-z0-9_$-])(?:ease|easing)\s*:\s*(?:\[\s*)?['"]linear['"]""",
        code_text,
    ):
        line = line_number_at(code_text, m.start())
        ctx = line_slice_context(code_text, line, before=3, after=2)
        _record_motion(audit, line)
        if not CONTINUOUS_MOTION_RE.search(ctx):
            audit.findings.append(
                Finding(
                    rule_id="motion-linear-ui",
                    category="Easing & Physics",
                    severity="ERROR",
                    file=audit.path,
                    line=line,
                    message="Interactive JS/Motion animation uses robotic `linear` easing.",
                    evidence=m.group(0).strip(),
                    suggestion="Use spring physics (`stiffness: 500, damping: 35`) or an ease-out curve (`[0.22, 1, 0.36, 1]`).",
                )
            )

    # b) React Native Easing.linear
    for m in re.finditer(r"\bEasing\.linear\b", code_text):
        line = line_number_at(code_text, m.start())
        ctx = line_slice_context(code_text, line, before=3, after=2)
        _record_motion(audit, line)
        if not CONTINUOUS_MOTION_RE.search(ctx):
            audit.findings.append(
                Finding(
                    rule_id="motion-linear-ui",
                    category="Easing & Physics",
                    severity="ERROR",
                    file=audit.path,
                    line=line,
                    message="React Native animation uses `Easing.linear` for interactive UI.",
                    evidence="Easing.linear",
                    suggestion="Use `withSpring` (`snappy`/`gentle`) or `Easing.bezier(0.22, 1, 0.36, 1)`.",
                )
            )

    # 7. Duration budget in JS / Framer Motion / WAAPI / React Native
    for m in re.finditer(
        r"""(?<![A-Za-z0-9_$-])duration\s*:\s*(['"][^'"]+['"]|\d+(?:\.\d+)?|\.\d+)(?![A-Za-z0-9_])""",
        code_text,
    ):
        line = line_number_at(code_text, m.start())
        ctx = line_slice_context(code_text, line, before=3, after=2)
        if CONTINUOUS_MOTION_RE.search(ctx) or NON_UI_TIMER_RE.search(ctx):
            continue
        ms = _parse_js_duration_ms(m.group(1), code_text, m.start(), audit.platform)
        if ms is None:
            continue
        if ms > 0:
            _record_motion(audit, line)
        _record_duration(audit, ms, line, m.group(0).strip())

    # 8. Inline JS style string transitions: `transition: 'all 600ms linear'` or `el.style.transition = '...'`
    for m in re.finditer(
        r"""(?<![A-Za-z0-9_$-])(?:style\.)?transition\s*(?::|=)\s*['"]([^'"]+)['"]""",
        code_text,
    ):
        line = line_number_at(code_text, m.start())
        ctx = line_slice_context(code_text, line, before=2, after=1)
        _check_css_transition_value(m.group(1), line, ctx, audit, file_vars, project_vars)

    for m in re.finditer(
        r"""(?<![A-Za-z0-9_$-])transitionProperty\s*:\s*['"]([^'"]+)['"]""",
        code_text,
    ):
        raw_val = m.group(1).strip()
        line = line_number_at(code_text, m.start())
        for item in _split_top_level_comma(raw_val):
            prop = item.strip().lower()
            if prop == "all":
                _record_motion(audit, line)
                audit.findings.append(
                    Finding(
                        rule_id="motion-layout-thrash",
                        category="Compositor Performance",
                        severity="WARN",
                        file=audit.path,
                        line=line,
                        message="Avoid `transitionProperty: 'all'` — it risks layout/paint thrashing.",
                        evidence=m.group(0).strip(),
                        suggestion="Specify compositor-only properties (`transform`, `opacity`, `clip-path`).",
                    )
                )
            elif prop in LAYOUT_THRASH_CSS_PROPS:
                _record_motion(audit, line)
                audit.findings.append(
                    Finding(
                        rule_id="motion-layout-thrash",
                        category="Compositor Performance",
                        severity="ERROR",
                        file=audit.path,
                        line=line,
                        message=f"Transitioning layout-triggering property `{prop}` causes main-thread reflow.",
                        evidence=m.group(0).strip(),
                        suggestion="Use compositor-only `transform`, `opacity`, or `clip-path`.",
                    )
                )

    # 9. WAAPI `.animate([ { left: ..., width: ... } ], ...)` layout-thrash check
    for m in re.finditer(r"\.animate\s*\(\s*\[([\s\S]*?)\]", code_text):
        kf_array = m.group(1)
        arr_start = m.start(1)
        flagged: set[str] = set()
        for pm in re.finditer(r"(?<![A-Za-z0-9_$-])([A-Za-z]+)\s*:", kf_array):
            prop = pm.group(1)
            if prop in LAYOUT_THRASH_JS_PROPS and prop not in flagged:
                flagged.add(prop)
                line = line_number_at(code_text, arr_start + pm.start())
                audit.findings.append(
                    Finding(
                        rule_id="motion-layout-thrash",
                        category="Compositor Performance",
                        severity="ERROR",
                        file=audit.path,
                        line=line,
                        message=f"WAAPI `.animate()` mutates layout-triggering property `{prop}`.",
                        evidence=f".animate([{{ {prop}: ... }}])",
                        suggestion="Animate compositor-only `transform`, `opacity`, or `clipPath` (or use FLIP).",
                    )
                )

    # 10. Tagged CSS-in-JS template literals (`css`...``, `styled.div`...``, `createGlobalStyle`...``)
    for m in re.finditer(
        r"(?:\bcss|\bcreateGlobalStyle|\bstyled(?:\.[A-Za-z0-9_]+|\([^)]+\)))\s*`([\s\S]*?)`",
        code_text,
    ):
        tpl = m.group(1)
        if ":" in tpl:
            audit.has_embedded_styles = True
            check_css_block(
                tpl,
                audit,
                file_vars,
                project_vars,
                is_inline_attr=False,
                base_line=line_number_at(code_text, m.start(1)),
            )


# ---------------------------------------------------------------------------
# Flutter (Dart) Checks
# ---------------------------------------------------------------------------


def check_flutter_dart(dart_text: str, audit: FileAudit) -> None:
    """Run motion checks on Flutter Dart source files."""
    if not dart_text.strip():
        return

    # 1. Capability / Guardrail signals
    if re.search(
        r"(?:\bdisableAnimationsOf\b|\bdisableAnimations\b|\baccessibleNavigationOf\b)",
        dart_text,
    ):
        audit.has_reduced_motion = True

    if re.search(r"(?:\bDirectionality\b|\bTextDirection\.rtl\b|\bisRtl\b|\bisRTL\b)", dart_text):
        audit.has_rtl_awareness = True

    if re.search(
        r"""(?:\btabularFigures\b|FontFeature\s*\(\s*['"]tnum['"]\s*\)|tabular-nums|monospacedDigit)""",
        dart_text,
    ):
        audit.has_tabular_nums = True

    # 2. Motion presence detection
    for m in re.finditer(
        r"\b(?:AnimationController|AnimatedContainer|AnimatedScale|AnimatedOpacity|"
        r"AnimatedAlign|AnimatedPositioned|AnimatedSwitcher|AnimatedList|AnimatedIcon|"
        r"AnimatedBuilder|AnimatedDefaultTextStyle|SlideTransition|ScaleTransition|"
        r"FadeTransition|RotationTransition|TweenAnimationBuilder|SpringSimulation|Hero)\b",
        dart_text,
    ):
        _record_motion(audit, line_number_at(dart_text, m.start()))
        break

    # 3. Directional slide detection
    for m in re.finditer(
        r"\b(?:SlideTransition|slideInRight|slideInLeft|slideOutRight|slideOutLeft|slideNext|slidePrev)\b",
        dart_text,
    ):
        _record_directional_slide(audit, line_number_at(dart_text, m.start()), m.group(0))

    # 4. Animated numeric counter detection
    for m in re.finditer(
        r"\b(?:RollingNumber|NumberCounter|AnimatedCounter|AnimatedNumber|CountUp|"
        r"rollingNumber|numberCounter|animatedCounter|animateCount|countUp|RollingDigit)\b",
        dart_text,
    ):
        _record_animated_counter(audit, line_number_at(dart_text, m.start()), m.group(0))

    # 5. Linear easing (`Curves.linear`)
    for m in re.finditer(r"\bCurves\.linear\b", dart_text):
        line = line_number_at(dart_text, m.start())
        ctx = line_slice_context(dart_text, line, before=3, after=2)
        _record_motion(audit, line)
        if not CONTINUOUS_MOTION_RE.search(ctx):
            audit.findings.append(
                Finding(
                    rule_id="motion-linear-ui",
                    category="Easing & Physics",
                    severity="ERROR",
                    file=audit.path,
                    line=line,
                    message="Flutter animation uses robotic `Curves.linear` for interactive UI.",
                    evidence="Curves.linear",
                    suggestion="Use `Curves.easeOutCubic`, `Cubic(0.22, 1, 0.36, 1)`, or `SpringSimulation`.",
                )
            )

    # 6. Flutter `Duration(...)` budget
    for m in re.finditer(r"\bDuration\s*\(([^)]+)\)", dart_text):
        args_str = m.group(1)
        line = line_number_at(dart_text, m.start())
        ctx = line_slice_context(dart_text, line, before=3, after=2)
        if CONTINUOUS_MOTION_RE.search(ctx) or NON_UI_TIMER_RE.search(ctx):
            continue

        total_ms = 0.0
        matched_any = False

        m_sec = re.search(r"\bseconds\s*:\s*(\d+)", args_str)
        if m_sec:
            total_ms += float(m_sec.group(1)) * 1000.0
            matched_any = True

        m_ms = re.search(r"\bmilliseconds\s*:\s*(\d+)", args_str)
        if m_ms:
            total_ms += float(m_ms.group(1))
            matched_any = True

        m_us = re.search(r"\bmicroseconds\s*:\s*(\d+)", args_str)
        if m_us:
            total_ms += float(m_us.group(1)) / 1000.0
            matched_any = True

        if not matched_any:
            continue
        if total_ms > 0:
            _record_motion(audit, line)
        _record_duration(audit, total_ms, line, f"Duration({args_str.strip()})", platform_hint="flutter")


# ---------------------------------------------------------------------------
# Single-File & Cross-File Audit Orchestration
# ---------------------------------------------------------------------------


def audit_single_file(
    fpath: Path,
    rel_path: str,
    forced_platform: str,
    project_vars: dict[str, str],
    has_project_manifest: bool,
) -> FileAudit:
    """Audit a single supported UI file."""
    raw_text = fpath.read_text(encoding="utf-8", errors="replace")
    platform = detect_file_platform(fpath, raw_text, forced_platform, has_project_manifest)
    audit = FileAudit(path=rel_path, platform=platform)

    ignored_lines = compute_ignored_lines(raw_text)
    audit.ignored_lines = len(ignored_lines)
    masked_text = mask_ignored_lines(raw_text, ignored_lines)
    ext = fpath.suffix.lower()

    file_vars: dict[str, str] = {}

    if ext in {".css", ".scss"}:
        audit.has_embedded_styles = True
        clean_css = strip_comments_preserve_lines(
            masked_text,
            allow_line_comments=(ext == ".scss"),
            allow_html_comments=False,
        )
        file_vars = extract_css_vars(clean_css)
        check_css_block(clean_css, audit, file_vars, project_vars)

    elif ext in {".html", ".vue", ".svelte"}:
        markup_raw, styles_raw, scripts_raw = split_tag_sections(masked_text)
        clean_markup = strip_comments_preserve_lines(
            markup_raw, allow_line_comments=False, allow_html_comments=True
        )
        clean_styles = strip_comments_preserve_lines(
            styles_raw, allow_line_comments=(ext != ".html"), allow_html_comments=False
        )
        clean_scripts = strip_comments_preserve_lines(
            scripts_raw, allow_line_comments=True, allow_html_comments=False
        )

        if clean_styles.strip():
            audit.has_embedded_styles = True
            file_vars = extract_css_vars(clean_styles)
            check_css_block(clean_styles, audit, file_vars, project_vars)

        # Inline `style="..."` attributes in HTML/Vue/Svelte markup
        for sm in re.finditer(
            r"""(?<![A-Za-z0-9_-])style\s*=\s*(?:"([^"]*)"|'([^']*)')""",
            clean_markup,
            re.IGNORECASE,
        ):
            style_val = sm.group(1) if sm.group(1) is not None else sm.group(2)
            if style_val and style_val.strip():
                check_css_block(
                    style_val,
                    audit,
                    file_vars,
                    project_vars,
                    is_inline_attr=True,
                    base_line=line_number_at(clean_markup, sm.start()),
                )

        # Markup signals (dir="rtl", inline onmousemove, counter/magnetic/spotlight classes)
        if re.search(r"""\bdir\s*=\s*['"]rtl['"]""", clean_markup, re.IGNORECASE):
            audit.has_rtl_awareness = True
        for pm in re.finditer(r"\bon(?:mousemove|pointermove)\s*=", clean_markup, re.IGNORECASE):
            _record_pointer_effect(
                audit,
                line_number_at(clean_markup, pm.start()),
                pm.group(0).rstrip("="),
                is_js_listener=True,
            )

        tw_groups = extract_tailwind_class_groups(clean_markup, ext)
        if ext != ".html" and clean_scripts.strip():
            tw_groups.extend(extract_tailwind_class_groups(clean_scripts, ext))
        check_tailwind_groups(tw_groups, masked_text, audit, file_vars, project_vars)

        if clean_scripts.strip():
            check_js_ts_code(clean_scripts, audit, file_vars, project_vars)

    elif ext == ".dart":
        clean_dart = strip_comments_preserve_lines(
            masked_text, allow_line_comments=True, allow_html_comments=False
        )
        check_flutter_dart(clean_dart, audit)

    else:
        # .tsx, .jsx, .ts, .js
        clean_js = strip_comments_preserve_lines(
            masked_text, allow_line_comments=True, allow_html_comments=False
        )
        check_js_ts_code(clean_js, audit, file_vars, project_vars)

        if platform != "rn":
            tw_groups = extract_tailwind_class_groups(clean_js, ext)
            check_tailwind_groups(tw_groups, clean_js, audit, file_vars, project_vars)

    return audit


def finalize_cross_file_checks(audits: list[FileAudit]) -> None:
    """
    Evaluate file- and project-scoped guardrails:
      - motion-reduced-motion
      - motion-pointer-guard
      - motion-rtl-slide
      - motion-tabular-counter
    """
    # Group coverage by platform family so e.g. web CSS does not falsely cover Flutter Dart
    family_reduced_motion: dict[str, bool] = {}
    family_pointer_guard: dict[str, bool] = {}
    family_rtl_awareness: dict[str, bool] = {}
    family_css_tabular_nums: dict[str, bool] = {}

    for a in audits:
        fam = platform_family(a.platform)
        if a.has_reduced_motion:
            family_reduced_motion[fam] = True
        if a.has_pointer_guard:
            family_pointer_guard[fam] = True
        if a.has_rtl_awareness:
            family_rtl_awareness[fam] = True
        if a.has_tabular_nums and a.has_embedded_styles:
            family_css_tabular_nums[fam] = True

    for audit in audits:
        fam = platform_family(audit.platform)

        # Rule 4: motion-reduced-motion
        if audit.has_motion and not (audit.has_reduced_motion or family_reduced_motion.get(fam, False)):
            if audit.platform == "flutter":
                hint = "Check `MediaQuery.disableAnimationsOf(context)` and skip or snap motion when true."
            elif audit.platform == "rn":
                hint = "Check `useReducedMotion()` (Reanimated) or `AccessibilityInfo.isReduceMotionEnabled()`."
            else:
                hint = "Add `@media (prefers-reduced-motion: reduce)`, Tailwind `motion-reduce:`, or `<MotionConfig reducedMotion=\"user\">` / `useReducedMotion()`."
            audit.findings.append(
                Finding(
                    rule_id="motion-reduced-motion",
                    category="Reduced-Motion Accessibility",
                    severity="ERROR",
                    file=audit.path,
                    line=audit.first_motion_line,
                    message="Animations/transitions defined without reduced-motion accessibility support.",
                    evidence=f"platform={audit.platform}",
                    suggestion=hint,
                )
            )

        # Rule 5: motion-pointer-guard (Web / PWA)
        if audit.platform in ("web", "pwa") and audit.has_pointer_effect:
            has_guard = audit.has_pointer_guard
            if not has_guard:
                if audit.has_js_pointer_listener:
                    # Allow project-wide guard only if file references a shared fine-pointer helper
                    has_guard = audit.has_pointer_helper_ref and family_pointer_guard.get(fam, False)
                else:
                    # Pure CSS class usage can inherit project stylesheet @media (pointer: fine)
                    has_guard = family_pointer_guard.get(fam, False)
            if not has_guard:
                audit.findings.append(
                    Finding(
                        rule_id="motion-pointer-guard",
                        category="Fine-Pointer Ergonomics",
                        severity="WARN",
                        file=audit.path,
                        line=audit.first_pointer_line,
                        message="Pointer-tracking hover effect detected without a fine-pointer guard (breaks or misfires on touch/mobile PWA).",
                        evidence=audit.pointer_evidence or "pointer-tracking effect",
                        suggestion="Gate effect with `@media (hover: hover) and (pointer: fine)`, `window.matchMedia('(pointer: fine)')`, or `event.pointerType === 'mouse'`.",
                    )
                )

        # Rule 6: motion-rtl-slide
        if audit.has_directional_slide and not (
            audit.has_rtl_awareness or family_rtl_awareness.get(fam, False)
        ):
            if audit.platform == "flutter":
                hint = "Read `Directionality.of(context) == TextDirection.rtl` and invert horizontal slide offset sign."
            elif audit.platform == "rn":
                hint = "Read `I18nManager.isRTL` and flip horizontal slide direction for RTL locales."
            else:
                hint = "Support RTL reversal via `[dir=\"rtl\"]` CSS overrides or `document.dir === 'rtl'` direction multiplier."
            audit.findings.append(
                Finding(
                    rule_id="motion-rtl-slide",
                    category="RTL Spatial Continuity",
                    severity="WARN",
                    file=audit.path,
                    line=audit.first_slide_line,
                    message="Directional horizontal slide transition detected without RTL reversal awareness.",
                    evidence=audit.slide_evidence or "directional slide",
                    suggestion=hint,
                )
            )

        # Rule 7: motion-tabular-counter
        if audit.has_animated_counter:
            has_tabular = audit.has_tabular_nums or (
                not audit.has_embedded_styles and family_css_tabular_nums.get(fam, False)
            )
            if not has_tabular:
                if audit.platform == "flutter":
                    hint = "Apply `fontFeatures: const [FontFeature.tabularFigures()]` on rolling/animated numeric text."
                elif audit.platform == "rn":
                    hint = "Apply `fontVariant: ['tabular-nums']` on animated numeric text styles."
                else:
                    hint = "Apply `font-variant-numeric: tabular-nums` (or Tailwind `tabular-nums`) to prevent horizontal digit jitter."
                audit.findings.append(
                    Finding(
                        rule_id="motion-tabular-counter",
                        category="Tabular Counter Stability",
                        severity="WARN",
                        file=audit.path,
                        line=audit.first_counter_line,
                        message="Animated numeric counter detected without `tabular-nums` / `tabularFigures` alignment.",
                        evidence=audit.counter_evidence or "animated counter",
                        suggestion=hint,
                    )
                )

    rule_order = {rid: idx for idx, (rid, _) in enumerate(RULE_CATEGORIES)}
    for audit in audits:
        audit.findings.sort(key=lambda f: (rule_order.get(f.rule_id, 99), f.line, f.severity))


# ---------------------------------------------------------------------------
# Scoring & Reporting
# ---------------------------------------------------------------------------


def compute_score(audits: list[FileAudit]) -> tuple[int, dict[str, int]]:
    """Compute deterministic 0-100 composite Motion Craft Score and per-rule deductions."""
    all_findings = [f for a in audits for f in a.findings]

    d_linear = min(
        16,
        8 * sum(1 for f in all_findings if f.rule_id == "motion-linear-ui" and f.severity == "ERROR")
        + 4 * sum(1 for f in all_findings if f.rule_id == "motion-linear-ui" and f.severity == "WARN"),
    )
    d_duration = min(
        20,
        8 * sum(1 for f in all_findings if f.rule_id == "motion-duration-budget" and f.severity == "ERROR")
        + 4 * sum(1 for f in all_findings if f.rule_id == "motion-duration-budget" and f.severity == "WARN"),
    )
    d_layout = min(
        24,
        10 * sum(1 for f in all_findings if f.rule_id == "motion-layout-thrash" and f.severity == "ERROR")
        + 6 * sum(1 for f in all_findings if f.rule_id == "motion-layout-thrash" and f.severity == "WARN"),
    )
    d_reduced = min(
        16,
        16 * sum(1 for f in all_findings if f.rule_id == "motion-reduced-motion"),
    )
    d_pointer = min(
        8,
        8 * sum(1 for f in all_findings if f.rule_id == "motion-pointer-guard"),
    )
    d_rtl = min(
        8,
        8 * sum(1 for f in all_findings if f.rule_id == "motion-rtl-slide"),
    )
    d_tabular = min(
        8,
        8 * sum(1 for f in all_findings if f.rule_id == "motion-tabular-counter"),
    )

    deductions = {
        "motion-linear-ui": d_linear,
        "motion-duration-budget": d_duration,
        "motion-layout-thrash": d_layout,
        "motion-reduced-motion": d_reduced,
        "motion-pointer-guard": d_pointer,
        "motion-rtl-slide": d_rtl,
        "motion-tabular-counter": d_tabular,
    }
    score = max(0, min(100, 100 - sum(deductions.values())))
    return score, deductions


def score_grade(score: int) -> str:
    if score >= 90:
        return "A (Crafted)"
    if score >= TARGET_SCORE:
        return "B+ (Shippable)"
    if score >= 75:
        return "B (Minor Drift)"
    if score >= 60:
        return "C (Needs Motion Polish)"
    if score >= 45:
        return "D (Sluggish / Cheap)"
    return "F (Major Violations)"


def build_rule_summary(
    audits: list[FileAudit], deductions: dict[str, int]
) -> list[dict[str, object]]:
    all_findings = [f for a in audits for f in a.findings]
    rows: list[dict[str, object]] = []
    for rid, cat in RULE_CATEGORIES:
        rf = [f for f in all_findings if f.rule_id == rid]
        errs = sum(1 for f in rf if f.severity == "ERROR")
        warns = sum(1 for f in rf if f.severity == "WARN")
        infos = sum(1 for f in rf if f.severity == "INFO")
        if errs > 0:
            status = "FAIL"
        elif warns > 0:
            status = "WARN"
        elif infos > 0:
            status = "INFO"
        else:
            status = "PASS"
        rows.append(
            {
                "rule_id": rid,
                "category": cat,
                "status": status,
                "errors": errs,
                "warnings": warns,
                "infos": infos,
                "deduction": deductions[rid],
            }
        )
    return rows


def render_json_report(
    target_str: str,
    platform_arg: str,
    strict: bool,
    audits: list[FileAudit],
    score: int,
    deductions: dict[str, int],
) -> str:
    all_findings = [f for a in audits for f in a.findings]
    errors = sum(1 for f in all_findings if f.severity == "ERROR")
    warnings = sum(1 for f in all_findings if f.severity == "WARN")
    infos = sum(1 for f in all_findings if f.severity == "INFO")
    passed = errors == 0 and (not strict or warnings == 0)

    payload = {
        "version": VERSION,
        "target": target_str,
        "platform_arg": platform_arg,
        "platforms_detected": sorted({a.platform for a in audits}),
        "strict": strict,
        "files_scanned": len(audits),
        "score": score,
        "target_score": TARGET_SCORE,
        "grade": score_grade(score),
        "score_formula": SCORE_FORMULA_DOC,
        "deductions": deductions,
        "summary": {
            "passed": passed,
            "errors": errors,
            "warnings": warnings,
            "infos": infos,
            "total_findings": len(all_findings),
        },
        "checks": build_rule_summary(audits, deductions),
        "files": [
            {
                "path": a.path,
                "platform": a.platform,
                "has_motion": a.has_motion,
                "durations_checked": a.durations_checked,
                "max_duration_ms": round(a.max_duration_ms, 2),
                "has_reduced_motion": a.has_reduced_motion,
                "has_pointer_effect": a.has_pointer_effect,
                "has_pointer_guard": a.has_pointer_guard,
                "has_directional_slide": a.has_directional_slide,
                "has_rtl_awareness": a.has_rtl_awareness,
                "has_animated_counter": a.has_animated_counter,
                "has_tabular_nums": a.has_tabular_nums,
                "ignored_lines": a.ignored_lines,
            }
            for a in audits
        ],
        "findings": [asdict(f) for f in all_findings],
    }
    return json.dumps(payload, indent=2)


def render_markdown_report(
    target_str: str,
    platform_arg: str,
    strict: bool,
    audits: list[FileAudit],
    score: int,
    deductions: dict[str, int],
) -> str:
    all_findings = [f for a in audits for f in a.findings]
    errors = sum(1 for f in all_findings if f.severity == "ERROR")
    warnings = sum(1 for f in all_findings if f.severity == "WARN")
    infos = sum(1 for f in all_findings if f.severity == "INFO")
    platforms = ", ".join(sorted({a.platform for a in audits})) or platform_arg
    rows = build_rule_summary(audits, deductions)

    lines: list[str] = []
    lines.append("# UI Motion Craft Audit Report")
    lines.append("")
    lines.append(f"- **Target:** `{target_str}`")
    lines.append(f"- **Platform(s):** `{platforms}` (arg: `{platform_arg}`)")
    lines.append(f"- **Files Scanned:** {len(audits)}")
    lines.append(
        f"- **Motion Craft Score:** **{score} / 100** (target >= {TARGET_SCORE}) — {score_grade(score)}"
    )
    lines.append(
        f"- **Totals:** {errors} error(s), {warnings} warning(s), {infos} info(s)"
        + (" (`--strict` enabled)" if strict else "")
    )
    lines.append("")

    if not audits:
        lines.append("_No supported UI files found under target._")
        return "\n".join(lines)

    lines.append("## Rule Summary")
    lines.append("")
    lines.append("| Rule | Category | Status | Errors | Warnings | Info | Deduction |")
    lines.append("| :--- | :--- | :---: | :---: | :---: | :---: | :---: |")
    for r in rows:
        lines.append(
            f"| `{r['rule_id']}` | {r['category']} | **{r['status']}** | {r['errors']} | {r['warnings']} | {r['infos']} | -{r['deduction']} |"
        )
    lines.append("")

    lines.append("## Per-File Metrics")
    lines.append("")
    lines.append(
        "| File | Platform | Motion | Max Duration | Reduced Motion | Pointer Guard | RTL | Tabular Nums |"
    )
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")
    for a in audits:
        motion_str = "yes" if a.has_motion else "no"
        dur_str = format_ms(a.max_duration_ms) if a.durations_checked > 0 else "n/a"
        rm_str = "yes" if a.has_reduced_motion else ("missing" if a.has_motion else "n/a")
        pg_str = "yes" if a.has_pointer_guard else ("missing" if a.has_pointer_effect else "n/a")
        rtl_str = "yes" if a.has_rtl_awareness else ("missing" if a.has_directional_slide else "n/a")
        tab_str = "yes" if a.has_tabular_nums else ("missing" if a.has_animated_counter else "n/a")
        lines.append(
            f"| `{a.path}` | `{a.platform}` | {motion_str} | {dur_str} | {rm_str} | {pg_str} | {rtl_str} | {tab_str} |"
        )
    lines.append("")

    lines.append("## Findings")
    lines.append("")
    if all_findings:
        lines.append("| Location | Severity | Rule | Details & Fix |")
        lines.append("| :--- | :---: | :--- | :--- |")
        for f in all_findings:
            loc = f"`{f.file}:{f.line}`"
            detail = f.message
            if f.evidence:
                detail += f" (`{f.evidence}`)"
            if f.suggestion:
                detail += f" _Fix: {f.suggestion}_"
            detail = detail.replace("|", "\\|").replace("\n", " ")
            lines.append(f"| {loc} | **{f.severity}** | `{f.rule_id}` | {detail} |")
        lines.append("")
    else:
        lines.append("All automated UI Motion Craft guardrails passed cleanly.")
        lines.append("")

    lines.append("## Score Formula")
    lines.append("")
    lines.append(SCORE_FORMULA_DOC)
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    epilog = (
        "Escape hatch (motion-ignore):\n"
        "  Exclude intentional 'Without / Cheap' demo snippets or exceptions with:\n"
        "    - Inline:     transition: all 650ms linear; /* motion-ignore */   or   // motion-ignore\n"
        "    - Next/Block: standalone /* motion-ignore */ or // motion-ignore above a line or `{ ... }` block\n"
        "    - Range:      /* motion-ignore-start */ ... /* motion-ignore-end */\n"
        "                  // motion-ignore-start    ... // motion-ignore-end\n"
        "                  <!-- motion-ignore-start --> ... <!-- motion-ignore-end -->\n\n"
        "Rules:\n"
        "  motion-linear-ui        Detect linear easing on interactive UI (skips infinite/spin/marquee/shimmer/progress)\n"
        "  motion-duration-budget  PASS <= 300ms | WARN 301-500ms | ERROR > 500ms (skips undo/toast/timeout/infinite)\n"
        "  motion-layout-thrash    WARN on transition: all / transition-all; ERROR on layout props in transition/@keyframes\n"
        "  motion-reduced-motion   ERROR when animations lack reduced-motion support\n"
        "  motion-pointer-guard    WARN when Web/React pointer hover effects lack fine-pointer guards\n"
        "  motion-rtl-slide        WARN when directional horizontal slides lack RTL reversal awareness\n"
        "  motion-tabular-counter  WARN when animated numeric counters lack tabular-nums / tabularFigures\n\n"
        "Exit codes:\n"
        "  0  No errors (and no warnings when --strict is set)\n"
        "  1  Errors found (or warnings found when --strict is set)\n"
        "  2  Invalid CLI arguments or missing/unreadable target path\n"
    )
    parser = argparse.ArgumentParser(
        prog="audit_motion.py",
        description="Audit Web, PWA, React/Tailwind, Flutter, and React Native files for UI Motion Craft compliance.",
        epilog=epilog,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "target",
        help="Path to a single UI file or directory to scan recursively.",
    )
    parser.add_argument(
        "--platform",
        choices=("auto", "web", "pwa", "flutter", "rn"),
        default="auto",
        help="Target platform ruleset (default: auto).",
    )
    parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="Output format: markdown (default) or json.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat warnings as failures (exit code 1 if any ERROR or WARN exists).",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {VERSION}",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    target = Path(args.target)
    if not target.exists():
        print(f"Error: target path does not exist: {args.target}", file=sys.stderr)
        return 2
    if not (target.is_file() or target.is_dir()):
        print(f"Error: target path is neither a file nor directory: {args.target}", file=sys.stderr)
        return 2

    files = collect_files(target)
    base_dir = target.parent if target.is_file() else target

    # Pre-scan CSS custom properties & PWA manifest presence across target
    project_vars: dict[str, str] = {}
    if target.is_dir():
        has_project_manifest = (
            (target / "manifest.json").exists()
            or (target / "manifest.webmanifest").exists()
            or (target / "public" / "manifest.json").exists()
        )
    else:
        has_project_manifest = (
            (target.parent / "manifest.json").exists()
            or (target.parent / "manifest.webmanifest").exists()
        )

    for fpath in files:
        if fpath.suffix.lower() in {".css", ".scss", ".html", ".vue", ".svelte"}:
            try:
                raw = fpath.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            masked = mask_ignored_lines(raw, compute_ignored_lines(raw))
            if fpath.suffix.lower() in {".html", ".vue", ".svelte"}:
                _, styles_only, _ = split_tag_sections(masked)
                css_buf = strip_comments_preserve_lines(
                    styles_only, allow_line_comments=(fpath.suffix.lower() != ".html")
                )
            else:
                css_buf = strip_comments_preserve_lines(
                    masked, allow_line_comments=(fpath.suffix.lower() == ".scss")
                )
            for k, v in extract_css_vars(css_buf).items():
                if k not in project_vars:
                    project_vars[k] = v

    audits: list[FileAudit] = []
    for fpath in files:
        try:
            rel = str(fpath.relative_to(base_dir)) if target.is_dir() else str(fpath)
        except ValueError:
            rel = str(fpath)
        try:
            audit = audit_single_file(
                fpath, rel, args.platform, project_vars, has_project_manifest
            )
            audits.append(audit)
        except OSError as exc:
            print(f"Error reading {fpath}: {exc}", file=sys.stderr)
            return 2

    finalize_cross_file_checks(audits)
    score, deductions = compute_score(audits)

    if args.format == "json":
        print(
            render_json_report(
                args.target, args.platform, args.strict, audits, score, deductions
            )
        )
    else:
        print(
            render_markdown_report(
                args.target, args.platform, args.strict, audits, score, deductions
            )
        )

    all_findings = [f for a in audits for f in a.findings]
    has_errors = any(f.severity == "ERROR" for f in all_findings)
    has_warnings = any(f.severity == "WARN" for f in all_findings)

    if has_errors or (args.strict and has_warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
