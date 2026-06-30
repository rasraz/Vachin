#!/bin/bash
set -e

INSTALL_DIR="${1:-$HOME/Library/Application Support/vachin}"
SERVICES_DIR="$HOME/Library/Services"
BIN_DIR="$HOME/bin"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Installing Vachin to: $INSTALL_DIR"

mkdir -p "$INSTALL_DIR" "$BIN_DIR"

cp "$SCRIPT_DIR/vachin_core_mac.py" "$INSTALL_DIR/"
cp "$SCRIPT_DIR/vachin.sh" "$INSTALL_DIR/"

chmod +x "$INSTALL_DIR/vachin_core_mac.py"
chmod +x "$INSTALL_DIR/vachin.sh"

ln -sf "$INSTALL_DIR/vachin.sh" "$BIN_DIR/vachin"
ln -sf "$INSTALL_DIR/vachin.sh" "$BIN_DIR/vachin.sh"

# copy config tool
cp "$SCRIPT_DIR/../vachin_config.py" "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/vachin_config.py"

# set shortcut via config tool
python3 "$INSTALL_DIR/vachin_config.py" shortcut on 2>/dev/null || {
    echo "Could not set shortcut automatically."
    echo "  System Preferences -> Keyboard -> Shortcuts -> Services"
}

echo ""
echo "Done."
echo ""
echo "Manage config: python3 $INSTALL_DIR/vachin_config.py help"
echo ""
echo "To uninstall: rm -rf '$INSTALL_DIR' '$BIN_DIR/vachin' '$BIN_DIR/vachin.sh'"
