#!/usr/bin/env bash
# Undo install.sh: removes the skill links it made, the launchd job, the config keys and settings it added (the
# config file too if nothing else is in it), the API key in the Keychain, the spending record and the installed
# copy in ~/.local/share/gleanings/app. Never deletes the vault.
#   ./uninstall.sh [--no-launchd]      Env: PYTHON, LAUNCHCTL
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"   # no cd: a relative --vault is relative to where you are
PY=""
for c in "${PYTHON:-}" python3 /opt/homebrew/bin/python3 /usr/local/bin/python3 \
         python3.14 python3.13 python3.12 python3.11 python3.10 python3.9 /usr/bin/python3; do
  [ -n "$c" ] || continue
  p="$(command -v "$c" 2>/dev/null || true)"
  if [ -n "$p" ] && "$p" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' >/dev/null 2>&1; then
    PY="$p"; break
  fi
done
[ -n "$PY" ] || { echo "error: need python3 >= 3.9 (or set PYTHON=/path/to/python3)" >&2; exit 1; }
exec "$PY" "$REPO/scripts/install.py" uninstall "$@"
