#!/bin/bash
set -e

INSTALL_DIR="${1:-$HOME/.local/bin}"
SHARE_DIR="$HOME/.local/share/kbm-clip"
DESKTOP_DIR="$HOME/.local/share/applications"
CONFIG_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/kbm-clip"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Installing keyboard-mapper to: $INSTALL_DIR"

mkdir -p "$INSTALL_DIR" "$SHARE_DIR"

cp "$SCRIPT_DIR/keyboard_mapper.py" "$SHARE_DIR/"
cp "$SCRIPT_DIR/kbm-clip.sh" "$SHARE_DIR/"

chmod +x "$SHARE_DIR/keyboard_mapper.py"
chmod +x "$SHARE_DIR/kbm-clip.sh"

ln -sf "$SHARE_DIR/kbm-clip.sh" "$INSTALL_DIR/kbm-clip"
ln -sf "$SHARE_DIR/kbm-clip.sh" "$INSTALL_DIR/kbm-clip.sh"

echo "Creating desktop entry..."

mkdir -p "$DESKTOP_DIR"

cat > "$DESKTOP_DIR/kbm-clip.desktop" << EOF
[Desktop Entry]
Name=Keyboard Mapper
Comment=Convert text between keyboard layouts
Exec=$SHARE_DIR/kbm-clip.sh
Type=Application
Terminal=false
NoDisplay=true
EOF

# ---- copy config tool ----
cp "$SCRIPT_DIR/../kbm_config.py" "$SHARE_DIR/"
chmod +x "$SHARE_DIR/kbm_config.py"

# ---- set keyboard shortcut via config tool ----
python3 "$SHARE_DIR/kbm_config.py" shortcut on 2>/dev/null || {
    echo "Could not set shortcut automatically."
    echo "  Settings -> Keyboard -> Shortcuts -> Custom -> Add"
    echo "  Command: $SHARE_DIR/kbm-clip.sh"
}

echo ""
echo "Done."
echo ""
echo "Manage config: python3 $SHARE_DIR/kbm_config.py help"
echo "To uninstall: rm -rf $SHARE_DIR $INSTALL_DIR/kbm-clip $INSTALL_DIR/kbm-clip.sh $DESKTOP_DIR/kbm-clip.desktop"
