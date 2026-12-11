#!/usr/bin/env bash
# One-line install of a released version of Gleanings (not the development branch):
#   curl -fsSL https://raw.githubusercontent.com/JingHYK/gleanings/main/get.sh | bash
#   curl -fsSL https://raw.githubusercontent.com/JingHYK/gleanings/main/get.sh | bash -s -- --uninstall
# Options after `bash -s --` go to install.sh (e.g. --vault ~/Notes/KB). It downloads the release archive, and
# install.sh copies Gleanings to ~/.local/share/gleanings/app and sets it up from there; the download is deleted.
# Env: GLEANINGS_VERSION (default below), GLEANINGS_TARBALL (a local archive instead of the download, for tests).
set -euo pipefail
VERSION="${GLEANINGS_VERSION:-0.6.0}"
APP="${GLEANINGS_APP:-$HOME/.local/share/gleanings/app}"
if [ "${1:-}" = "--uninstall" ]; then
  [ -x "$APP/uninstall.sh" ] || { echo "Gleanings is not installed in $APP" >&2; exit 1; }
  shift
  exec "$APP/uninstall.sh" "$@"
fi
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
src="${GLEANINGS_TARBALL:-https://github.com/JingHYK/gleanings/archive/refs/tags/v$VERSION.tar.gz}"
case "$src" in
  http*) curl -fsSL "$src" -o "$tmp/gleanings.tar.gz" ;;
  *) cp "$src" "$tmp/gleanings.tar.gz" ;;
esac
tar -xzf "$tmp/gleanings.tar.gz" -C "$tmp"
inst="$(find "$tmp" -maxdepth 2 -name install.sh | head -1)"
[ -n "$inst" ] || { echo "error: no install.sh in the download" >&2; exit 1; }
# piped into bash, stdin is this script: ask the setup questions on the terminal when there is one
if ( : < /dev/tty ) 2>/dev/null && [ -t 1 ]; then
  bash "$inst" "$@" < /dev/tty
else
  bash "$inst" "$@"
fi
