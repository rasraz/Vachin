#!/bin/bash
set -e

INSTALL_DIR="${1:-$HOME/Library/Application Support/kbm-clip}"
SERVICES_DIR="$HOME/Library/Services"
BIN_DIR="$HOME/bin"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Installing keyboard-mapper to: $INSTALL_DIR"

mkdir -p "$INSTALL_DIR" "$BIN_DIR"

cp "$SCRIPT_DIR/keyboard_mapper_mac.py" "$INSTALL_DIR/"
cp "$SCRIPT_DIR/kbm-clip_mac.sh" "$INSTALL_DIR/"

chmod +x "$INSTALL_DIR/keyboard_mapper_mac.py"
chmod +x "$INSTALL_DIR/kbm-clip_mac.sh"

ln -sf "$INSTALL_DIR/kbm-clip_mac.sh" "$BIN_DIR/kbm-clip"
ln -sf "$INSTALL_DIR/kbm-clip_mac.sh" "$BIN_DIR/kbm-clip.sh"

# copy config tool
cp "$SCRIPT_DIR/../kbm_config.py" "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/kbm_config.py"

# set shortcut via config tool
python3 "$INSTALL_DIR/kbm_config.py" shortcut on 2>/dev/null || {
    echo "Could not set shortcut automatically."
    echo "  System Preferences -> Keyboard -> Shortcuts -> Services"
}

echo ""
echo "Done."
echo ""
echo "Manage config: python3 $INSTALL_DIR/kbm_config.py help"
echo ""
echo "To uninstall: rm -rf '$INSTALL_DIR' '$BIN_DIR/kbm-clip' '$BIN_DIR/kbm-clip.sh'"
