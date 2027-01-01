#!/usr/bin/env python3
"""
UI Page Transitions Auditor CLI (zero external dependencies, Python 3 stdlib).

Audits Web, MPA, SPA, React/Next.js, Astro, Vue, and Svelte page-transition files
against the 7 production guardrails in ui-page-transitions:
  - pt-reduced-motion   : prefers-reduced-motion / useReducedMotion guard
  - pt-vt-fallback      : document.startViewTransition feature detection
  - pt-focus-routing    : programmatic focus routing after SPA route swap
  - pt-duration-budget  : route transition timing ceiling (<= 950ms WARN, > 1200ms ERROR)
  - pt-layout-thrash    : compositor-only properties (no transition: all or width/height/top/left)
  - pt-overlay-cleanup  : non-blocking pointer-events: none / finally idle teardown on curtains
  - pt-svg-filter-guard : transient Liquid Type SVG filter cleanup & reduced-motion bypass

Escape hatches:
  - Inline : /* transition-ignore */  or  // transition-ignore
  - Range  : /* transition-ignore-start */ ... /* transition-ignore-end */
             (also supported with // and <!-- ... --> comments)

Exit codes:
  0 = pass (or warnings only without --strict)
  1 = errors found (or warnings found with --strict)
  2 = invalid arguments or missing target path
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, List, Set, Tuple

VERSION = "1.0.0"

SCAN_EXTS = {".css", ".scss", ".html", ".htm", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".astro", ".vue", ".svelte"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".svelte-kit", ".astro", "__pycache__", ".dart_tool"}

LAYOUT_PROPS = {"width", "height", "top", "left", "right", "bottom", "margin", "margin-top", "margin-left", "padding", "padding-top", "padding-left", "font-size"}

RULE_CAPS = {
    "pt-reduced-motion": 20,
    "pt-vt-fallback": 20,
    "pt-focus-routing": 15,
    "pt-duration-budget": 15,
    "pt-layout-thrash": 15,
    "pt-overlay-cleanup": 10,
    "pt-svg-filter-guard": 5,
}


@dataclass
class Finding:
    rule: str
    severity: str  # ERROR | WARN
    file: str
    line: int
    message: str


def parse_ignored_lines(lines: List[str]) -> Set[int]:
    ignored: Set[int] = set()
    in_range = False
    for idx, line in enumerate(lines, start=1):
        low = line.lower()
        if "transition-ignore-start" in low:
            in_range = True
            ignored.add(idx)
            continue
        if "transition-ignore-end" in low:
            ignored.add(idx)
            in_range = False
            continue
        if in_range or "transition-ignore" in low:
            ignored.add(idx)
    return ignored


def strip_comments_preserving_lines(text: str) -> str:
    """Replace block/HTML comments with same-line-count spaces to avoid false positives in comments."""
    def _blank(match: re.Match[str]) -> str:
        return "\n" * match.group(0).count("\n")

    out = re.sub(r"/\*[\s\S]*?\*/", _blank, text)
    out = re.sub(r"<!--[\s\S]*?-->", _blank, out)
    # Strip full-line // comments only (preserve URLs like https://)
    out = re.sub(r"(?m)^\s*//.*$", "", out)
    return out


def detect_platform(path: Path, text: str, arg_platform: str) -> str:
    if arg_platform != "auto":
        return arg_platform
    ext = path.suffix.lower()
    if ext == ".astro" or "astro:transitions" in text:
        return "astro"
    if ext in {".tsx", ".jsx"}:
        if "next/navigation" in text or '"use client"' in text or "'use client'" in text:
            return "next"
        return "react"
    if "@view-transition" in text and "startViewTransition" not in text:
        return "mpa"
    return "spa"


def collect_files(target: Path) -> List[Path]:
    if target.is_file():
        return [target] if target.suffix.lower() in SCAN_EXTS else []
    files: List[Path] = []
    for root, dirs, filenames in os.walk(target):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(filenames):
            p = Path(root) / name
            if p.suffix.lower() in SCAN_EXTS:
                files.append(p)
    return files


def extract_css_vars(clean_text: str) -> Dict[str, float]:
    """Extract millisecond numeric values from --pt-duration-* custom properties."""
    vals: Dict[str, float] = {}
    for m in re.finditer(r"(--[a-zA-Z0-9_-]+)\s*:\s*([0-9.]+)(ms|s)\b", clean_text):
        name, num, unit = m.group(1), float(m.group(2)), m.group(3)
        vals[name] = num * 1000.0 if unit == "s" else num
    return vals


def audit_file(path: Path, rel_name: str, platform_arg: str) -> Tuple[List[Finding], Dict[str, object]]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    raw_lines = raw.splitlines()
    ignored = parse_ignored_lines(raw_lines)
    clean = strip_comments_preserving_lines(raw)
    clean_lines = clean.splitlines()
    platform = detect_platform(path, clean, platform_arg)
    css_vars = extract_css_vars(clean)

    findings: List[Finding] = []

    has_vt_css = bool(re.search(r"@view-transition|::view-transition", clean))
    has_vt_js = bool(re.search(r"\bstartViewTransition\b", clean))
    has_overlay = bool(re.search(r"\bpt-overlay\b|data-transition|runCurtainTransition|PageTransitionProvider", clean))
    has_svg_liquid = bool(re.search(r"feDisplacementMap|feTurbulence", clean))
    has_page_transition = has_vt_css or has_vt_js or has_overlay or has_svg_liquid

    has_reduced_motion = bool(
        re.search(
            r"prefers-reduced-motion|useReducedMotion|prefersReducedMotion|reducedMotion|motion-reduce",
            clean,
        )
    )
    has_focus_routing = bool(
        re.search(r"\.focus\s*\(|focusIncomingHeading|data-pt-focus-target|tabIndex\s*=\s*\{?\s*-1|tabindex\s*=\s*[\"']-1[\"']", clean)
    )

    max_duration_ms = 0.0

    # 1. pt-reduced-motion
    if has_page_transition and not has_reduced_motion:
        first_line = 1
        for i, line in enumerate(clean_lines, start=1):
            if i not in ignored and re.search(r"@view-transition|::view-transition|startViewTransition|pt-overlay|feDisplacementMap", line):
                first_line = i
                break
        if first_line not in ignored:
            findings.append(
                Finding(
                    rule="pt-reduced-motion",
                    severity="ERROR",
                    file=rel_name,
                    line=first_line,
                    message="Page transition code found without a prefers-reduced-motion / useReducedMotion fallback.",
                )
            )

    # 2. pt-vt-fallback
    if has_vt_js:
        # Check whether startViewTransition is feature-detected anywhere in the file
        has_guard = bool(
            re.search(
                r"!\s*document\.startViewTransition|document\.startViewTransition\s*\?\.|['\"]startViewTransition['\"]\s+in\s+document|(?:const|let|var)\s+(\w+)\s*=[\s\S]{0,260}\bstartViewTransition\b[\s\S]{0,160}if\s*\(\s*!\s*\1\s*\)|if\s*\(\s*document\.startViewTransition\s*\)|typeof\s+document\.startViewTransition",
                clean,
            )
        )
        if not has_guard:
            for i, line in enumerate(clean_lines, start=1):
                if i not in ignored and "startViewTransition" in line:
                    findings.append(
                        Finding(
                            rule="pt-vt-fallback",
                            severity="ERROR",
                            file=rel_name,
                            line=i,
                            message="document.startViewTransition called without feature detection fallback (if (!document.startViewTransition)).",
                        )
                    )
                    break

    # 3. pt-focus-routing (JS/TS/TSX/HTML/Astro/Vue/Svelte SPA route transitions)
    is_scripted = path.suffix.lower() in {".js", ".mjs", ".ts", ".tsx", ".jsx", ".html", ".htm", ".astro", ".vue", ".svelte"}
    if is_scripted and (has_vt_js or bool(re.search(r"runCurtainTransition|PageTransitionProvider|astro:after-swap|onNavigate", clean))):
        if not has_focus_routing:
            first_line = 1
            for i, line in enumerate(clean_lines, start=1):
                if i not in ignored and re.search(r"startViewTransition|runCurtainTransition|PageTransitionProvider|astro:after-swap|onNavigate", line):
                    first_line = i
                    break
            if first_line not in ignored:
                findings.append(
                    Finding(
                        rule="pt-focus-routing",
                        severity="WARN",
                        file=rel_name,
                        line=first_line,
                        message="SPA page transition handler lacks programmatic focus routing (e.g. target.focus() on incoming h1[tabindex='-1']).",
                    )
                )

    # 4. pt-duration-budget & 5. pt-layout-thrash (line-by-line inspection)
    in_keyframes = False
    kf_depth = 0
    for i, line in enumerate(clean_lines, start=1):
        if i in ignored:
            continue

        # Track @keyframes blocks
        if re.search(r"@keyframes\b", line):
            in_keyframes = True
            kf_depth = line.count("{") - line.count("}")
        elif in_keyframes:
            kf_depth += line.count("{") - line.count("}")
            if kf_depth <= 0:
                in_keyframes = False
                kf_depth = 0

        # Layout thrash in transition: all / transition-all
        if re.search(r"\btransition\s*:\s*all\b|\btransition-all\b", line):
            findings.append(
                Finding(
                    rule="pt-layout-thrash",
                    severity="WARN",
                    file=rel_name,
                    line=i,
                    message="Avoid 'transition: all' / 'transition-all'; explicitly transition compositor-only properties (transform, opacity, clip-path).",
                )
            )

        # Layout thrash in CSS transition-property / transition shorthand
        m_trans = re.search(r"\btransition(?:-property)?\s*:\s*([^;}{]+)", line)
        if m_trans:
            prop_chunk = m_trans.group(1)
            for prop in LAYOUT_PROPS:
                if re.search(rf"(?<![a-zA-Z0-9_-]){re.escape(prop)}(?![a-zA-Z0-9_-])", prop_chunk):
                    findings.append(
                        Finding(
                            rule="pt-layout-thrash",
                            severity="ERROR",
                            file=rel_name,
                            line=i,
                            message=f"Transition animates layout-thrashing property '{prop}'; use transform/clip-path/opacity instead.",
                        )
                    )
                    break

        # Layout thrash inside @keyframes
        if in_keyframes:
            for prop in LAYOUT_PROPS:
                if re.search(rf"(?<![a-zA-Z0-9_-]){re.escape(prop)}\s*:", line):
                    findings.append(
                        Finding(
                            rule="pt-layout-thrash",
                            severity="ERROR",
                            file=rel_name,
                            line=i,
                            message=f"@keyframes animates layout-thrashing property '{prop}'; use transform/clip-path/opacity instead.",
                        )
                    )
                    break

        # Duration checks on transition/animation declarations & WAAPI/curtain JS budgets
        if re.search(r"(?:animation|transition)(?:-duration)?\s*:|--pt-duration-(?!reduced)|duration\s*:\s*[0-9]", line):
            # Resolve direct ms/s literals
            for m_dur in re.finditer(r"(?<![a-zA-Z0-9_-])([0-9]+(?:\.[0-9]+)?)(ms|s)\b", line):
                ms = float(m_dur.group(1)) * (1000.0 if m_dur.group(2) == "s" else 1.0)
                if ms > max_duration_ms:
                    max_duration_ms = ms
                if ms > 1200.0:
                    findings.append(
                        Finding(
                            rule="pt-duration-budget",
                            severity="ERROR",
                            file=rel_name,
                            line=i,
                            message=f"Page transition duration {int(ms)}ms exceeds hard 1200ms ceiling (keep route swaps <= 900ms).",
                        )
                    )
                elif ms > 950.0:
                    findings.append(
                        Finding(
                            rule="pt-duration-budget",
                            severity="WARN",
                            file=rel_name,
                            line=i,
                            message=f"Page transition duration {int(ms)}ms exceeds 950ms editorial budget (target 480ms–900ms).",
                        )
                    )

            # Resolve numeric JS `duration: 1400` in WAAPI / JS configs (ignore small 0-1s floats unless > 1.2)
            for m_js_dur in re.finditer(r"\bduration\s*:\s*([0-9]+)\b", line):
                ms = float(m_js_dur.group(1))
                if ms > max_duration_ms:
                    max_duration_ms = ms
                if ms > 1200.0:
                    findings.append(
                        Finding(
                            rule="pt-duration-budget",
                            severity="ERROR",
                            file=rel_name,
                            line=i,
                            message=f"JS transition duration {int(ms)}ms exceeds hard 1200ms ceiling (keep route swaps <= 900ms).",
                        )
                    )
                elif ms > 950.0:
                    findings.append(
                        Finding(
                            rule="pt-duration-budget",
                            severity="WARN",
                            file=rel_name,
                            line=i,
                            message=f"JS transition duration {int(ms)}ms exceeds 950ms editorial budget (target 480ms–900ms).",
                        )
                    )

            # Resolve CSS var(--pt-duration-*) references
            for m_var in re.finditer(r"var\(\s*(--pt-duration-[a-zA-Z0-9_-]+)\s*\)", line):
                ms = css_vars.get(m_var.group(1), 0.0)
                if ms > max_duration_ms:
                    max_duration_ms = ms

    # 6. pt-overlay-cleanup
    if has_overlay:
        has_nonblocking_rest = bool(re.search(r"pointer-events\s*:\s*none|pointerEvents\s*:\s*.*['\"]none['\"]", clean))
        has_teardown = bool(re.search(r"\bfinally\b|data-state\s*=\s*['\"]idle['\"]|dataset\.state\s*=\s*['\"]idle['\"]|setCurtainState\(['\"]idle['\"]\)", clean))
        if not has_nonblocking_rest:
            findings.append(
                Finding(
                    rule="pt-overlay-cleanup",
                    severity="WARN",
                    file=rel_name,
                    line=1,
                    message="Transition overlay detected without 'pointer-events: none' rest state; risk of blocking clicks.",
                )
            )
        elif is_scripted and not has_teardown:
            findings.append(
                Finding(
                    rule="pt-overlay-cleanup",
                    severity="WARN",
                    file=rel_name,
                    line=1,
                    message="Scripted curtain overlay lacks a finally/idle cleanup block to guarantee non-blocking teardown on abort or error.",
                )
            )

    # 7. pt-svg-filter-guard (Liquid Type)
    if has_svg_liquid:
        has_filter_reset = bool(re.search(r"filter\s*=\s*['\"]none['\"]|filter\s*:\s*none|setAttribute\(\s*['\"]scale['\"]\s*,\s*['\"]0['\"]", clean))
        if not (has_reduced_motion and has_filter_reset):
            first_line = 1
            for i, line in enumerate(clean_lines, start=1):
                if i not in ignored and re.search(r"feDisplacementMap|feTurbulence", line):
                    first_line = i
                    break
            if first_line not in ignored:
                findings.append(
                    Finding(
                        rule="pt-svg-filter-guard",
                        severity="WARN",
                        file=rel_name,
                        line=first_line,
                        message="SVG displacement filter (Liquid Type) should detach at rest (filter = 'none', scale = '0') and bypass under prefers-reduced-motion.",
                    )
                )

    metrics = {
        "file": rel_name,
        "platform": platform,
        "has_transitions": has_page_transition,
        "max_duration_ms": int(max_duration_ms),
        "reduced_motion": has_reduced_motion,
        "focus_routing": has_focus_routing,
    }
    return findings, metrics


def compute_score(findings: List[Finding]) -> Tuple[int, Dict[str, int]]:
    deductions: Dict[str, int] = {k: 0 for k in RULE_CAPS}
    for f in findings:
        cost = 10 if f.severity == "ERROR" else 5
        if f.rule == "pt-reduced-motion":
            cost = 20
        elif f.rule == "pt-vt-fallback":
            cost = 20
        elif f.rule == "pt-focus-routing":
            cost = 15
        elif f.rule == "pt-svg-filter-guard":
            cost = 5
        deductions[f.rule] = min(RULE_CAPS[f.rule], deductions[f.rule] + cost)
    score = max(0, 100 - sum(deductions.values()))
    return score, deductions


def render_markdown(target: str, platform_arg: str, strict: bool, files_metrics: List[Dict[str, object]], findings: List[Finding], score: int, deductions: Dict[str, int]) -> str:
    errors = sum(1 for f in findings if f.severity == "ERROR")
    warns = sum(1 for f in findings if f.severity == "WARN")
    grade = "A (Ready)" if score >= 90 and errors == 0 else "B (Acceptable)" if score >= 85 and errors == 0 else "C (Needs Fixes)" if score >= 70 else "F (Blocked)"
    platforms = sorted({str(m["platform"]) for m in files_metrics}) or [platform_arg]

    lines = [
        "# UI Page Transitions Audit Report",
        "",
        f"- **Target:** `{target}`",
        f"- **Platform(s):** `{', '.join(platforms)}` (arg: `{platform_arg}`)",
        f"- **Files Scanned:** {len(files_metrics)}",
        f"- **Transition Score:** **{score} / 100** (target >= 85) — {grade}",
        f"- **Totals:** {errors} error(s), {warns} warning(s){' (`--strict` enabled)' if strict else ''}",
        "",
        "## Rule Summary",
        "",
        "| Rule | Status | Errors | Warnings | Deduction |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ]

    for rule in RULE_CAPS:
        r_err = sum(1 for f in findings if f.rule == rule and f.severity == "ERROR")
        r_warn = sum(1 for f in findings if f.rule == rule and f.severity == "WARN")
        status = "**FAIL**" if r_err else ("WARN" if r_warn else "**PASS**")
        lines.append(f"| `{rule}` | {status} | {r_err} | {r_warn} | -{deductions[rule]} |")

    lines += [
        "",
        "## Per-File Metrics",
        "",
        "| File | Platform | Page Transitions | Max Duration | Reduced Motion | Focus Routing |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for m in files_metrics:
        dur = f"{m['max_duration_ms']}ms" if m["max_duration_ms"] else "—"
        lines.append(
            f"| `{m['file']}` | `{m['platform']}` | {'yes' if m['has_transitions'] else 'no'} | {dur} | "
            f"{'yes' if m['reduced_motion'] else 'no'} | {'yes' if m['focus_routing'] else 'no'} |"
        )

    lines += ["", "## Findings", ""]
    if not findings:
        lines.append("All automated UI Page Transitions guardrails passed cleanly.")
    else:
        for f in findings:
            lines.append(f"- **[{f.severity}]** `{f.rule}` at `{f.file}:{f.line}` — {f.message}")

    return "\n".join(lines)


def main(argv: List[str]) -> int:
    parser = argparse.ArgumentParser(
        prog="audit_transitions.py",
        description="Audit website page transitions against ui-page-transitions performance, fallback, and accessibility guardrails.",
    )
    parser.add_argument("target", nargs="?", help="File or directory to audit")
    parser.add_argument("--platform", choices=["auto", "mpa", "spa", "react", "next", "astro"], default="auto")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on warnings as well as errors")
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    args = parser.parse_args(argv)

    if not args.target:
        parser.print_usage(sys.stderr)
        print("Error: target file or directory is required.", file=sys.stderr)
        return 2

    target_path = Path(args.target)
    if not target_path.exists():
        print(f"Error: target path does not exist: {target_path}", file=sys.stderr)
        return 2

    files = collect_files(target_path)
    all_findings: List[Finding] = []
    all_metrics: List[Dict[str, object]] = []

    for fpath in files:
        rel = fpath.name if target_path.is_file() else str(fpath.relative_to(target_path))
        findings, metrics = audit_file(fpath, rel, args.platform)
        all_findings.extend(findings)
        all_metrics.append(metrics)

    score, deductions = compute_score(all_findings)
    errors = sum(1 for f in all_findings if f.severity == "ERROR")
    warnings = sum(1 for f in all_findings if f.severity == "WARN")

    if args.format == "json":
        payload = {
            "version": VERSION,
            "target": str(target_path),
            "platform": args.platform,
            "strict": args.strict,
            "score": score,
            "errors": errors,
            "warnings": warnings,
            "deductions": deductions,
            "files": all_metrics,
            "findings": [asdict(f) for f in all_findings],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(render_markdown(str(target_path), args.platform, args.strict, all_metrics, all_findings, score, deductions))

    if errors > 0 or (args.strict and warnings > 0):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
