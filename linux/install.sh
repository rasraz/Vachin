#!/bin/bash
set -e

INSTALL_DIR="${1:-$HOME/.local/bin}"
SHARE_DIR="$HOME/.local/share/vachin"
DESKTOP_DIR="$HOME/.local/share/applications"
CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/vachin"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Installing Vachin to: $INSTALL_DIR"

mkdir -p "$INSTALL_DIR" "$SHARE_DIR"

cp "$SCRIPT_DIR/vachin_core.py" "$SHARE_DIR/"
cp "$SCRIPT_DIR/vachin.sh" "$SHARE_DIR/"

chmod +x "$SHARE_DIR/vachin_core.py"
chmod +x "$SHARE_DIR/vachin.sh"

ln -sf "$SHARE_DIR/vachin.sh" "$INSTALL_DIR/vachin"
ln -sf "$SHARE_DIR/vachin.sh" "$INSTALL_DIR/vachin.sh"

echo "Creating desktop entry..."

mkdir -p "$DESKTOP_DIR"

cat > "$DESKTOP_DIR/vachin.desktop" << EOF
[Desktop Entry]
Name=Vachin
Comment=Convert text between keyboard layouts
Exec=$SHARE_DIR/vachin.sh
Type=Application
Terminal=false
NoDisplay=true
EOF

# ---- copy config tool ----
cp "$SCRIPT_DIR/../vachin_config.py" "$SHARE_DIR/"
chmod +x "$SHARE_DIR/vachin_config.py"

# ---- set keyboard shortcut via config tool ----
python3 "$SHARE_DIR/vachin_config.py" shortcut on 2>/dev/null || {
    echo "Could not set shortcut automatically."
    echo "  Settings -> Keyboard -> Shortcuts -> Custom -> Add"
    echo "  Command: $SHARE_DIR/vachin.sh"
}

echo ""
echo "Done."
echo ""
echo "Manage config: python3 $SHARE_DIR/vachin_config.py help"
echo "To uninstall: rm -rf $SHARE_DIR $INSTALL_DIR/vachin $INSTALL_DIR/vachin.sh $DESKTOP_DIR/vachin.desktop"
