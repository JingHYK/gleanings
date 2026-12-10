#!/usr/bin/env bash
# Install Gleanings for the current user. Idempotent; no sudo.
#   ./install.sh [--vault PATH] [--agents claude,codex,cursor|none] [--no-launchd]
# Env: GLEANINGS_VAULT (vault, default ~/Gleanings), GLEANINGS_AGENTS, GLEANINGS_NO_LAUNCHD=1,
#      PYTHON (python3 >= 3.9 to use), CLAUDE_BIN (path of the claude CLI), LAUNCHCTL (launchctl to call).
# What it does: README.md. Undo: ./uninstall.sh
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"   # no cd: a relative --vault is relative to where you are

ok_python() { "$1" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; }
PY=""
for c in "${PYTHON:-}" python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 \
         python3.14 python3.13 python3.12 python3.11 python3.10 python3.9 /usr/bin/python3; do
  [ -n "$c" ] || continue
  p="$(command -v "$c" 2>/dev/null || true)"
  if [ -n "$p" ] && ok_python "$p"; then PY="$p"; break; fi
done
if [ -z "$PY" ]; then
  echo "error: need python3 >= 3.9 (found: $(python3 --version 2>&1 || echo none)). Install one, or set PYTHON=/path/to/python3." >&2
  exit 1
fi
command -v git >/dev/null 2>&1 || { echo "error: git not found on PATH" >&2; exit 1; }

exec "$PY" "$REPO/scripts/install.py" install --python "$PY" "$@"
