#!/bin/bash
# Keyboard Mapper - Clipboard Tool
# Reads selected/copied text, converts it, copies to clipboard

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
MAPPER="$SCRIPT_DIR/keyboard_mapper.py"
CONFIG="$SCRIPT_DIR/kbm_config.py"

read_selection() {
    if [ -n "$WAYLAND_DISPLAY" ] && command -v wl-paste &>/dev/null; then
        wl-paste -p 2>/dev/null || wl-paste 2>/dev/null
    else
        xclip -o -selection primary 2>/dev/null || xclip -o -selection clipboard 2>/dev/null
    fi
}

set_clipboard() {
    if [ -n "$WAYLAND_DISPLAY" ] && command -v wl-copy &>/dev/null; then
        printf "%s" "$1" | wl-copy
    else
        printf "%s" "$1" | xclip -selection clipboard
    fi
}

TEXT=$(read_selection)

if [ -z "$TEXT" ]; then
    notify-send "kbm-clip" "No text selected/copied" 2>/dev/null || echo "No text selected/copied"
    exit 1
fi

# read optional layout settings from config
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

set_clipboard "$RESULT"
