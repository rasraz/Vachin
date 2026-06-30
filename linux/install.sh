#!/bin/bash
set -e

INSTALL_DIR="${1:-$HOME/.local/bin}"
SHARE_DIR="$HOME/.local/share/kbm-clip"
DESKTOP_DIR="$HOME/.local/share/applications"
SHORTCUT="<Ctrl><Shift>t"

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

# ---- set keyboard shortcut ----
if command -v gsettings &>/dev/null; then
    SCHEMA="org.gnome.settings-daemon.plugins.media-keys"
    BINDING_PATH="/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/kbm-clip/"

    existing=$(gsettings get "$SCHEMA" custom-keybindings 2>/dev/null || echo "@as []")
    if echo "$existing" | grep -qF "$BINDING_PATH"; then
        echo "Shortcut already registered, updating..."
    else
        if [ "$existing" = "@as []" ]; then
            new_list="['$BINDING_PATH']"
        else
            new_list=$(echo "$existing" | sed "s|]|, '$BINDING_PATH']|")
        fi
        gsettings set "$SCHEMA" custom-keybindings "$new_list"
    fi

    gsettings set "$SCHEMA.custom-keybinding:$BINDING_PATH" name "Keyboard Mapper"
    gsettings set "$SCHEMA.custom-keybinding:$BINDING_PATH" command "$SHARE_DIR/kbm-clip.sh"
    gsettings set "$SCHEMA.custom-keybinding:$BINDING_PATH" binding "$SHORTCUT"
    echo "Keyboard shortcut set: Ctrl+Shift+T"
else
    echo "gsettings not found — set shortcut manually:"
    echo "  Settings → Keyboard → Shortcuts → Custom → Add"
    echo "  Command: $SHARE_DIR/kbm-clip.sh"
    echo "  Shortcut: Ctrl+Shift+T"
fi

echo ""
echo "Done."
echo ""
echo "To uninstall: rm -rf $SHARE_DIR $INSTALL_DIR/kbm-clip $INSTALL_DIR/kbm-clip.sh $DESKTOP_DIR/kbm-clip.desktop"
echo "To remove shortcut: gsettings reset-recursively $SCHEMA.custom-keybinding:$BINDING_PATH"
