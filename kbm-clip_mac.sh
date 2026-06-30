#!/bin/bash
# Keyboard Mapper - Clipboard Tool (macOS)
# Reads selected/copied text, converts it, copies to clipboard

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
MAPPER="$SCRIPT_DIR/keyboard_mapper_mac.py"

# 1. save clipboard
ORIG=$(pbpaste)

# 2. read primary selection (macOS has no PRIMARY, use clipboard)
TEXT=$(pbpaste)

if [ -z "$TEXT" ]; then
    osascript -e 'display notification "No text selected/copied" with title "kbm-clip"'
    exit 1
fi

# 3. convert
RESULT=$(python3 "$MAPPER" "$TEXT" 2>/dev/null)

if [ $? -ne 0 ] || [ -z "$RESULT" ]; then
    exit 1
fi

# 4. put result in clipboard
echo -n "$RESULT" | pbcopy

# 5. paste using AppleScript (simulates Cmd+V)
osascript -e 'tell application "System Events" to keystroke "v" using command down'
sleep 0.3

# 6. restore original clipboard
echo -n "$ORIG" | pbcopy
