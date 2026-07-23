#!/usr/bin/env bash
#
# Install find_pr_additions.py as the global `find-pr-additions` command.
#
# It creates a symlink in a directory on your PATH (default: ~/.local/bin)
# so the utility can be run from inside any Git repository.
#
# Usage:
#   ./install.sh            # install to ~/.local/bin
#   BIN_DIR=/usr/local/bin ./install.sh   # install elsewhere

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE="$SCRIPT_DIR/find_pr_additions.py"
BIN_DIR="${BIN_DIR:-$HOME/.local/bin}"
# Install under both a hyphenated and an underscored name so either works.
LINK_NAMES=("find-pr-additions" "find_pr_additions")

if [ ! -f "$SOURCE" ]; then
  echo "Error: cannot find $SOURCE" >&2
  exit 1
fi

chmod +x "$SOURCE"
mkdir -p "$BIN_DIR"
for name in "${LINK_NAMES[@]}"; do
  ln -sf "$SOURCE" "$BIN_DIR/$name"
  echo "Installed: $BIN_DIR/$name -> $SOURCE"
done

case ":$PATH:" in
  *":$BIN_DIR:"*)
    echo "You can now run 'find-pr-additions' (or 'find_pr_additions') from any Git repository."
    ;;
  *)
    echo
    echo "Warning: $BIN_DIR is not on your PATH."
    echo "Add this line to your shell profile (e.g. ~/.zshrc or ~/.bashrc):"
    echo
    echo "    export PATH=\"$BIN_DIR:\$PATH\""
    ;;
esac
