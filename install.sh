#!/usr/bin/env bash
set -euo pipefail

REPO="mertcakh2-cmd/bazh"
BRANCH="${BAZH_BRANCH:-main}"
APP_DIR="${HOME}/.local/share/bazh"
BIN_DIR="${HOME}/.local/bin"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

if ! command -v python3 >/dev/null 2>&1; then
  echo "Bazh needs Python 3.10 or newer. Install Python 3 and run this installer again." >&2
  exit 1
fi
if ! command -v curl >/dev/null 2>&1; then
  echo "curl is required. Install curl and run this installer again." >&2
  exit 1
fi
PY_VERSION="$(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])')"
if ! python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)'; then
  echo "Python 3.10+ is required (found ${PY_VERSION})." >&2
  exit 1
fi

ARCHIVE_URL="https://codeload.github.com/${REPO}/tar.gz/refs/heads/${BRANCH}"
echo "Downloading Bazh from ${REPO} (${BRANCH})..."
curl -fsSL "$ARCHIVE_URL" -o "$TMP_DIR/bazh.tar.gz"
tar -xzf "$TMP_DIR/bazh.tar.gz" -C "$TMP_DIR"
SOURCE_DIR=""
for candidate in "$TMP_DIR"/*; do
  if [[ -d "$candidate/bazhlang" ]]; then
    SOURCE_DIR="$candidate"
    break
  fi
done
if [[ -z "$SOURCE_DIR" || ! -d "$SOURCE_DIR/bazhlang" ]]; then
  echo "Could not find the Bazh source in the downloaded archive." >&2
  exit 1
fi

mkdir -p "$APP_DIR" "$BIN_DIR"
rm -rf "$APP_DIR/bazhlang"
cp -R "$SOURCE_DIR/bazhlang" "$APP_DIR/bazhlang"
cat > "$BIN_DIR/bazh" <<'WRAPPER'
#!/usr/bin/env python3
from pathlib import Path
import sys
sys.path.insert(0, str(Path.home() / ".local" / "share" / "bazh"))
from bazhlang.cli import main
raise SystemExit(main())
WRAPPER
chmod +x "$BIN_DIR/bazh"

PATH_LINE='export PATH="$HOME/.local/bin:$PATH"'
# Ensure Bash users have a startup file, and update common shell startup files.
touch "$HOME/.bashrc"
for rc in "$HOME/.profile" "$HOME/.bashrc" "$HOME/.zshrc"; do
  if [[ -f "$rc" ]] && ! grep -Fq '.local/bin' "$rc"; then
    printf '\n# Bazh command\n%s\n' "$PATH_LINE" >> "$rc"
  fi
done
export PATH="$BIN_DIR:$PATH"

echo "Bazh installed successfully."
echo "Run: bazh --version"
echo "If 'bazh' is not found, open a new terminal or run: export PATH=\"\$HOME/.local/bin:\$PATH\""
