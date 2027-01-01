#!/usr/bin/env bash
set -euo pipefail

# Installer for ui-ux-polish + ui-motion-craft
# Compatible with macOS (Bash 3.2+) and Linux for Claude Code, OpenAI Codex, and Google Antigravity.

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILLS="ui-ux-polish ui-motion-craft ui-page-transitions"

MODE="global"
METHOD="symlink"
TARGET_PROJECT=""
ACTION="install"

usage() {
  cat <<'EOF'
Usage: ./install.sh [options]

Options:
  --global               Install for current user (~/.claude/skills, ~/.agents/skills, ~/.gemini/...) [default]
  --project <dir>        Install inside a specific Git/app repository (.agents/skills + .claude/skills)
  --copy                 Copy directories instead of creating symlinks
  --uninstall            Remove installed skill symlinks/directories in the selected scope
  -h, --help             Show this help message

Examples:
  ./install.sh
  ./install.sh --project ~/Projects/my-app
  ./install.sh --copy
  ./install.sh --uninstall
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --global)
      MODE="global"
      shift
      ;;
    --project)
      if [ "$#" -lt 2 ]; then
        echo "Error: --project requires a directory path." >&2
        exit 2
      fi
      MODE="project"
      TARGET_PROJECT="$2"
      shift 2
      ;;
    --copy)
      METHOD="copy"
      shift
      ;;
    --uninstall)
      ACTION="uninstall"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

install_one() {
  src="$1"
  dest="$2"
  parent="$(dirname "$dest")"
  mkdir -p "$parent"

  if [ -L "$dest" ]; then
    rm -f "$dest"
  elif [ -e "$dest" ]; then
    backup="${dest}.bak.$(date +%Y%m%d%H%M%S)"
    echo "  [backup] Existing non-symlink directory moved to $backup"
    mv "$dest" "$backup"
  fi

  if [ "$METHOD" = "copy" ]; then
    cp -R "$src" "$dest"
    echo "  [copied] $dest"
  else
    ln -s "$src" "$dest"
    echo "  [linked] $dest -> $src"
  fi
}

uninstall_one() {
  dest="$1"
  if [ -L "$dest" ]; then
    rm -f "$dest"
    echo "  [removed symlink] $dest"
  elif [ -d "$dest" ]; then
    rm -rf "$dest"
    echo "  [removed dir] $dest"
  else
    echo "  [skip] Not present: $dest"
  fi
}

if [ "$MODE" = "project" ]; then
  if [ ! -d "$TARGET_PROJECT" ]; then
    echo "Error: project directory does not exist: $TARGET_PROJECT" >&2
    exit 2
  fi
  TARGET_PROJECT="$(cd "$TARGET_PROJECT" && pwd)"
  DEST_ROOTS="$TARGET_PROJECT/.agents/skills $TARGET_PROJECT/.claude/skills"
  echo "Target scope: project ($TARGET_PROJECT)"
else
  DEST_ROOTS="$HOME/.claude/skills $HOME/.agents/skills $HOME/.gemini/config/skills $HOME/.gemini/skills"
  echo "Target scope: global ($HOME)"
fi

for skill in $SKILLS; do
  src="$SCRIPT_DIR/$skill"
  if [ ! -f "$src/SKILL.md" ]; then
    echo "Error: missing $src/SKILL.md" >&2
    exit 1
  fi

  chmod +x "$src"/scripts/*.py 2>/dev/null || true
  echo ""
  echo "==> $skill ($ACTION, $METHOD)"

  for root in $DEST_ROOTS; do
    dest="$root/$skill"
    if [ "$ACTION" = "uninstall" ]; then
      uninstall_one "$dest"
    else
      install_one "$src" "$dest"
    fi
  done
done

echo ""
if [ "$ACTION" = "install" ]; then
  echo "Done! Installed skills are ready in:"
  if [ "$MODE" = "project" ]; then
    echo "  - Claude Code:  $TARGET_PROJECT/.claude/skills/ (/ui-ux-polish, /ui-motion-craft, /ui-page-transitions)"
    echo "  - Codex / Agy:  $TARGET_PROJECT/.agents/skills/ (\$ui-ux-polish, \$ui-motion-craft, \$ui-page-transitions)"
  else
    echo "  - Claude Code:  ~/.claude/skills/ (/ui-ux-polish, /ui-motion-craft, /ui-page-transitions)"
    echo "  - OpenAI Codex: ~/.agents/skills/ (\$ui-ux-polish, \$ui-motion-craft, \$ui-page-transitions)"
    echo "  - Antigravity:  ~/.gemini/config/skills/ & ~/.gemini/skills/"
  fi
  if [ "$METHOD" = "symlink" ]; then
    echo ""
    echo "Tip: Run 'git pull' inside $SCRIPT_DIR anytime to update all tools at once."
  fi
else
  echo "Uninstall complete."
fi
