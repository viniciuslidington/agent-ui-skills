#!/usr/bin/env python3
"""
UI/UX Polish Automated Token & Guardrail Auditor.

Zero-dependency Python 3 CLI that audits Web, PWA, React/Tailwind, Flutter,
and React Native UI source files against the 6-Pass UI/UX Polish workflow:
  - Pass 2: 8-Point Spatial Grid (8px multiples, 4px micro half-step)
  - Pass 3: Constrained 4-Level Type Scale (<= 4 distinct font sizes + tabular-nums)
  - Pass 4: Full-Bleed Hero & PWA Edge-to-Edge Readiness (viewport-fit=cover, theme-color, 100dvh)
  - Pass 5: Layered Glass Safety (reduced-transparency fallback + mobile GPU blur budget)
  - Pass 6: Ambient Light & Anti-Slop Guardrails (diffused tinted shadows, no neon/rainbow slop, radius tokens)

Usage:
  python3 scripts/audit_ui_tokens.py <path_or_file> [--platform auto|web|pwa|flutter|rn] [--format markdown|json] [--strict]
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
from typing import Iterable, Optional


VERSION = "1.0.0"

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

TAILWIND_FONT_SIZES: dict[str, str] = {
    "xs": "12px",
    "sm": "14px",
    "base": "16px",
    "lg": "18px",
    "xl": "20px",
    "2xl": "24px",
    "3xl": "30px",
    "4xl": "36px",
    "5xl": "48px",
    "6xl": "60px",
    "7xl": "72px",
    "8xl": "96px",
    "9xl": "128px",
}

RESPONSIVE_VARIANTS = {
    "sm",
    "md",
    "lg",
    "xl",
    "2xl",
    "max-sm",
    "max-md",
    "max-lg",
    "max-xl",
    "max-2xl",
}

SPACING_CSS_PROPS = {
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
    "gap",
    "row-gap",
    "column-gap",
    "grid-gap",
    "grid-row-gap",
    "grid-column-gap",
}

SPACING_RN_PROPS = {
    "padding",
    "paddingTop",
    "paddingRight",
    "paddingBottom",
    "paddingLeft",
    "paddingHorizontal",
    "paddingVertical",
    "paddingStart",
    "paddingEnd",
    "margin",
    "marginTop",
    "marginRight",
    "marginBottom",
    "marginLeft",
    "marginHorizontal",
    "marginVertical",
    "marginStart",
    "marginEnd",
    "gap",
    "rowGap",
    "columnGap",
}

CSS_FONT_KEYWORDS_IGNORE = {
    "inherit",
    "initial",
    "unset",
    "revert",
    "revert-layer",
    "normal",
    "auto",
}

SCORE_FORMULA_DOC = (
    "Starts at 100. Caps per category prevent a single repeated issue from eclipsing other passes: "
    "Pass 3 Type Scale (ERROR >5 sizes: -15/file cap -25; WARN 5 sizes: -6/file cap -12; missing tabular-nums INFO: -2 cap -2); "
    "Pass 2 8-Point Grid (off-grid ERROR: -4 each cap -25; 4pt half-step drift WARN: -2 each cap -10); "
    "Pass 4 PWA & Viewport (missing viewport-fit=cover: -6; missing theme-color: -4; 100vh without 100dvh/100svh WARN: -5/file cap -10); "
    "Pass 5 Layered Glass (missing reduced-transparency fallback WARN: -8 cap -8; >4 blurs/file WARN: -6/file cap -10); "
    "Pass 6 Anti-Slop (heavy black shadow WARN: -4 each cap -10; neon gradient-clip text WARN: -4 cap -6; advisory INFO: -2 each cap -6). "
    "Floored at 0."
)


@dataclass
class Finding:
    rule_id: str
    pass_number: int
    pass_name: str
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
    distinct_font_sizes: list[str] = field(default_factory=list)
    font_size_lines: dict[str, list[int]] = field(default_factory=dict)
    has_tabular_nums: bool = False
    has_numeric_metrics: bool = False
    numeric_metrics_line: int = 1
    spacing_checked: int = 0
    spacing_errors: int = 0
    spacing_warnings: int = 0
    blur_count: int = 0
    blur_lines: list[int] = field(default_factory=list)
    has_reduced_transparency: bool = False
    hardcoded_radii: list[str] = field(default_factory=list)
    ignored_lines: int = 0
    findings: list[Finding] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Line-preserving preprocessing & comment stripping
# ---------------------------------------------------------------------------


def line_number_at(text: str, index: int) -> int:
    """Return 1-indexed line number for a character offset."""
    return text.count("\n", 0, index) + 1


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
    """Return True if the line contains ONLY a polish-ignore comment."""
    stripped = line.strip()
    patterns = (
        r"^/\*\s*polish-ignore(?:-next-line)?\b[^*]*\*/$",
        r"^//\s*polish-ignore(?:-next-line)?\b.*$",
        r"^<!--\s*polish-ignore(?:-next-line)?\b.*?-->$",
    )
    return any(re.match(p, stripped, re.IGNORECASE) for p in patterns)


def compute_ignored_lines(raw_text: str) -> set[int]:
    """
    Identify 1-indexed line numbers covered by polish-ignore directives.

    Supported directives:
      - Block:      /* polish-ignore-start */ ... /* polish-ignore-end */
                    // polish-ignore-start    ... // polish-ignore-end
                    <!-- polish-ignore-start --> ... <!-- polish-ignore-end -->
      - Inline:     font-size: 13px; /* polish-ignore */
                    padding: 15, // polish-ignore
      - Block/Next: /* polish-ignore */ on its own line ignores the next non-empty
                    statement, or the entire `{ ... }` block if that line opens one.
    """
    ignored: set[int] = set()
    lines = raw_text.splitlines()
    in_explicit_block = False
    ignore_next = False
    brace_block_depth = 0

    for idx, line in enumerate(lines, start=1):
        lower = line.lower()

        if "polish-ignore-start" in lower:
            in_explicit_block = True
            ignored.add(idx)
            continue

        if "polish-ignore-end" in lower:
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

        if "polish-ignore" in lower:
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
    Strip comments while preserving newlines and respecting string literals.
    Replaces removed comment characters with spaces so offsets stay aligned.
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
            # Avoid corrupting unquoted CSS url(https://...)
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
    n = len(text)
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
# Normalization & Token Resolution Helpers
# ---------------------------------------------------------------------------


def extract_css_vars(css_text: str) -> dict[str, str]:
    """Extract CSS custom properties (`--name: value;`) from CSS text."""
    variables: dict[str, str] = {}
    for m in re.finditer(r"(--[A-Za-z0-9_-]+)\s*:\s*([^;}\n]+)", css_text):
        name = m.group(1).strip()
        val = m.group(2).strip()
        # Keep the first (usually `:root` light-mode canonical) value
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
        # Split on first comma outside nested parentheses
        parts = _split_top_level_comma(inner)
        var_name = parts[0].strip()
        fallback = parts[1].strip() if len(parts) > 1 else None
        resolved = file_vars.get(var_name) or project_vars.get(var_name)
        if resolved is not None:
            return resolve_css_var(resolved, file_vars, project_vars, depth + 1)
        if fallback is not None:
            return resolve_css_var(fallback, file_vars, project_vars, depth + 1)
        return match.group(0)

    # Match innermost var(...) first
    pattern = re.compile(r"var\(([^()]+(?:\([^()]*\)[^()]*)*)\)")
    new_val = pattern.sub(_replace, val)
    if new_val != val and "var(" in new_val:
        return resolve_css_var(new_val, file_vars, project_vars, depth + 1)
    return new_val


def _split_top_level_comma(expr: str) -> list[str]:
    parts: list[str] = []
    depth = 0
    start = 0
    for idx, ch in enumerate(expr):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif ch == "," and depth == 0:
            parts.append(expr[start:idx])
            start = idx + 1
    parts.append(expr[start:])
    return parts


def format_px(value: float) -> str:
    """Format a pixel float cleanly: 16.0 -> '16px', 15.5 -> '15.5px'."""
    rounded = round(value, 2)
    if math.isclose(rounded, round(rounded), abs_tol=1e-4):
        return f"{int(round(rounded))}px"
    return f"{rounded:g}px"


def normalize_font_size(
    raw_val: str,
    file_vars: dict[str, str],
    project_vars: dict[str, str],
) -> Optional[str]:
    """Normalize equivalent CSS/RN/Flutter font sizes to a canonical label."""
    val = re.sub(r"\s*!important\s*$", "", raw_val.strip(), flags=re.IGNORECASE).strip()
    val = val.strip("'\"")
    if not val:
        return None

    val = resolve_css_var(val, file_vars, project_vars).strip()
    lower = val.lower()

    if lower in CSS_FONT_KEYWORDS_IGNORE:
        return None

    # Plain numeric (RN / Flutter)
    m_num = re.fullmatch(r"(\d+(?:\.\d+)?)", lower)
    if m_num:
        num = float(m_num.group(1))
        return None if math.isclose(num, 0.0, abs_tol=1e-6) else format_px(num)

    # px
    m_px = re.fullmatch(r"(\d+(?:\.\d+)?)\s*px", lower)
    if m_px:
        num = float(m_px.group(1))
        return None if math.isclose(num, 0.0, abs_tol=1e-6) else format_px(num)

    # rem (standard 16px root)
    m_rem = re.fullmatch(r"(\d+(?:\.\d+)?)\s*rem", lower)
    if m_rem:
        num = float(m_rem.group(1)) * 16.0
        return None if math.isclose(num, 0.0, abs_tol=1e-6) else format_px(num)

    # pt (1pt = 4/3 px)
    m_pt = re.fullmatch(r"(\d+(?:\.\d+)?)\s*pt", lower)
    if m_pt:
        num = float(m_pt.group(1)) * (4.0 / 3.0)
        return None if math.isclose(num, 0.0, abs_tol=1e-6) else format_px(num)

    # clamp / min / max / calc -> canonical whitespace
    if re.match(r"^(?:clamp|min|max|calc)\s*\(", lower):
        return re.sub(r"\s+", " ", lower)

    # em / % / vw / ch / unresolved var(--text-*)
    if re.fullmatch(r"\d+(?:\.\d+)?\s*(?:em|%|vw|vh|dvh|svh|ch|ex)", lower):
        if re.match(r"^0+(?:\.0+)?\s*", lower):
            return None
        return re.sub(r"\s+", "", lower)

    if lower.startswith("var(--"):
        return re.sub(r"\s+", "", lower)

    return None


def classify_spacing_px(px_val: float) -> str:
    """
    Validate a spacing value in pixels against the 8-point grid.
    Returns:
      - 'ok'            for 0, 4 (micro half-step), and multiples of 8 (8, 16, 24, 32, ...)
      - 'warn_halfstep' for odd multiples of 4 > 4 (12, 20, 28, 36, 44, ...)
      - 'error_offgrid' for values not divisible by 4 (1, 2, 3, 5, 6, 7, 9, 10, 13, 15, 18, ...)
    """
    v = round(abs(px_val), 4)
    if math.isclose(v, 0.0, abs_tol=1e-4) or math.isclose(v, 4.0, abs_tol=1e-4):
        return "ok"
    nearest_int = round(v)
    if math.isclose(v, nearest_int, abs_tol=1e-4):
        if nearest_int % 8 == 0:
            return "ok"
        if nearest_int % 4 == 0:
            return "warn_halfstep"
    return "error_offgrid"


def suggest_8pt_value(px_val: float) -> str:
    """Suggest nearest 8-point grid alternatives for an off-grid pixel value."""
    sign = "-" if px_val < 0 else ""
    v = abs(px_val)
    if v < 6:
        return f"{sign}4px (micro) or {sign}8px"
    lower = int(v // 8) * 8
    upper = lower + 8
    if lower == 0:
        return f"{sign}4px (micro) or {sign}8px"
    return f"{sign}{lower}px or {sign}{upper}px"


def is_tailwind_font_size_arbitrary(inner: str) -> bool:
    """Return True if Tailwind `text-[<inner>]` denotes a font size rather than a color."""
    s = inner.strip()
    lower = s.lower()
    if lower.startswith("color:") or lower.startswith("#"):
        return False
    if re.match(r"^(?:rgba?|hsla?|oklch|oklab|lch|lab|hwb|color-mix)\s*\(", lower):
        return False
    if lower.startswith("length:"):
        return True
    if lower.startswith("var("):
        # Differentiate --text-primary (color) vs --text-display / --font-size-* (size)
        if re.search(r"--(?:text-(?:primary|secondary|muted|subtle|inverse|accent|color|ink|fg)|color-|fg-)", lower):
            return False
        if re.search(r"--(?:text-(?:display|heading|body|caption|title|xs|sm|base|lg|xl|2xl|size)|font-size)", lower):
            return True
        return False
    if re.match(r"^(?:clamp|min|max|calc)\s*\(", lower):
        return True
    if re.fullmatch(r"\d+(?:\.\d+)?(?:px|rem|em|pt|vw|vh|ch|%)", lower):
        return True
    return False


# ---------------------------------------------------------------------------
# File Discovery & Platform Auto-Detection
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
            r"""(?:from\s+['"]react-native['"]|require\(\s*['"]react-native['"]\s*\)|from\s+['"]expo-blur['"]|\bStyleSheet\.create\s*\(|\buseSafeAreaInsets\b)""",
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


# ---------------------------------------------------------------------------
# Tailwind Class Extraction (Low False Positives)
# ---------------------------------------------------------------------------


def _looks_like_tailwind_class_list(text: str) -> bool:
    """Heuristic verifying a string literal looks like Tailwind utility classes."""
    stripped = text.strip()
    if not stripped or len(stripped) > 2000:
        return False
    # Reject URLs, CSS declarations, sentences with uppercase prose
    if "://" in stripped or "; " in stripped or ", " in stripped:
        return False
    tokens = stripped.split()
    if not tokens:
        return False
    valid_token_re = re.compile(r"^[!@a-z0-9\[\]()_./:%#+-]+$")
    has_tw_signal = False
    tw_signal_re = re.compile(
        r"^(?:[a-z0-9\[\]()_-]+:)*-?(?:p|px|py|pt|pr|pb|pl|ps|pe|m|mx|my|mt|mr|mb|ml|ms|me|gap|gap-x|gap-y|space-x|space-y|text|backdrop-blur|bg|flex|grid|rounded|shadow|h|min-h|max-h|w|min-w|items|justify|font|leading|tracking|border|tabular-nums)(?:-|$)"
    )
    for tok in tokens:
        if not valid_token_re.match(tok):
            return False
        if tw_signal_re.match(tok):
            has_tw_signal = True
    return has_tw_signal


def extract_tailwind_class_groups(
    code_text: str, ext: str
) -> list[tuple[int, str]]:
    """
    Extract `(line_number, class_string)` groups from HTML/JSX/TSX/Vue/Svelte.
    Preserves grouping per class attribute/string so responsive pairs on the
    same element can be analyzed accurately.
    """
    groups: list[tuple[int, str]] = []
    seen_spans: set[tuple[int, int]] = set()

    # 1. Explicit class / className attributes in HTML / JSX / Vue / Svelte
    attr_re = re.compile(
        r"""(?<![A-Za-z0-9_-])(?:className|class)\s*=\s*(?:"([^"]*)"|'([^']*)'|\{\s*`([^`]*)`\s*\})""",
        re.DOTALL,
    )
    for m in attr_re.finditer(code_text):
        content = m.group(1) if m.group(1) is not None else (m.group(2) if m.group(2) is not None else m.group(3))
        if content is None:
            continue
        span = m.span()
        seen_spans.add(span)
        # Strip JS interpolations ${...} from template literals before splitting
        cleaned = re.sub(r"\$\{[^}]*\}", " ", content)
        if cleaned.strip():
            groups.append((line_number_at(code_text, m.start()), cleaned))

    if ext == ".html":
        return groups

    # 2. For TSX/JSX/Vue/Svelte, also inspect string literals & template chunks
    #    inside className={...}, cn(...), clsx(...), or utility constant maps.
    str_re = re.compile(r"""(?:"([^"\n\\]*(?:\\.[^"\n\\]*)*)"|'([^'\n\\]*(?:\\.[^'\n\\]*)*)'|`([^`]*)`)""")
    for m in str_re.finditer(code_text):
        # Skip spans already captured by explicit className="..."
        if any(s <= m.start() and m.end() <= e for s, e in seen_spans):
            continue
        raw = m.group(1) if m.group(1) is not None else (m.group(2) if m.group(2) is not None else m.group(3))
        if not raw:
            continue
        cleaned = re.sub(r"\$\{[^}]*\}", " ", raw)
        if _looks_like_tailwind_class_list(cleaned):
            groups.append((line_number_at(code_text, m.start()), cleaned))

    return groups


# ---------------------------------------------------------------------------
# Per-Pass Check Functions
# ---------------------------------------------------------------------------


def _record_font_size(
    audit: FileAudit, normalized: Optional[str], line: int
) -> None:
    if not normalized:
        return
    if normalized not in audit.font_size_lines:
        audit.font_size_lines[normalized] = []
    if line not in audit.font_size_lines[normalized]:
        audit.font_size_lines[normalized].append(line)


def check_css_block(
    css_text: str,
    audit: FileAudit,
    file_vars: dict[str, str],
    project_vars: dict[str, str],
    *,
    is_inline_attr: bool = False,
    base_line: int = 1,
) -> tuple[bool, list[tuple[int, str]]]:
    """
    Run CSS-level checks on a CSS/SCSS/<style> or inline style="..." buffer.
    Returns (uses_radius_tokens, hardcoded_radii_entries).
    """
    uses_radius_tokens = bool(re.search(r"var\(\s*--radius-", css_text))
    hardcoded_radii: list[tuple[int, str]] = []

    def _line(offset: int) -> int:
        return base_line + css_text.count("\n", 0, offset)

    # Track CSS declarations with rule-block context
    # Split out `:root` / custom-property-only lines when checking border-radius
    # 1. Font sizes
    font_decl_count = 0
    for m in re.finditer(
        r"(?<![A-Za-z0-9_-])font-size\s*:\s*([^;}\"'\n]+)",
        css_text,
        re.IGNORECASE,
    ):
        font_decl_count += 1
        norm = normalize_font_size(m.group(1), file_vars, project_vars)
        _record_font_size(audit, norm, _line(m.start()))

    # If a pure token stylesheet has no `font-size:` declarations but defines `--text-*` size tokens
    if font_decl_count == 0 and not is_inline_attr:
        for m in re.finditer(
            r"(--(?:text-(?:display|heading|body|caption|title|xs|sm|base|lg|xl|2xl|size-[a-z0-9-]+)|font-size-[a-z0-9-]+))\s*:\s*([^;}\n]+)",
            css_text,
            re.IGNORECASE,
        ):
            norm = normalize_font_size(m.group(2), file_vars, project_vars)
            _record_font_size(audit, norm, _line(m.start()))

    # 2. Spacing (padding*, margin*, gap*, --space-*)
    spacing_prop_re = re.compile(
        r"(?<![A-Za-z0-9_-])("
        + "|".join(re.escape(p) for p in sorted(SPACING_CSS_PROPS, key=len, reverse=True))
        + r"|--space-[a-z0-9_-]+)\s*:\s*([^;}\"'\n]+)",
        re.IGNORECASE,
    )
    for m in spacing_prop_re.finditer(css_text):
        prop = m.group(1).lower()
        raw_val = m.group(2).strip()
        line_no = _line(m.start())

        # Skip standard screen-reader-only `margin: -1px` hack
        if prop == "margin" and re.fullmatch(r"-1px(?:\s*!important)?", raw_val.lower()):
            context_start = max(0, css_text.rfind("{", 0, m.start()))
            context_end = css_text.find("}", m.end())
            block = css_text[context_start : context_end if context_end != -1 else m.end() + 80]
            if re.search(r"\bclip(?:-path)?\s*:|\bsr-only\b|\bvisually-hidden\b", block, re.IGNORECASE):
                continue

        resolved_val = resolve_css_var(raw_val, file_vars, project_vars)
        # Extract literal px and rem tokens (including inside calc(...))
        for tok in re.finditer(r"(?<![A-Za-z0-9_])(-?\d+(?:\.\d+)?)\s*(px|rem)\b", resolved_val, re.IGNORECASE):
            num = float(tok.group(1))
            unit = tok.group(2).lower()
            px_val = num if unit == "px" else num * 16.0
            audit.spacing_checked += 1
            verdict = classify_spacing_px(px_val)
            if verdict == "error_offgrid":
                audit.spacing_errors += 1
                audit.findings.append(
                    Finding(
                        rule_id="spacing-grid",
                        pass_number=2,
                        pass_name="Pass 2: 8-Point Grid",
                        severity="ERROR",
                        file=audit.path,
                        line=line_no,
                        message=f"Off-grid spacing `{prop}: {tok.group(0)}` ({format_px(px_val)} is not on the 8pt grid or 4px micro half-step).",
                        evidence=f"{prop}: {raw_val}",
                        suggestion=f"Snap `{tok.group(0)}` to {suggest_8pt_value(px_val)} (use `--space-*` tokens).",
                    )
                )
            elif verdict == "warn_halfstep":
                audit.spacing_warnings += 1
                audit.findings.append(
                    Finding(
                        rule_id="spacing-grid-halfstep",
                        pass_number=2,
                        pass_name="Pass 2: 8-Point Grid",
                        severity="WARN",
                        file=audit.path,
                        line=line_no,
                        message=f"4pt half-step drift `{prop}: {tok.group(0)}` ({format_px(px_val)}). Reserve 4px for micro-gaps and prefer 8px multiples.",
                        evidence=f"{prop}: {raw_val}",
                        suggestion=f"Prefer {suggest_8pt_value(px_val)} (`--space-2`, `--space-4`, `--space-6`, `--space-8`).",
                    )
                )

    # 3. Pass 4: `100vh` without `100dvh`/`100svh` fallback
    for m in re.finditer(r"(?<![A-Za-z0-9_-])(?:min-|max-)?height\s*:\s*([^;}\"'\n]*\b100vh\b[^;}\"'\n]*)", css_text, re.IGNORECASE):
        line_no = _line(m.start())
        # Check enclosing CSS rule block or nearby lines for 100dvh / 100svh fallback
        if is_inline_attr:
            has_fallback = bool(re.search(r"\b100[ds]vh\b", css_text, re.IGNORECASE))
        else:
            blk_start = css_text.rfind("{", 0, m.start())
            blk_end = css_text.find("}", m.end())
            if blk_start != -1 and blk_end != -1:
                block = css_text[blk_start : blk_end + 1]
            else:
                block = css_text[max(0, m.start() - 120) : min(len(css_text), m.end() + 180)]
            has_fallback = bool(re.search(r"\b100[ds]vh\b", block, re.IGNORECASE))
        if not has_fallback:
            audit.findings.append(
                Finding(
                    rule_id="viewport-100vh",
                    pass_number=4,
                    pass_name="Pass 4: PWA & Viewport",
                    severity="WARN",
                    file=audit.path,
                    line=line_no,
                    message="`100vh` used without `100dvh`/`100svh` fallback (causes mobile browser address-bar layout jump).",
                    evidence=m.group(0).strip(),
                    suggestion="Follow `100vh` with `100dvh` (or `100svh`) in the same declaration block.",
                )
            )

    # 4. Pass 5: Layered Glass `backdrop-filter` count + reduced-transparency
    if re.search(
        r"prefers-reduced-transparency|@supports\s+not\s*\([^)]*backdrop-filter|prefers-contrast",
        css_text,
        re.IGNORECASE,
    ):
        audit.has_reduced_transparency = True

    # Count active `backdrop-filter` declarations (ignoring `none`, `@supports (...)`, and paired `-webkit-backdrop-filter`)
    for m in re.finditer(
        r"(?<![A-Za-z0-9_-])(-webkit-)?backdrop-filter\s*:\s*([^;}\"'\n)]+)",
        css_text,
        re.IGNORECASE,
    ):
        is_webkit = bool(m.group(1))
        val = m.group(2).strip().lower()
        if val in ("none", "initial", "unset", "inherit", "revert"):
            continue
        # Ignore inside `@supports (...)` condition header
        prefix = css_text[max(0, m.start() - 80) : m.start()]
        if re.search(r"@supports\b[^{]*$", prefix, re.IGNORECASE):
            continue
        # If `-webkit-backdrop-filter`, skip when standard `backdrop-filter` is in the same rule block
        if is_webkit:
            blk_start = css_text.rfind("{", 0, m.start())
            blk_end = css_text.find("}", m.end())
            block = css_text[blk_start if blk_start != -1 else 0 : blk_end if blk_end != -1 else len(css_text)]
            if re.search(r"(?<![A-Za-z0-9_-])backdrop-filter\s*:", block, re.IGNORECASE):
                continue
        audit.blur_count += 1
        audit.blur_lines.append(_line(m.start()))

    # 5. Pass 6 & Anti-Slop: Heavy/pure-black `box-shadow`
    for m in re.finditer(
        r"(?<![A-Za-z0-9_-])box-shadow\s*:\s*([^;}\"']+)",
        css_text,
        re.IGNORECASE,
    ):
        raw_shadow = m.group(1).strip()
        if raw_shadow.lower() in ("none", "initial", "unset", "inherit"):
            continue
        resolved_shadow = resolve_css_var(raw_shadow, file_vars, project_vars)
        if _has_heavy_black_shadow(resolved_shadow):
            audit.findings.append(
                Finding(
                    rule_id="anti-slop-shadow",
                    pass_number=6,
                    pass_name="Pass 6: Ambient & Anti-Slop",
                    severity="WARN",
                    file=audit.path,
                    line=_line(m.start()),
                    message="Heavy opaque/black `box-shadow` detected (`#000` or `rgba(0,0,0,0.5+)`).",
                    evidence=re.sub(r"\s+", " ", raw_shadow)[:100],
                    suggestion="Use diffused, low-opacity, palette-tinted shadows (e.g. `0 12px 32px rgba(15, 23, 42, 0.14)`).",
                )
            )

    # 6. Pass 6 & Anti-Slop: `background-clip: text`
    for m in re.finditer(
        r"(?<![A-Za-z0-9_-])(?:-webkit-)?background-clip\s*:\s*text\b",
        css_text,
        re.IGNORECASE,
    ):
        # Avoid double-counting paired `-webkit-background-clip: text` + `background-clip: text`
        if m.group(0).lower().startswith("-webkit-"):
            blk_start = css_text.rfind("{", 0, m.start())
            blk_end = css_text.find("}", m.end())
            block = css_text[blk_start if blk_start != -1 else 0 : blk_end if blk_end != -1 else len(css_text)]
            if re.search(r"(?<![A-Za-z0-9_-])background-clip\s*:\s*text\b", block, re.IGNORECASE):
                continue
        blk_start = css_text.rfind("{", 0, m.start())
        blk_end = css_text.find("}", m.end())
        block = css_text[blk_start if blk_start != -1 else 0 : blk_end if blk_end != -1 else len(css_text)]
        is_neon_multi = _is_multi_stop_neon_gradient(block)
        audit.findings.append(
            Finding(
                rule_id="anti-slop-gradient-text",
                pass_number=6,
                pass_name="Pass 6: Ambient & Anti-Slop",
                severity="WARN" if is_neon_multi else "INFO",
                file=audit.path,
                line=_line(m.start()),
                message=(
                    "Multi-stop neon/rainbow `background-clip: text` detected (common AI-slop cliché that hurts legibility)."
                    if is_neon_multi
                    else "`background-clip: text` detected; verify restrained typography and WCAG AA contrast."
                ),
                evidence=m.group(0).strip(),
                suggestion="Prefer high-contrast solid ink (`--text-primary`) and communicate hierarchy via scale and weight.",
            )
        )

    # 7. Pass 6 & Anti-Slop: Hardcoded border-radius declarations (excluding `:root` custom props)
    for m in re.finditer(
        r"(?<![A-Za-z0-9_-])border(?:-(?:top|bottom)-(?:left|right))?-radius\s*:\s*([^;}\"'\n]+)",
        css_text,
        re.IGNORECASE,
    ):
        val = m.group(1).strip()
        if "var(" in val:
            uses_radius_tokens = True
            continue
        for px_m in re.finditer(r"(\d+(?:\.\d+)?)px\b", val, re.IGNORECASE):
            num = float(px_m.group(1))
            if num in (0, 999, 9999):
                continue
            hardcoded_radii.append((_line(m.start()), format_px(num)))

    # Tabular numerals detection in CSS
    if re.search(r"\btabular-nums\b", css_text, re.IGNORECASE):
        audit.has_tabular_nums = True

    return uses_radius_tokens, hardcoded_radii


def _has_heavy_black_shadow(shadow_val: str) -> bool:
    """Return True if a CSS shadow value uses pure black or alpha >= 0.50 black."""
    s = shadow_val.lower()
    # rgba(0, 0, 0, 0.5..1)
    if re.search(r"rgba\(\s*0\s*,\s*0\s*,\s*0\s*,\s*(?:0?\.[5-9]\d*|1(?:\.0+)?)\s*\)", s):
        return True
    # rgb(0 0 0 / 0.5..1 or 50%..100%)
    if re.search(r"rgb\(\s*0\s+0\s+0\s*/\s*(?:0?\.[5-9]\d*|1(?:\.0+)?|[5-9]\d%|100%)\s*\)", s):
        return True
    # rgb(0, 0, 0) opaque
    if re.search(r"rgb\(\s*0\s*,\s*0\s*,\s*0\s*\)", s):
        return True
    # #000 or #000000 (not 8-digit low-alpha like #0000001a) or #00000080..#000000ff
    if re.search(r"#000(?:000)?(?![0-9a-f])", s):
        return True
    if re.search(r"#000000[89a-f][0-9a-f]\b", s):
        return True
    if re.search(r"#000[89a-f]\b", s):
        return True
    if re.search(r"\bblack\b", s):
        return True
    return False


def _is_multi_stop_neon_gradient(block: str) -> bool:
    """Return True if a CSS block or Tailwind class list shows multi-stop neon/rainbow gradients."""
    lower = block.lower()
    neon_colors = (
        r"#(?:7c3aed|8b5cf6|9333ea|a855f7|c026d3|d946ef|ec4899|f43f5e|00f5ff|00ffff|ff00ff|39ff14)|"
        r"\b(?:purple|violet|fuchsia|pink|cyan)-(?:400|500|600)\b|"
        r"\b(?:magenta|cyan|lime)\b"
    )
    has_neon = bool(re.search(neon_colors, lower))
    if re.search(r"\bfrom-\S+\b.*\bvia-\S+\b.*\bto-\S+\b", lower):
        return True
    grad_m = re.search(r"(?:linear|radial|conic)-gradient\(([^)]+)\)", lower)
    if grad_m:
        stops = _split_top_level_comma(grad_m.group(1))
        # Exclude direction argument if first stop is `to right` or `90deg`
        color_stops = [
            st for st in stops if not re.match(r"^\s*(?:to\s+|\d+(?:\.\d+)?(?:deg|rad|turn))", st)
        ]
        if len(color_stops) >= 3 or (len(color_stops) >= 2 and has_neon):
            return True
    return has_neon


def _check_neon_purple_on_dark(text: str, audit: FileAudit) -> None:
    """Detect cliché purple-on-dark neon glow accents (advisory INFO, max once per file)."""
    lower = text.lower()

    # Pattern A: Explicit saturated purple/fuchsia/cyan neon glow shadows
    glow_m = re.search(
        r"(?:box-shadow|text-shadow|drop-shadow)\s*[:(][^;}\n]*(?:#(?:7c3aed|8b5cf6|9333ea|a855f7|c026d3|d946ef|ec4899|00f5ff|00ffff|ff00ff)|rgba\(\s*(?:139\s*,\s*92\s*,\s*246|168\s*,\s*85\s*,\s*247|217\s*,\s*70\s*,\s*239|236\s*,\s*72\s*,\s*153|0\s*,\s*245\s*,\s*255)\s*,\s*0?\.[4-9])",
        lower,
    )
    if glow_m:
        audit.findings.append(
            Finding(
                rule_id="anti-slop-neon",
                pass_number=6,
                pass_name="Pass 6: Ambient & Anti-Slop",
                severity="INFO",
                file=audit.path,
                line=line_number_at(text, glow_m.start()),
                message="Saturated neon purple/cyan/magenta glow detected (cliché AI-slop lighting).",
                evidence=re.sub(r"\s+", " ", glow_m.group(0))[:90],
                suggestion="Use quiet, palette-derived ambient radial washes at 6%-15% opacity instead of neon glows.",
            )
        )
        return

    # Pattern B: Tailwind neon glow shadow classes (`shadow-purple-500`, `shadow-fuchsia-500`, etc.)
    tw_glow = re.search(
        r"(?<![A-Za-z0-9_-])shadow-(?:purple|violet|fuchsia|pink|cyan)-(?:400|500)(?:/[4-9]\d|/100)?(?![A-Za-z0-9_-])",
        text,
    )
    if tw_glow:
        audit.findings.append(
            Finding(
                rule_id="anti-slop-neon",
                pass_number=6,
                pass_name="Pass 6: Ambient & Anti-Slop",
                severity="INFO",
                file=audit.path,
                line=line_number_at(text, tw_glow.start()),
                message=f"Neon colored glow `{tw_glow.group(0)}` detected (avoid cliché glowing dark-UI accents).",
                evidence=tw_glow.group(0),
                suggestion="Prefer subtle, diffused elevation shadows and quiet palette-derived ambient light.",
            )
        )
        return

    # Pattern C: Dark near-black canvas combined with cliché purple-to-pink/cyan neon gradient
    has_dark_canvas = bool(
        re.search(r"(?:#000(?:000)?\b|#050505\b|#09090b\b|#0a0a0f\b|\bbg-black\b|\bbg-zinc-950\b|\bbg-slate-950\b)", lower)
    )
    purple_grad = re.search(
        r"(?:from-(?:purple|violet|fuchsia)-(?:500|600)[^\"'`\n]{0,60}to-(?:pink|fuchsia|cyan)-(?:400|500|600)|#(?:7c3aed|8b5cf6|9333ea|a855f7)[^;}\n]{0,40}#(?:ec4899|d946ef|00f5ff))",
        lower,
    )
    if has_dark_canvas and purple_grad:
        audit.findings.append(
            Finding(
                rule_id="anti-slop-neon",
                pass_number=6,
                pass_name="Pass 6: Ambient & Anti-Slop",
                severity="INFO",
                file=audit.path,
                line=line_number_at(text, purple_grad.start()),
                message="Purple-on-dark neon accent gradient detected (common generic AI-slop trope).",
                evidence=re.sub(r"\s+", " ", purple_grad.group(0))[:90],
                suggestion="Derive subtle 6%-15% ambient washes from the domain/hero palette rather than default purple-pink neon.",
            )
        )


def check_tailwind_groups(
    groups: list[tuple[int, str]],
    audit: FileAudit,
    file_vars: dict[str, str],
    project_vars: dict[str, str],
) -> tuple[bool, list[tuple[int, str]]]:
    """Audit Tailwind utility class strings for Passes 2, 3, 4, 5, and 6."""
    uses_radius_tokens = False
    hardcoded_radii: list[tuple[int, str]] = []

    tw_size_token_re = re.compile(
        r"^(?:(?P<variants>(?:[a-z0-9\[\]()_-]+:)+))?text-(?P<size>xs|sm|base|lg|xl|[2-9]xl|\[[^\]]+\])(?:/[^\s]+)?$"
    )
    tw_arb_space_re = re.compile(
        r"^(?:[a-z0-9\[\]()_-]+:)*-?(?P<prop>p|px|py|pt|pr|pb|pl|ps|pe|m|mx|my|mt|mr|mb|ml|ms|me|gap|gap-x|gap-y|space-x|space-y)-\[(?P<val>[^\]]+)\]$"
    )
    tw_scale_space_re = re.compile(
        r"^(?:[a-z0-9\[\]()_-]+:)*-?(?P<prop>p|px|py|pt|pr|pb|pl|ps|pe|m|mx|my|mt|mr|mb|ml|ms|me|gap|gap-x|gap-y|space-x|space-y)-(?P<num>\d+(?:\.\d+)?)$"
    )
    tw_blur_re = re.compile(
        r"^(?P<variants>(?:[a-z0-9\[\]()_-]+:)*)backdrop-blur(?:-(?P<lvl>none|xs|sm|md|lg|xl|2xl|3xl|\[[^\]]+\]))?$"
    )
    tw_arb_radius_re = re.compile(
        r"^(?:[a-z0-9\[\]()_-]+:)*rounded(?:-[a-z]+)?-\[(?P<val>[^\]]+)\]$"
    )

    for line_no, class_str in groups:
        tokens = class_str.split()

        if "tabular-nums" in tokens or any(t.endswith(":tabular-nums") for t in tokens):
            audit.has_tabular_nums = True

        if any(
            ("contrast-more:" in t or "prefers-reduced-transparency" in t)
            for t in tokens
        ):
            audit.has_reduced_transparency = True

        # Pass 3: Collect font-size tokens in this class group, collapsing responsive pairs
        base_sizes_in_group: list[str] = []
        resp_sizes_in_group: list[str] = []
        for tok in tokens:
            m = tw_size_token_re.match(tok)
            if not m:
                continue
            size_part = m.group("size")
            variants_str = (m.group("variants") or "").rstrip(":")
            variants = [v for v in variants_str.split(":") if v]

            norm: Optional[str] = None
            if size_part.startswith("[") and size_part.endswith("]"):
                inner = size_part[1:-1]
                if not is_tailwind_font_size_arbitrary(inner):
                    continue
                inner_clean = re.sub(r"^length:", "", inner, flags=re.IGNORECASE)
                norm = normalize_font_size(inner_clean, file_vars, project_vars)
            else:
                norm = TAILWIND_FONT_SIZES.get(size_part)

            if not norm:
                continue

            is_responsive = any(v in RESPONSIVE_VARIANTS for v in variants)
            if is_responsive:
                resp_sizes_in_group.append(norm)
            else:
                base_sizes_in_group.append(norm)

        for sz in base_sizes_in_group:
            _record_font_size(audit, sz, line_no)
        # Only count responsive font-size overrides if no base size exists on the same element
        if not base_sizes_in_group:
            for sz in resp_sizes_in_group:
                _record_font_size(audit, sz, line_no)

        # Pass 4: `h-screen` / `min-h-screen` / `h-[100vh]` without dvh/svh fallback in same group
        has_vh_class = any(
            re.match(r"^(?:[a-z0-9_-]+:)*(?:min-|max-)?h-(?:screen|\[100vh\])$", t)
            for t in tokens
        )
        has_dvh_class = any(
            re.match(r"^(?:[a-z0-9_-]+:)*(?:min-|max-)?h-(?:dvh|svh|\[100[ds]vh\])$", t)
            for t in tokens
        )
        if has_vh_class and not has_dvh_class:
            offending = next(
                t
                for t in tokens
                if re.match(r"^(?:[a-z0-9_-]+:)*(?:min-|max-)?h-(?:screen|\[100vh\])$", t)
            )
            audit.findings.append(
                Finding(
                    rule_id="viewport-100vh",
                    pass_number=4,
                    pass_name="Pass 4: PWA & Viewport",
                    severity="WARN",
                    file=audit.path,
                    line=line_no,
                    message=f"`{offending}` used without `h-dvh`/`min-h-dvh`/`100svh` fallback.",
                    evidence=offending,
                    suggestion="Pair with `min-h-dvh` / `h-dvh` (or `min-h-[100dvh]`) to prevent mobile address-bar jumps.",
                )
            )

        # Pass 5 & 6: Token-by-token inspection
        has_bg_clip_text = False
        for tok in tokens:
            # Arbitrary spacing e.g. p-[13px], gap-[10px], m-[15px]
            m_arb = tw_arb_space_re.match(tok)
            if m_arb:
                val = m_arb.group("val")
                resolved = resolve_css_var(val, file_vars, project_vars)
                for px_m in re.finditer(r"(-?\d+(?:\.\d+)?)(px|rem)\b", resolved, re.IGNORECASE):
                    num = float(px_m.group(1))
                    unit = px_m.group(2).lower()
                    px_val = num if unit == "px" else num * 16.0
                    audit.spacing_checked += 1
                    verdict = classify_spacing_px(px_val)
                    if verdict == "error_offgrid":
                        audit.spacing_errors += 1
                        audit.findings.append(
                            Finding(
                                rule_id="spacing-grid",
                                pass_number=2,
                                pass_name="Pass 2: 8-Point Grid",
                                severity="ERROR",
                                file=audit.path,
                                line=line_no,
                                message=f"Off-grid arbitrary Tailwind spacing `{tok}` ({format_px(px_val)}).",
                                evidence=tok,
                                suggestion=f"Replace with an 8pt Tailwind class ({suggest_8pt_value(px_val)}, e.g. `-2`, `-4`, `-6`, `-8`).",
                            )
                        )
                    elif verdict == "warn_halfstep":
                        audit.spacing_warnings += 1
                        audit.findings.append(
                            Finding(
                                rule_id="spacing-grid-halfstep",
                                pass_number=2,
                                pass_name="Pass 2: 8-Point Grid",
                                severity="WARN",
                                file=audit.path,
                                line=line_no,
                                message=f"4pt half-step arbitrary Tailwind spacing `{tok}` ({format_px(px_val)}).",
                                evidence=tok,
                                suggestion=f"Prefer {suggest_8pt_value(px_val)} on the 8pt grid.",
                            )
                        )
                continue

            # Standard Tailwind spacing scale (p-3 -> 12px, p-5 -> 20px, gap-3 -> 12px)
            m_sc = tw_scale_space_re.match(tok)
            if m_sc:
                prop = m_sc.group("prop")
                num = float(m_sc.group("num"))
                px_val = num * 4.0
                audit.spacing_checked += 1
                verdict = classify_spacing_px(px_val)
                if verdict == "warn_halfstep":
                    audit.spacing_warnings += 1
                    lo_cls = f"{prop}-{int(num) - 1}"
                    hi_cls = f"{prop}-{int(num) + 1}"
                    audit.findings.append(
                        Finding(
                            rule_id="spacing-grid-halfstep",
                            pass_number=2,
                            pass_name="Pass 2: 8-Point Grid",
                            severity="WARN",
                            file=audit.path,
                            line=line_no,
                            message=f"Odd Tailwind spacing class `{tok}` ({format_px(px_val)}) drifts off the 8pt grid.",
                            evidence=tok,
                            suggestion=f"Prefer `{lo_cls}` ({format_px((num - 1) * 4)}) or `{hi_cls}` ({format_px((num + 1) * 4)}); keep `-1` (4px) for micro-gaps only.",
                        )
                    )
                elif verdict == "error_offgrid":
                    # Fractional steps like `p-2.5` (10px), `p-3.5` (14px), `p-1.5` (6px), `p-0.5` (2px)
                    sev = "WARN" if math.isclose(num, 0.5, abs_tol=1e-4) else "ERROR"
                    if sev == "ERROR":
                        audit.spacing_errors += 1
                    else:
                        audit.spacing_warnings += 1
                    audit.findings.append(
                        Finding(
                            rule_id="spacing-grid",
                            pass_number=2,
                            pass_name="Pass 2: 8-Point Grid",
                            severity=sev,
                            file=audit.path,
                            line=line_no,
                            message=f"Off-grid fractional Tailwind spacing `{tok}` ({format_px(px_val)}).",
                            evidence=tok,
                            suggestion=f"Snap to {suggest_8pt_value(px_val)} (`-1` 4px micro, `-2` 8px, `-4` 16px, `-6` 24px).",
                        )
                    )
                continue

            # Backdrop blur
            m_blur = tw_blur_re.match(tok)
            if m_blur:
                lvl = m_blur.group("lvl")
                variants = m_blur.group("variants") or ""
                if lvl == "none" or "contrast-more" in variants or "reduced-transparency" in variants:
                    continue
                audit.blur_count += 1
                audit.blur_lines.append(line_no)
                continue

            # Arbitrary heavy shadow
            m_sh = re.match(r"^(?:[a-z0-9\[\]()_-]+:)*shadow-\[([^\]]+)\]$", tok)
            if m_sh:
                shadow_expr = m_sh.group(1).replace("_", " ")
                if _has_heavy_black_shadow(shadow_expr):
                    audit.findings.append(
                        Finding(
                            rule_id="anti-slop-shadow",
                            pass_number=6,
                            pass_name="Pass 6: Ambient & Anti-Slop",
                            severity="WARN",
                            file=audit.path,
                            line=line_no,
                            message=f"Heavy opaque/black Tailwind shadow `{tok}`.",
                            evidence=tok,
                            suggestion="Use diffused, low-opacity color-tinted shadows.",
                        )
                    )
                continue

            # Gradient-clip text
            if tok == "bg-clip-text" or tok.endswith(":bg-clip-text"):
                has_bg_clip_text = True

            # Arbitrary border-radius
            m_rad = tw_arb_radius_re.match(tok)
            if m_rad:
                rval = m_rad.group("val")
                if "var(" in rval:
                    uses_radius_tokens = True
                else:
                    px_m = re.fullmatch(r"(\d+(?:\.\d+)?)px", rval.lower())
                    if px_m:
                        num = float(px_m.group(1))
                        if num not in (0, 999, 9999):
                            hardcoded_radii.append((line_no, format_px(num)))

        if has_bg_clip_text:
            is_neon_multi = _is_multi_stop_neon_gradient(class_str)
            audit.findings.append(
                Finding(
                    rule_id="anti-slop-gradient-text",
                    pass_number=6,
                    pass_name="Pass 6: Ambient & Anti-Slop",
                    severity="WARN" if is_neon_multi else "INFO",
                    file=audit.path,
                    line=line_no,
                    message=(
                        "Multi-stop neon/rainbow `bg-clip-text` gradient headline detected (cliché AI-slop pattern)."
                        if is_neon_multi
                        else "`bg-clip-text` detected; verify readability and restrained hierarchy."
                    ),
                    evidence=class_str[:100],
                    suggestion="Use crisp solid foreground typography and emphasize focal values via scale and weight.",
                )
            )

    return uses_radius_tokens, hardcoded_radii


def check_html_pwa_meta(markup_text: str, audit: FileAudit) -> None:
    """Pass 4: Check `<meta name='viewport'>` (`viewport-fit=cover`) and `theme-color`."""
    has_head_or_vp = bool(
        re.search(r"<head\b|<meta\b[^>]*name\s*=\s*[\"']viewport[\"']", markup_text, re.IGNORECASE)
    )
    if not has_head_or_vp:
        return

    meta_tags = list(re.finditer(r"<meta\b[^>]*>", markup_text, re.IGNORECASE))
    viewport_tag: Optional[re.Match[str]] = None
    has_theme_color = False

    for m in meta_tags:
        tag = m.group(0)
        name_m = re.search(r"""\bname\s*=\s*(?:"([^"]*)"|'([^']*)')""", tag, re.IGNORECASE)
        if not name_m:
            continue
        meta_name = (name_m.group(1) or name_m.group(2) or "").strip().lower()
        if meta_name == "viewport":
            viewport_tag = m
        elif meta_name == "theme-color":
            has_theme_color = True

    head_m = re.search(r"<head\b", markup_text, re.IGNORECASE)
    default_line = line_number_at(markup_text, head_m.start()) if head_m else 1
    pwa_strict = audit.platform == "pwa"

    if viewport_tag is None:
        audit.findings.append(
            Finding(
                rule_id="pwa-viewport-fit",
                pass_number=4,
                pass_name="Pass 4: PWA & Viewport",
                severity="ERROR" if pwa_strict else "WARN",
                file=audit.path,
                line=default_line,
                message="Missing `<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">`.",
                evidence="<head>",
                suggestion="Add `<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">` for edge-to-edge mobile/PWA rendering.",
            )
        )
    else:
        vp_tag_str = viewport_tag.group(0)
        if not re.search(r"viewport-fit\s*=\s*cover", vp_tag_str, re.IGNORECASE):
            audit.findings.append(
                Finding(
                    rule_id="pwa-viewport-fit",
                    pass_number=4,
                    pass_name="Pass 4: PWA & Viewport",
                    severity="ERROR" if pwa_strict else "WARN",
                    file=audit.path,
                    line=line_number_at(markup_text, viewport_tag.start()),
                    message="Viewport meta tag is missing `viewport-fit=cover` (required for edge-to-edge hero behind notches/home indicators).",
                    evidence=vp_tag_str[:120],
                    suggestion="Append `viewport-fit=cover` to `<meta name=\"viewport\">` and pair with `env(safe-area-inset-*)`.",
                )
            )

    if not has_theme_color:
        audit.findings.append(
            Finding(
                rule_id="pwa-theme-color",
                pass_number=4,
                pass_name="Pass 4: PWA & Viewport",
                severity="WARN",
                file=audit.path,
                line=default_line,
                message="Missing `<meta name=\"theme-color\" content=\"...\">` for mobile/PWA status-bar chrome alignment.",
                evidence="<head>",
                suggestion="Add `<meta name=\"theme-color\" content=\"...\">` matching your top hero/header surface (optionally with `media=\"(prefers-color-scheme: dark)\"`).",
            )
        )


def _extract_balanced_parens(text: str, open_idx: int) -> tuple[str, int]:
    """Given index of `(`, return `(inner_text, close_idx)`."""
    depth = 0
    i = open_idx
    n = len(text)
    in_quote: Optional[str] = None
    while i < n:
        ch = text[i]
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
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return text[open_idx + 1 : i], i
        i += 1
    return text[open_idx + 1 :], n - 1


def check_flutter_dart(
    code_text: str, audit: FileAudit
) -> tuple[bool, list[tuple[int, str]]]:
    """Audit Flutter/Dart UI code across Passes 2, 3, 5, and 6."""
    uses_radius_tokens = bool(
        re.search(r"\b(?:radiusSm|radiusMd|radiusLg|radiusXl|AppRadii|DesignTokens)\b", code_text)
    )
    hardcoded_radii: list[tuple[int, str]] = []

    # Pass 3: fontSize & tabularFigures
    for m in re.finditer(r"\bfontSize\s*:\s*(\d+(?:\.\d+)?)\b", code_text):
        norm = normalize_font_size(m.group(1), {}, {})
        _record_font_size(audit, norm, line_number_at(code_text, m.start()))

    if re.search(r"\btabularFigures\b", code_text):
        audit.has_tabular_nums = True

    # Pass 2: EdgeInsets.* / EdgeInsetsDirectional.*
    edge_re = re.compile(
        r"\bEdgeInsets(?:Directional)?\.(all|symmetric|only|fromLTRB|fromSTEB)\s*\("
    )
    for m in edge_re.finditer(code_text):
        method = m.group(1)
        open_idx = m.end() - 1
        inner, _ = _extract_balanced_parens(code_text, open_idx)
        base_offset = open_idx + 1

        for num_m in re.finditer(r"(?<![A-Za-z0-9_.])(-?\d+(?:\.\d+)?)\b", inner):
            px_val = float(num_m.group(1))
            line_no = line_number_at(code_text, base_offset + num_m.start())
            audit.spacing_checked += 1
            verdict = classify_spacing_px(px_val)
            if verdict == "error_offgrid":
                audit.spacing_errors += 1
                audit.findings.append(
                    Finding(
                        rule_id="spacing-grid",
                        pass_number=2,
                        pass_name="Pass 2: 8-Point Grid",
                        severity="ERROR",
                        file=audit.path,
                        line=line_no,
                        message=f"Off-grid Flutter `EdgeInsets.{method}` value `{num_m.group(1)}` ({format_px(px_val)}).",
                        evidence=f"EdgeInsets.{method}({re.sub(r'\s+', ' ', inner).strip()[:60]})",
                        suggestion=f"Snap to {suggest_8pt_value(px_val)} on the 8pt grid.",
                    )
                )
            elif verdict == "warn_halfstep":
                audit.spacing_warnings += 1
                audit.findings.append(
                    Finding(
                        rule_id="spacing-grid-halfstep",
                        pass_number=2,
                        pass_name="Pass 2: 8-Point Grid",
                        severity="WARN",
                        file=audit.path,
                        line=line_no,
                        message=f"4pt half-step drift in Flutter `EdgeInsets.{method}` (`{num_m.group(1)}`).",
                        evidence=f"EdgeInsets.{method}({re.sub(r'\s+', ' ', inner).strip()[:60]})",
                        suggestion=f"Prefer {suggest_8pt_value(px_val)} (reserve 4 for micro-gaps).",
                    )
                )

    # Pass 2: Spacer SizedBox(width/height: N) without `child:`
    for m in re.finditer(r"\bSizedBox\s*\(", code_text):
        open_idx = m.end() - 1
        inner, _ = _extract_balanced_parens(code_text, open_idx)
        if re.search(r"\bchild\s*:", inner):
            continue
        base_offset = open_idx + 1
        for dim_m in re.finditer(r"\b(width|height)\s*:\s*(\d+(?:\.\d+)?)\b", inner):
            px_val = float(dim_m.group(2))
            line_no = line_number_at(code_text, base_offset + dim_m.start())
            audit.spacing_checked += 1
            verdict = classify_spacing_px(px_val)
            if verdict == "error_offgrid":
                audit.spacing_errors += 1
                audit.findings.append(
                    Finding(
                        rule_id="spacing-grid",
                        pass_number=2,
                        pass_name="Pass 2: 8-Point Grid",
                        severity="ERROR",
                        file=audit.path,
                        line=line_no,
                        message=f"Off-grid Flutter spacer `SizedBox({dim_m.group(1)}: {dim_m.group(2)})`.",
                        evidence=dim_m.group(0),
                        suggestion=f"Snap spacer to {suggest_8pt_value(px_val)}.",
                    )
                )
            elif verdict == "warn_halfstep":
                audit.spacing_warnings += 1
                audit.findings.append(
                    Finding(
                        rule_id="spacing-grid-halfstep",
                        pass_number=2,
                        pass_name="Pass 2: 8-Point Grid",
                        severity="WARN",
                        file=audit.path,
                        line=line_no,
                        message=f"4pt half-step drift in spacer `SizedBox({dim_m.group(1)}: {dim_m.group(2)})`.",
                        evidence=dim_m.group(0),
                        suggestion=f"Prefer {suggest_8pt_value(px_val)}.",
                    )
                )

    # Pass 2: Wrap spacing / runSpacing
    for m in re.finditer(r"\b(spacing|runSpacing)\s*:\s*(\d+(?:\.\d+)?)\b", code_text):
        px_val = float(m.group(2))
        line_no = line_number_at(code_text, m.start())
        audit.spacing_checked += 1
        verdict = classify_spacing_px(px_val)
        if verdict == "error_offgrid":
            audit.spacing_errors += 1
            audit.findings.append(
                Finding(
                    rule_id="spacing-grid",
                    pass_number=2,
                    pass_name="Pass 2: 8-Point Grid",
                    severity="ERROR",
                    file=audit.path,
                    line=line_no,
                    message=f"Off-grid Flutter `{m.group(1)}: {m.group(2)}`.",
                    evidence=m.group(0),
                    suggestion=f"Snap to {suggest_8pt_value(px_val)}.",
                )
            )
        elif verdict == "warn_halfstep":
            audit.spacing_warnings += 1
            audit.findings.append(
                Finding(
                    rule_id="spacing-grid-halfstep",
                    pass_number=2,
                    pass_name="Pass 2: 8-Point Grid",
                    severity="WARN",
                    file=audit.path,
                    line=line_no,
                    message=f"4pt half-step drift in Flutter `{m.group(1)}: {m.group(2)}`.",
                    evidence=m.group(0),
                    suggestion=f"Prefer {suggest_8pt_value(px_val)}.",
                )
            )

    # Pass 5: BackdropFilter & highContrast
    for bf_m in re.finditer(r"\bBackdropFilter\s*\(", code_text):
        audit.blur_count += 1
        audit.blur_lines.append(line_number_at(code_text, bf_m.start()))
    if re.search(r"\b(?:highContrast|highContrastOf|reduceTransparency|ReduceTransparency)\b", code_text):
        audit.has_reduced_transparency = True

    # Pass 6: Heavy BoxShadow
    for m in re.finditer(r"\bBoxShadow\s*\(", code_text):
        open_idx = m.end() - 1
        inner, _ = _extract_balanced_parens(code_text, open_idx)
        heavy = False
        if re.search(r"\bColors\.black(?:54|87)\b", inner):
            heavy = True
        elif re.search(r"\bColors\.black\b(?!\s*\.\s*(?:withOpacity|withValues|withAlpha))", inner):
            heavy = True
        else:
            op_m = re.search(
                r"\bColors\.black\s*\.\s*(?:withOpacity\s*\(\s*(0?\.\d+|1(?:\.0+)?)|withValues\s*\(\s*alpha\s*:\s*(0?\.\d+|1(?:\.0+)?))",
                inner,
            )
            if op_m:
                alpha = float(op_m.group(1) or op_m.group(2))
                if alpha >= 0.5:
                    heavy = True
        if heavy:
            audit.findings.append(
                Finding(
                    rule_id="anti-slop-shadow",
                    pass_number=6,
                    pass_name="Pass 6: Ambient & Anti-Slop",
                    severity="WARN",
                    file=audit.path,
                    line=line_number_at(code_text, m.start()),
                    message="Heavy opaque/black Flutter `BoxShadow` detected.",
                    evidence=f"BoxShadow({re.sub(r'\s+', ' ', inner).strip()[:80]})",
                    suggestion="Use low-opacity, palette-tinted shadow color (alpha 0.08–0.18) with generous blurRadius.",
                )
            )

    # Hardcoded BorderRadius.circular(N)
    for m in re.finditer(r"\bBorderRadius\.circular\s*\(\s*(\d+(?:\.\d+)?)\s*\)", code_text):
        num = float(m.group(1))
        if num not in (0, 999, 9999):
            hardcoded_radii.append((line_number_at(code_text, m.start()), format_px(num)))

    return uses_radius_tokens, hardcoded_radii


def check_js_rn_styles(
    code_text: str,
    audit: FileAudit,
    file_vars: dict[str, str],
    project_vars: dict[str, str],
) -> tuple[bool, list[tuple[int, str]]]:
    """Audit React Native StyleSheet and JSX inline `style={{ ... }}` properties."""
    uses_radius_tokens = bool(
        re.search(r"\b(?:radii|radius|RADIUS|tokens\.radius)\.", code_text)
        or re.search(r"var\(\s*--radius-", code_text)
    )
    hardcoded_radii: list[tuple[int, str]] = []

    # Pass 3: JS/RN `fontSize: ...`
    for m in re.finditer(
        r"\bfontSize\s*:\s*(\d+(?:\.\d+)?|['\"][^'\"\n]+['\"])",
        code_text,
    ):
        norm = normalize_font_size(m.group(1), file_vars, project_vars)
        _record_font_size(audit, norm, line_number_at(code_text, m.start()))

    if re.search(r"['\"]tabular-nums['\"]|\btabular-nums\b", code_text):
        audit.has_tabular_nums = True

    # Pass 2: RN / inline React `padding*` / `margin*` / `gap`
    rn_prop_re = re.compile(
        r"\b("
        + "|".join(re.escape(p) for p in sorted(SPACING_RN_PROPS, key=len, reverse=True))
        + r")\s*:\s*(-?\d+(?:\.\d+)?|['\"][^'\"\n]+['\"])"
    )
    for m in rn_prop_re.finditer(code_text):
        prop = m.group(1)
        raw_val = m.group(2).strip().strip("'\"")
        line_no = line_number_at(code_text, m.start())

        # Plain number or pixel/rem tokens inside string
        px_values: list[tuple[str, float]] = []
        if re.fullmatch(r"-?\d+(?:\.\d+)?", raw_val):
            px_values.append((raw_val, float(raw_val)))
        else:
            resolved = resolve_css_var(raw_val, file_vars, project_vars)
            for px_m in re.finditer(r"(?<![A-Za-z0-9_])(-?\d+(?:\.\d+)?)\s*(px|rem)\b", resolved, re.IGNORECASE):
                num = float(px_m.group(1))
                unit = px_m.group(2).lower()
                px_values.append((px_m.group(0), num if unit == "px" else num * 16.0))

        for label, px_val in px_values:
            audit.spacing_checked += 1
            verdict = classify_spacing_px(px_val)
            if verdict == "error_offgrid":
                audit.spacing_errors += 1
                audit.findings.append(
                    Finding(
                        rule_id="spacing-grid",
                        pass_number=2,
                        pass_name="Pass 2: 8-Point Grid",
                        severity="ERROR",
                        file=audit.path,
                        line=line_no,
                        message=f"Off-grid spacing `{prop}: {label}` ({format_px(px_val)}).",
                        evidence=m.group(0),
                        suggestion=f"Snap to {suggest_8pt_value(px_val)} on the 8pt grid.",
                    )
                )
            elif verdict == "warn_halfstep":
                audit.spacing_warnings += 1
                audit.findings.append(
                    Finding(
                        rule_id="spacing-grid-halfstep",
                        pass_number=2,
                        pass_name="Pass 2: 8-Point Grid",
                        severity="WARN",
                        file=audit.path,
                        line=line_no,
                        message=f"4pt half-step drift `{prop}: {label}` ({format_px(px_val)}).",
                        evidence=m.group(0),
                        suggestion=f"Prefer {suggest_8pt_value(px_val)} (reserve 4px for micro-gaps).",
                    )
                )

    # Pass 4 (web/JSX inline style height: '100vh')
    if audit.platform != "rn":
        for m in re.finditer(
            r"\b(?:minHeight|maxHeight|height)\s*:\s*['\"]([^'\"\n]*\b100vh\b[^'\"\n]*)['\"]",
            code_text,
            re.IGNORECASE,
        ):
            nearby = code_text[max(0, m.start() - 120) : min(len(code_text), m.end() + 140)]
            if not re.search(r"\b100[ds]vh\b", nearby, re.IGNORECASE):
                audit.findings.append(
                    Finding(
                        rule_id="viewport-100vh",
                        pass_number=4,
                        pass_name="Pass 4: PWA & Viewport",
                        severity="WARN",
                        file=audit.path,
                        line=line_number_at(code_text, m.start()),
                        message="Inline `100vh` used without `100dvh`/`100svh` fallback.",
                        evidence=m.group(0),
                        suggestion="Prefer `100dvh` (or `100svh`) to avoid mobile browser address-bar jumps.",
                    )
                )

    # Pass 5: React Native `<BlurView` and JS inline `backdropFilter`
    for bv_m in re.finditer(r"<BlurView\b", code_text):
        audit.blur_count += 1
        audit.blur_lines.append(line_number_at(code_text, bv_m.start()))
    for m in re.finditer(
        r"\b(?:Webkit)?[Bb]ackdropFilter\s*:\s*['\"]([^'\"\n]+)['\"]",
        code_text,
    ):
        val = m.group(1).strip().lower()
        if val in ("none", "initial", "unset"):
            continue
        if m.group(0).startswith("Webkit"):
            nearby = code_text[max(0, m.start() - 120) : min(len(code_text), m.end() + 120)]
            if re.search(r"\bbackdropFilter\s*:", nearby):
                continue
        audit.blur_count += 1
        audit.blur_lines.append(line_number_at(code_text, m.start()))

    if re.search(
        r"\b(?:isReduceTransparencyEnabled|ReduceTransparency|reduceTransparency|highContrast|prefers-reduced-transparency)\b",
        code_text,
    ):
        audit.has_reduced_transparency = True

    # Pass 6: RN heavy black shadow (`shadowColor: '#000'` + `shadowOpacity >= 0.5`) & inline `boxShadow`
    for m in re.finditer(
        r"\bshadowColor\s*:\s*['\"](#000(?:000)?|black)['\"]", code_text, re.IGNORECASE
    ):
        blk_start = code_text.rfind("{", 0, m.start())
        blk_end = code_text.find("}", m.end())
        block = code_text[blk_start if blk_start != -1 else max(0, m.start() - 80) : blk_end if blk_end != -1 else m.end() + 120]
        op_m = re.search(r"\bshadowOpacity\s*:\s*(0?\.\d+|1(?:\.0+)?)", block)
        if op_m and float(op_m.group(1)) >= 0.5:
            audit.findings.append(
                Finding(
                    rule_id="anti-slop-shadow",
                    pass_number=6,
                    pass_name="Pass 6: Ambient & Anti-Slop",
                    severity="WARN",
                    file=audit.path,
                    line=line_number_at(code_text, m.start()),
                    message=f"Heavy React Native black shadow (`shadowColor: {m.group(1)}`, `shadowOpacity: {op_m.group(1)}`).",
                    evidence=f"shadowColor: {m.group(1)}, shadowOpacity: {op_m.group(1)}",
                    suggestion="Lower `shadowOpacity` to `0.08–0.18` and tint `shadowColor` to your dark navy/slate canvas.",
                )
            )

    for m in re.finditer(r"\bboxShadow\s*:\s*['\"]([^'\"\n]+)['\"]", code_text):
        if _has_heavy_black_shadow(m.group(1)):
            audit.findings.append(
                Finding(
                    rule_id="anti-slop-shadow",
                    pass_number=6,
                    pass_name="Pass 6: Ambient & Anti-Slop",
                    severity="WARN",
                    file=audit.path,
                    line=line_number_at(code_text, m.start()),
                    message="Heavy opaque/black inline `boxShadow` detected.",
                    evidence=m.group(0)[:100],
                    suggestion="Use diffused, low-opacity color-tinted shadows.",
                )
            )

    # Hardcoded inline `borderRadius: N`
    for m in re.finditer(
        r"\bborder(?:TopLeft|TopRight|BottomLeft|BottomRight)?Radius\s*:\s*(\d+(?:\.\d+)?|['\"]\d+(?:\.\d+)?px['\"])",
        code_text,
    ):
        raw = m.group(1).strip("'\"")
        num_m = re.match(r"(\d+(?:\.\d+)?)", raw)
        if num_m:
            num = float(num_m.group(1))
            if num not in (0, 999, 9999):
                hardcoded_radii.append((line_number_at(code_text, m.start()), format_px(num)))

    return uses_radius_tokens, hardcoded_radii


def detect_numeric_metrics(text: str) -> Optional[int]:
    """Return 1-indexed line of first numeric KPI, timer, price, or telemetry metric, or None."""
    patterns = (
        r"\b\d+h\s*\d+m\b",  # durations like 2h 14m
        r"(?:>|['\"])\s*[$€£¥]\s?\d[\d,]*(?:\.\d+)?\s*(?:<|['\"])",  # currency figures
        r"\b\d[\d,]*(?:\.\d+)?\s*(?:km/h|mph|°C|°F|kWh|Mbps)\b",  # telemetry units
        r"\b(?:MetricDisplay|kpi[-_]?value|metric[-_]?value|stat[-_]?value|countdown|timer[-_]?value|flight[-_]?duration)\b",
    )
    earliest: Optional[int] = None
    for p in patterns:
        m = re.search(p, text)
        if m:
            ln = line_number_at(text, m.start())
            if earliest is None or ln < earliest:
                earliest = ln
    return earliest


# ---------------------------------------------------------------------------
# Full File & Project Audit Orchestration
# ---------------------------------------------------------------------------


def audit_single_file(
    fpath: Path,
    display_path: str,
    forced_platform: str,
    project_vars: dict[str, str],
    has_project_manifest: bool,
) -> FileAudit:
    raw_text = fpath.read_text(encoding="utf-8", errors="replace")
    ext = fpath.suffix.lower()
    platform = detect_file_platform(fpath, raw_text, forced_platform, has_project_manifest)

    ignored_lines = compute_ignored_lines(raw_text)
    masked_text = mask_ignored_lines(raw_text, ignored_lines)

    audit = FileAudit(
        path=display_path,
        platform=platform,
        ignored_lines=len(ignored_lines),
    )

    uses_radius_tokens = False
    hardcoded_radii: list[tuple[int, str]] = []
    file_vars: dict[str, str] = {}

    if ext in {".css", ".scss"}:
        clean_css = strip_comments_preserve_lines(
            masked_text,
            allow_line_comments=(ext == ".scss"),
            allow_html_comments=False,
        )
        file_vars = extract_css_vars(clean_css)
        r_tok, r_list = check_css_block(clean_css, audit, file_vars, project_vars)
        uses_radius_tokens |= r_tok
        hardcoded_radii.extend(r_list)
        _check_neon_purple_on_dark(clean_css, audit)
        metric_line = detect_numeric_metrics(clean_css)
        if metric_line is not None:
            audit.has_numeric_metrics = True
            audit.numeric_metrics_line = metric_line

    elif ext in {".html", ".vue", ".svelte"}:
        no_html_comments = strip_comments_preserve_lines(
            masked_text, allow_line_comments=False, allow_html_comments=True
        )
        markup_only, styles_only, scripts_only = split_tag_sections(no_html_comments)
        clean_css = strip_comments_preserve_lines(
            styles_only, allow_line_comments=False, allow_html_comments=False
        )
        file_vars = extract_css_vars(clean_css)

        if ext == ".html":
            check_html_pwa_meta(markup_only, audit)

        # Audit <style> CSS
        if clean_css.strip():
            r_tok, r_list = check_css_block(clean_css, audit, file_vars, project_vars)
            uses_radius_tokens |= r_tok
            hardcoded_radii.extend(r_list)
            _check_neon_purple_on_dark(clean_css, audit)

        # Audit inline style="..." attributes in markup
        for st_m in re.finditer(
            r"""(?<![A-Za-z0-9_-])style\s*=\s*(?:"([^"]*)"|'([^']*)')""",
            markup_only,
            re.IGNORECASE | re.DOTALL,
        ):
            inline_css = st_m.group(1) if st_m.group(1) is not None else (st_m.group(2) or "")
            if inline_css.strip():
                r_tok, r_list = check_css_block(
                    inline_css,
                    audit,
                    file_vars,
                    project_vars,
                    is_inline_attr=True,
                    base_line=line_number_at(markup_only, st_m.start()),
                )
                uses_radius_tokens |= r_tok
                hardcoded_radii.extend(r_list)

        # Audit Tailwind classes in markup
        tw_groups = extract_tailwind_class_groups(markup_only, ext)
        r_tok, r_list = check_tailwind_groups(tw_groups, audit, file_vars, project_vars)
        uses_radius_tokens |= r_tok
        hardcoded_radii.extend(r_list)
        if not any(f.rule_id == "anti-slop-neon" for f in audit.findings):
            _check_neon_purple_on_dark(markup_only, audit)

        # Check tabular-nums / metrics across markup + styles
        if re.search(r"\btabular-nums\b", markup_only):
            audit.has_tabular_nums = True
        metric_line = detect_numeric_metrics(markup_only)
        if metric_line is not None:
            audit.has_numeric_metrics = True
            audit.numeric_metrics_line = metric_line

        # For Vue/Svelte <script>, check inline RN/JS styles only if needed
        if ext in {".vue", ".svelte"} and scripts_only.strip():
            clean_script = strip_comments_preserve_lines(
                scripts_only, allow_line_comments=True, allow_html_comments=False
            )
            if re.search(r"\btabular-nums\b", clean_script):
                audit.has_tabular_nums = True

    elif ext == ".dart":
        clean_dart = strip_comments_preserve_lines(
            masked_text, allow_line_comments=True, allow_html_comments=False
        )
        r_tok, r_list = check_flutter_dart(clean_dart, audit)
        uses_radius_tokens |= r_tok
        hardcoded_radii.extend(r_list)
        metric_line = detect_numeric_metrics(clean_dart)
        if metric_line is not None:
            audit.has_numeric_metrics = True
            audit.numeric_metrics_line = metric_line

    else:
        # .tsx, .jsx, .ts, .js
        clean_js = strip_comments_preserve_lines(
            masked_text, allow_line_comments=True, allow_html_comments=False
        )
        r_tok, r_list = check_js_rn_styles(clean_js, audit, file_vars, project_vars)
        uses_radius_tokens |= r_tok
        hardcoded_radii.extend(r_list)

        if platform != "rn":
            tw_groups = extract_tailwind_class_groups(clean_js, ext)
            r_tok2, r_list2 = check_tailwind_groups(tw_groups, audit, file_vars, project_vars)
            uses_radius_tokens |= r_tok2
            hardcoded_radii.extend(r_list2)
            _check_neon_purple_on_dark(clean_js, audit)

        metric_line = detect_numeric_metrics(clean_js)
        if metric_line is not None:
            audit.has_numeric_metrics = True
            audit.numeric_metrics_line = metric_line

    # Finalize per-file font-size check (Pass 3)
    ordered_sizes = sorted(
        audit.font_size_lines.keys(),
        key=lambda sz: min(audit.font_size_lines[sz]),
    )
    audit.distinct_font_sizes = ordered_sizes
    size_count = len(ordered_sizes)
    if size_count > 5:
        sixth_line = min(audit.font_size_lines[ordered_sizes[5]])
        audit.findings.append(
            Finding(
                rule_id="font-size-count",
                pass_number=3,
                pass_name="Pass 3: Type Scale",
                severity="ERROR",
                file=audit.path,
                line=sixth_line,
                message=f"Type scale sprawl: {size_count} distinct font sizes detected (max 4 recommended; >5 is an error).",
                evidence=", ".join(ordered_sizes),
                suggestion="Consolidate to 4 semantic roles: Display (36–48px), Heading (18–22px), Body (14–16px), Caption (11–12px).",
            )
        )
    elif size_count == 5:
        fifth_line = min(audit.font_size_lines[ordered_sizes[4]])
        audit.findings.append(
            Finding(
                rule_id="font-size-count",
                pass_number=3,
                pass_name="Pass 3: Type Scale",
                severity="WARN",
                file=audit.path,
                line=fifth_line,
                message=f"5 distinct font sizes detected (target <= 4 semantic roles).",
                evidence=", ".join(ordered_sizes),
                suggestion="Merge the 5th size into Display, Heading, Body, or Caption unless a strict design system requires it.",
            )
        )

    # Finalize per-file blur budget (Pass 5)
    audit.blur_lines.sort()
    if audit.blur_count > 4:
        budget_line = audit.blur_lines[4] if len(audit.blur_lines) > 4 else (audit.blur_lines[0] if audit.blur_lines else 1)
        audit.findings.append(
            Finding(
                rule_id="glass-blur-budget",
                pass_number=5,
                pass_name="Pass 5: Layered Glass",
                severity="WARN",
                file=audit.path,
                line=budget_line,
                message=f"{audit.blur_count} active glass blur surfaces/rules in one file (>4 risks mobile GPU frame drops).",
                evidence=f"{audit.blur_count} blur layers",
                suggestion="Restrict live blur to 2–3 key floating layers (status pill, floating bar, primary sheet); use translucent solid fills elsewhere.",
            )
        )

    # Finalize hardcoded border-radius sprawl (Pass 6 / Anti-Slop)
    distinct_radii = sorted({r for _, r in hardcoded_radii})
    audit.hardcoded_radii = distinct_radii
    if len(distinct_radii) >= 5 or (not uses_radius_tokens and len(hardcoded_radii) >= 8):
        first_line = hardcoded_radii[0][0]
        audit.findings.append(
            Finding(
                rule_id="anti-slop-radius",
                pass_number=6,
                pass_name="Pass 6: Ambient & Anti-Slop",
                severity="INFO",
                file=audit.path,
                line=first_line,
                message=f"Excessive hardcoded border-radius values ({len(distinct_radii)} distinct sizes across {len(hardcoded_radii)} declarations) without radius tokens.",
                evidence=", ".join(distinct_radii[:8]),
                suggestion="Standardize on concentric radius tokens (`R_outer = R_inner + padding`: `--radius-sm` 8px, `--radius-md` 16px, `--radius-lg` 24px, `--radius-xl` 32px).",
            )
        )

    return audit


def finalize_cross_file_checks(audits: list[FileAudit]) -> None:
    """Run checks that benefit from project-wide awareness (fallbacks & tabular-nums)."""
    project_has_reduced_transparency = any(a.has_reduced_transparency for a in audits)
    project_has_tabular_nums = any(a.has_tabular_nums for a in audits)

    for audit in audits:
        # Pass 5: Missing reduced-transparency / high-contrast fallback when glass blur is used
        if audit.blur_count > 0 and not (audit.has_reduced_transparency or project_has_reduced_transparency):
            if audit.platform == "flutter":
                hint = "Check `MediaQuery.highContrastOf(context)` and provide a high-opacity fallback surface."
            elif audit.platform == "rn":
                hint = "Check `AccessibilityInfo.isReduceTransparencyEnabled()` (and Android fallback) with a higher-opacity fill."
            else:
                hint = "Add `@media (prefers-reduced-transparency: reduce)` (or Tailwind `contrast-more:`) increasing surface opacity and disabling blur."
            first_blur_line = audit.blur_lines[0] if audit.blur_lines else 1
            audit.findings.append(
                Finding(
                    rule_id="glass-reduced-transparency",
                    pass_number=5,
                    pass_name="Pass 5: Layered Glass",
                    severity="WARN",
                    file=audit.path,
                    line=first_blur_line,
                    message=f"Glass blur used ({audit.blur_count} layer(s)) without a reduced-transparency / high-contrast fallback.",
                    evidence=f"platform={audit.platform}, blurs={audit.blur_count}",
                    suggestion=hint,
                )
            )

        # Pass 3: Advisory tabular-nums check when numeric KPIs/timers/metrics appear
        if audit.has_numeric_metrics and not (audit.has_tabular_nums or project_has_tabular_nums):
            if audit.platform == "flutter":
                hint = "Add `fontFeatures: [FontFeature.tabularFigures()]` on numeric metrics and timers."
            elif audit.platform == "rn":
                hint = "Add `fontVariant: ['tabular-nums']` to numeric metric styles."
            else:
                hint = "Apply `font-variant-numeric: tabular-nums` (or Tailwind `tabular-nums`) to numeric metrics, timers, and prices."
            audit.findings.append(
                Finding(
                    rule_id="tabular-nums",
                    pass_number=3,
                    pass_name="Pass 3: Type Scale",
                    severity="INFO",
                    file=audit.path,
                    line=audit.numeric_metrics_line,
                    message="Numeric metrics/timers detected without `tabular-nums` / `tabularFigures` alignment.",
                    evidence="Numeric KPI/timer pattern found",
                    suggestion=hint,
                )
            )

    for audit in audits:
        audit.findings.sort(key=lambda f: (f.pass_number, f.line, f.rule_id))


# ---------------------------------------------------------------------------
# Scoring & Reporting
# ---------------------------------------------------------------------------


def compute_score(audits: list[FileAudit]) -> tuple[int, dict[str, int]]:
    """
    Compute deterministic 0-100 composite Polish Score and per-category deductions.
    """
    all_findings = [f for a in audits for f in a.findings]

    d_type_err = min(25, 15 * sum(1 for f in all_findings if f.rule_id == "font-size-count" and f.severity == "ERROR"))
    d_type_warn = min(12, 6 * sum(1 for f in all_findings if f.rule_id == "font-size-count" and f.severity == "WARN"))
    d_tabular = min(2, 2 * sum(1 for f in all_findings if f.rule_id == "tabular-nums"))
    d_pass3 = d_type_err + d_type_warn + d_tabular

    d_space_err = min(25, 4 * sum(1 for f in all_findings if f.rule_id == "spacing-grid" and f.severity == "ERROR"))
    d_space_warn = min(
        10,
        2
        * sum(
            1
            for f in all_findings
            if (f.rule_id == "spacing-grid-halfstep")
            or (f.rule_id == "spacing-grid" and f.severity == "WARN")
        ),
    )
    d_pass2 = d_space_err + d_space_warn

    d_vp_fit = min(6, 6 * sum(1 for f in all_findings if f.rule_id == "pwa-viewport-fit"))
    d_theme = min(4, 4 * sum(1 for f in all_findings if f.rule_id == "pwa-theme-color"))
    vh_files = {f.file for f in all_findings if f.rule_id == "viewport-100vh"}
    d_vh = min(10, 5 * len(vh_files))
    d_pass4 = d_vp_fit + d_theme + d_vh

    d_glass_rt = min(8, 8 * sum(1 for f in all_findings if f.rule_id == "glass-reduced-transparency"))
    d_glass_budget = min(10, 6 * sum(1 for f in all_findings if f.rule_id == "glass-blur-budget"))
    d_pass5 = d_glass_rt + d_glass_budget

    d_shadow = min(10, 4 * sum(1 for f in all_findings if f.rule_id == "anti-slop-shadow"))
    d_grad_warn = min(6, 4 * sum(1 for f in all_findings if f.rule_id == "anti-slop-gradient-text" and f.severity == "WARN"))
    d_slop_info = min(
        6,
        2
        * sum(
            1
            for f in all_findings
            if f.rule_id in {"anti-slop-neon", "anti-slop-radius"}
            or (f.rule_id == "anti-slop-gradient-text" and f.severity == "INFO")
        ),
    )
    d_pass6 = d_shadow + d_grad_warn + d_slop_info

    deductions = {
        "pass_2_spacing_grid": d_pass2,
        "pass_3_type_scale": d_pass3,
        "pass_4_pwa_viewport": d_pass4,
        "pass_5_layered_glass": d_pass5,
        "pass_6_anti_slop": d_pass6,
    }
    total_deduction = sum(deductions.values())
    score = max(0, min(100, 100 - total_deduction))
    return score, deductions


def score_grade(score: int) -> str:
    if score >= 90:
        return "A (Polished)"
    if score >= 80:
        return "B (Good — Minor Drift)"
    if score >= 65:
        return "C (Needs Polish)"
    if score >= 50:
        return "D (Unpolished)"
    return "F (Major Violations)"


def build_pass_summary(audits: list[FileAudit], deductions: dict[str, int]) -> list[dict[str, object]]:
    all_findings = [f for a in audits for f in a.findings]
    specs = [
        (2, "Pass 2: 8-Point Grid", "pass_2_spacing_grid"),
        (3, "Pass 3: Type Scale", "pass_3_type_scale"),
        (4, "Pass 4: PWA & Viewport", "pass_4_pwa_viewport"),
        (5, "Pass 5: Layered Glass", "pass_5_layered_glass"),
        (6, "Pass 6: Ambient & Anti-Slop", "pass_6_anti_slop"),
    ]
    rows: list[dict[str, object]] = []
    for pnum, pname, dkey in specs:
        pf = [f for f in all_findings if f.pass_number == pnum]
        errs = sum(1 for f in pf if f.severity == "ERROR")
        warns = sum(1 for f in pf if f.severity == "WARN")
        infos = sum(1 for f in pf if f.severity == "INFO")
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
                "pass_number": pnum,
                "pass_name": pname,
                "status": status,
                "errors": errs,
                "warnings": warns,
                "infos": infos,
                "deduction": deductions[dkey],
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
        "checks": build_pass_summary(audits, deductions),
        "files": [
            {
                "path": a.path,
                "platform": a.platform,
                "distinct_font_sizes": a.distinct_font_sizes,
                "distinct_font_size_count": len(a.distinct_font_sizes),
                "has_tabular_nums": a.has_tabular_nums,
                "spacing_checked": a.spacing_checked,
                "spacing_errors": a.spacing_errors,
                "spacing_warnings": a.spacing_warnings,
                "blur_count": a.blur_count,
                "has_reduced_transparency": a.has_reduced_transparency,
                "hardcoded_radii": a.hardcoded_radii,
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
    rows = build_pass_summary(audits, deductions)

    lines: list[str] = []
    lines.append("# UI/UX Polish Token Audit Report")
    lines.append("")
    lines.append(f"- **Target:** `{target_str}`")
    lines.append(f"- **Platform(s):** `{platforms}` (arg: `{platform_arg}`)")
    lines.append(f"- **Files Scanned:** {len(audits)}")
    lines.append(f"- **Polish Score:** **{score} / 100** — {score_grade(score)}")
    lines.append(
        f"- **Totals:** {errors} error(s), {warnings} warning(s), {infos} info(s)"
        + (" (`--strict` enabled)" if strict else "")
    )
    lines.append("")

    if not audits:
        lines.append("_No supported UI files found under target._")
        return "\n".join(lines)

    lines.append("## Pass Summary")
    lines.append("")
    lines.append("| Pass | Status | Errors | Warnings | Info | Deduction |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: |")
    for r in rows:
        lines.append(
            f"| {r['pass_name']} | **{r['status']}** | {r['errors']} | {r['warnings']} | {r['infos']} | -{r['deduction']} |"
        )
    lines.append("")

    lines.append("## Per-File Metrics")
    lines.append("")
    lines.append("| File | Platform | Font Sizes | Spacing Checked | Blur Layers | Reduced-Transparency |")
    lines.append("| :--- | :---: | :---: | :---: | :---: | :---: |")
    for a in audits:
        fs_count = len(a.distinct_font_sizes)
        fs_preview = ", ".join(a.distinct_font_sizes[:6])
        if fs_count > 6:
            fs_preview += f", +{fs_count - 6} more"
        fs_badge = f"{fs_count} ({fs_preview})" if fs_count else "0"
        rt_str = "yes" if a.has_reduced_transparency else ("n/a" if a.blur_count == 0 else "missing")
        lines.append(
            f"| `{a.path}` | `{a.platform}` | {fs_badge} | {a.spacing_checked} | {a.blur_count} | {rt_str} |"
        )
    lines.append("")

    if all_findings:
        lines.append("## Findings")
        lines.append("")
        lines.append("| Location | Severity | Rule | Details & Fix |")
        lines.append("| :--- | :---: | :--- | :--- |")
        for f in all_findings:
            loc = f"`{f.file}:{f.line}`"
            detail = f"{f.message}"
            if f.suggestion:
                detail += f" _Fix: {f.suggestion}_"
            detail = detail.replace("|", "\\|").replace("\n", " ")
            lines.append(f"| {loc} | **{f.severity}** | `{f.rule_id}` | {detail} |")
        lines.append("")
    else:
        lines.append("## Findings")
        lines.append("")
        lines.append("All automated UI/UX Polish guardrails passed cleanly.")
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
        "Escape hatch (polish-ignore):\n"
        "  Exclude intentional baseline/demo code from checks with:\n"
        "    - Inline:  font-size: 13px; /* polish-ignore */   or   // polish-ignore\n"
        "    - Next/Block: /* polish-ignore */ directly above a declaration or `{ ... }` block\n"
        "    - Range:   /* polish-ignore-start */ ... /* polish-ignore-end */\n"
        "               // polish-ignore-start    ... // polish-ignore-end\n"
        "               <!-- polish-ignore-start --> ... <!-- polish-ignore-end -->\n\n"
        "Exit codes:\n"
        "  0  No errors (and no warnings when --strict is set)\n"
        "  1  Errors found (or warnings found when --strict is set)\n"
        "  2  Invalid CLI arguments or missing/unreadable target path\n"
    )
    parser = argparse.ArgumentParser(
        prog="audit_ui_tokens.py",
        description="Audit Web, PWA, React/Tailwind, Flutter, and React Native UI files against the 6-Pass UI/UX Polish workflow.",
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

    # Pre-scan CSS custom properties and PWA manifest presence across target directory
    project_vars: dict[str, str] = {}
    has_project_manifest = False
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
        if fpath.suffix.lower() in {".css", ".scss", ".html"}:
            try:
                raw = fpath.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            masked = mask_ignored_lines(raw, compute_ignored_lines(raw))
            if fpath.suffix.lower() == ".html":
                _, styles_only, _ = split_tag_sections(masked)
                css_buf = strip_comments_preserve_lines(styles_only, allow_line_comments=False)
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
        print(render_json_report(args.target, args.platform, args.strict, audits, score, deductions))
    else:
        print(render_markdown_report(args.target, args.platform, args.strict, audits, score, deductions))

    all_findings = [f for a in audits for f in a.findings]
    has_errors = any(f.severity == "ERROR" for f in all_findings)
    has_warnings = any(f.severity == "WARN" for f in all_findings)

    if has_errors or (args.strict and has_warnings):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
