#!/bin/bash
# Keyboard Mapper - Clipboard Tool (macOS)

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
MAPPER="$SCRIPT_DIR/keyboard_mapper_mac.py"
CONFIG="$SCRIPT_DIR/kbm_config.py"

ORIG=$(pbpaste)
TEXT=$(pbpaste)

if [ -z "$TEXT" ]; then
    osascript -e 'display notification "No text selected/copied" with title "kbm-clip"'
    exit 1
fi

# read optional layout config
ARGS=""
if [ -f "$CONFIG" ]; then
    A=$(python3 "$CONFIG" get layout_a 2>/dev/null)
    B=$(python3 "$CONFIG" get layout_b 2>/dev/null)
    [ -n "$A" ] && ARGS="$ARGS --from $A"
    [ -n "$B" ] && ARGS="$ARGS --to $B"
fi

RESULT=$(python3 "$MAPPER" $ARGS "$TEXT" 2>/dev/null)

if [ $? -ne 0 ] || [ -z "$RESULT" ]; then
    exit 1
fi

echo -n "$RESULT" | pbcopy

# auto-paste
osascript -e 'tell application "System Events" to keystroke "v" using command down'
sleep 0.3

echo -n "$ORIG" | pbcopy
