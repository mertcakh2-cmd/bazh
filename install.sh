#!/usr/bin/env bash
set -Eeuo pipefail

REPO="mertcakh2-cmd/bazh"
BRANCH="${BAZH_BRANCH:-main}"
APP_DIR="${HOME}/.local/share/bazh"
BIN_DIR="${HOME}/.local/bin"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

for cmd in python3 curl tar; do
  command -v "$cmd" >/dev/null 2>&1 || {
    echo "Bazh installer: '$cmd' is required. Install it and retry." >&2
    exit 1
  }
done

python3 -c 'import sys; raise SystemExit(0 if sys.version_info >= (3,10) else 1)' || {
  echo "Bazh requires Python 3.10 or newer." >&2
  exit 1
}

ARCHIVE_URL="https://codeload.github.com/${REPO}/tar.gz/refs/heads/${BRANCH}"
echo "Downloading Bazh (${BRANCH})..."
curl --fail --location --silent --show-error "$ARCHIVE_URL" -o "$TMP_DIR/bazh.tar.gz"
tar -xzf "$TMP_DIR/bazh.tar.gz" -C "$TMP_DIR"

SOURCE_DIR=""
for candidate in "$TMP_DIR"/*; do
  if [[ -d "$candidate/bazhlang" ]]; then
    SOURCE_DIR="$candidate"
    break
  fi
done
[[ -n "$SOURCE_DIR" ]] || {
  echo "Bazh installer: archive did not contain bazhlang/." >&2
  exit 1
}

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
chmod 755 "$BIN_DIR/bazh"

# Add PATH setup to common interactive/login shells without duplicating it.
PATH_LINE='export PATH="$HOME/.local/bin:$PATH"'
for rc in "$HOME/.profile" "$HOME/.bashrc" "$HOME/.zshrc"; do
  if [[ -e "$rc" ]] || [[ "$rc" == "$HOME/.bashrc" ]]; then
    touch "$rc"
    if ! grep -Fq '.local/bin' "$rc"; then
      printf '\n# Bazh CLI\n%s\n' "$PATH_LINE" >> "$rc"
    fi
  fi
done

export PATH="$BIN_DIR:$PATH"
"$BIN_DIR/bazh" --version
echo
echo "Bazh installed successfully."
echo "If the command is not found in a new shell, run:"
echo '  export PATH="$HOME/.local/bin:$PATH"'
