#!/bin/bash
set -e

INSTALL_DIR="${1:-$HOME/Library/Application Support/kbm-clip}"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "Installing keyboard-mapper to: $INSTALL_DIR"

mkdir -p "$INSTALL_DIR"
mkdir -p "$HOME/bin"

cp "$SCRIPT_DIR/keyboard_mapper_mac.py" "$INSTALL_DIR/"
cp "$SCRIPT_DIR/kbm-clip_mac.sh" "$INSTALL_DIR/"

chmod +x "$INSTALL_DIR/keyboard_mapper_mac.py"
chmod +x "$INSTALL_DIR/kbm-clip_mac.sh"

ln -sf "$INSTALL_DIR/kbm-clip_mac.sh" "$HOME/bin/kbm-clip"
ln -sf "$INSTALL_DIR/kbm-clip_mac.sh" "$HOME/bin/kbm-clip.sh"

echo "Creating macOS shortcut..."

SHORTCUT_PLIST="$HOME/Library/Preferences/com.user.kbm-clip.plist"
defaults write com.user.kbm-clip shortcut -string "^T"

osascript << EOF
tell application "System Preferences"
    activate
    set current pane to pane id "com.apple.preference.keyboard"
end tell
delay 1
tell application "System Events"
    tell process "System Preferences"
        click button "Shortcuts" of toolbar 1 of window 1
        delay 0.5
        select row 1 of table 1 of scroll area 1 of window 1
    end tell
end tell
EOF

echo ""
echo "Done."
echo ""
echo "Manual shortcut setup:"
echo "  System Preferences → Keyboard → Shortcuts → Services"
echo "  Find 'kbm-clip' and assign a shortcut"
echo ""
echo "To uninstall: rm -rf '$INSTALL_DIR' $HOME/bin/kbm-clip $HOME/bin/kbm-clip.sh"
