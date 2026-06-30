# Vachin — Technical Architecture

## Overview

Vachin converts text between two keyboard layouts character by character.
It is implemented for three platforms using platform-native keyboard APIs.

```
Input:  "sghl سلام Hello چطوری"
Output: "سلام sghl Hثممخ ]x,vd"
```

---

## Core Concept

Every keyboard layout maps each physical key to a character.
Given two layouts (A and B), Vachin builds a bidirectional mapping:

```
keycode X → character in A  ←→  keycode X → character in B
```

When converting text, each character is looked up in this mapping:

```
if char ∈ A_map → output = B_map[char]
elif char ∈ B_map → output = A_map[char]
else → output = char (unchanged)
```

---

## Platform Backends

### Linux (`linux/vachin_core.py`)

**API:** XKB via `xkbcomp` command-line tool.

1. Generate a minimal XKB keymap description for each layout:
   ```
   xkb_keymap {
       xkb_keycodes { include "evdev+aliases(qwerty)" };
       xkb_types     { include "complete" };
       xkb_compat    { include "complete" };
       xkb_symbols   { include "pc+{layout}+inet(evdev)" };
   };
   ```
2. Compile with `xkbcomp -xkb` to get resolved symbol table.
3. Parse output for `key <KEYCODE> { symbols[Group1]= [ sym1, ... ] }`.
4. Match keycodes between layouts → extract keysym pair (level 1, unshifted).
5. Convert X11 keysym names to Unicode:
   - Single ASCII char → itself
   - `UXXXX` → `chr(0xXXXX)`
   - Named keysyms → lookup table (`exclam` → `!`, `Arabic_dad` → `\u0636`)

**Limitations:** Only level 1 (unshifted) mapping. Shift, AltGr, dead keys not supported.

### Windows (`windows/vachin_core_win.py`)

**API:** Win32 via `ctypes.windll.user32`.

| Function | Purpose |
|----------|---------|
| `GetKeyboardLayoutList` | Enumerate active layouts |
| `LoadKeyboardLayoutW` | Load a layout by ID (e.g. `00000409`) |
| `MapVirtualKeyExW` | Virtual key → scan code |
| `ToUnicodeExW` | Virtual key → Unicode character for a given layout |

1. Load both layouts.
2. For each virtual key (0x08–0xFF):
   - Call `ToUnicodeExW(vk, 0, null_state, buf, 16, 0, hkl)`
   - Get character for layout A and layout B
3. Pair characters → build mapping.

**Key states:** A zeroed 256-byte key state array is used (no modifiers).

### macOS (`mac/vachin_core_mac.py`)

**API:** CoreFoundation + Carbon via `ctypes`.

| Function | Framework | Purpose |
|----------|-----------|---------|
| `TISCopyInputSourceList` | Carbon | List available input sources |
| `TISGetInputSourceProperty` | Carbon | Get layout data handle |
| `UCKeyTranslate` | Carbon | Virtual key → Unicode character |
| `LMGetKbdType` | Carbon | Get keyboard hardware type |

1. Get all input sources → filter by layout ID.
2. Get `kTISPropertyUnicodeKeyLayoutData` for each layout.
3. For each virtual key (0x00–0x7F):
   - Call `UCKeyTranslate(layout_data, vk, kUCKeyActionDown, 0, kbd_type, 0, &dead, buf, &len, nil)`
4. Pair characters → build mapping.

**Dead keys:** Dead key state is accumulated and reset per key.

---

## Configuration System (`vachin_config.py`)

Cross-platform config manager using platform-detected paths:

| Platform | Config Path |
|----------|-------------|
| Linux | `~/.config/vachin/config.json` |
| Windows | `%APPDATA%\vachin\config.json` |
| macOS | `~/Library/Application Support/vachin/config.json` |

**Config schema:**

```json
{
    "shortcut": "<Ctrl><Shift>t",
    "layout_a": "us",
    "layout_b": "ir",
    "auto_paste": false,
    "restore_clipboard": true
}
```

**Shortcut registration per platform:**

| Platform | Mechanism |
|----------|-----------|
| Linux (GNOME) | `gsettings` → `org.gnome.settings-daemon.plugins.media-keys.custom-keybinding` |
| Windows | `WScript.Shell` → `.lnk` with `HotKey` property |
| macOS | `defaults` → `pbs NSServicesStatus` |

---

## Clipboard Wrappers

### Linux (`linux/vachin.sh`)

1. `xclip -o -selection primary` → selected text
2. `xclip -o -selection clipboard` → fallback (copied text)
3. `python3 vachin_core.py "$TEXT"` → convert
4. `xclip -selection clipboard` → copy result

Wayland detection: uses `wl-paste`/`wl-copy` when `$WAYLAND_DISPLAY` is set.

### Windows (`windows/vachin.ps1`)

1. `[Windows.Forms.Clipboard]::GetText()` → read clipboard
2. `python vachin_core_win.py "$TEXT"` → convert
3. `[Windows.Forms.Clipboard]::SetText()` → copy result

### macOS (`mac/vachin.sh`)

1. `pbpaste` → read clipboard
2. `python3 vachin_core_mac.py "$TEXT"` → convert
3. `pbcopy` → copy result
4. `osascript -e 'keystroke "v" using command down'` → auto-paste
5. `pbpaste` → restore original clipboard

---

## CLI Interface

### `vachin_core.py` (Linux)

```
usage: python vachin_core.py [-h] [-l] [--from LAYOUT_A] [--to LAYOUT_B] [text ...]

positional:
  text              Text to convert

options:
  -l, --list        List installed layouts
  --from LAYOUT_A   Source layout (default: current)
  --to LAYOUT_B     Target layout (default: current second, or "ir")
```

### `vachin_config.py`

```
usage: python vachin_config.py <command> [options]

commands:
  set key value            Set config key
  get key                  Get config value
  show                     Show full config
  shortcut on|off          Register/unregister OS shortcut
  sync                     Sync config to all installers
```

---

## File Structure

```
vachin/
├── vachin_config.py              ← Cross-platform config CLI
├── linux/
│   ├── vachin_core.py            ← XKB backend
│   ├── vachin.sh                 ← Clipboard wrapper
│   └── install.sh                ← Linux installer
├── windows/
│   ├── vachin_core_win.py        ← Win32 backend
│   ├── vachin.ps1                ← Clipboard wrapper
│   └── install.ps1               ← Windows installer
├── mac/
│   ├── vachin_core_mac.py        ← Carbon backend
│   ├── vachin.sh                 ← Clipboard wrapper
│   └── install_mac.sh            ← macOS installer
├── README.md
├── ARCHITECTURE.md               ← This file
├── LICENSE                       ← GPL v3
└── .gitignore
```

---

## Known Limitations

- **Level 1 only:** Only unshifted keys are mapped. Shift, Caps, AltGr produce no mapping.
- **Dead keys:** Not supported (the dead key composition step is skipped).
- **Virtual key range:** Limited to 0x08–0x7F (Linux/Mac) or 0x08–0xFF (Windows).
- **XKB parsing:** Regex-based, fragile with non-standard keymap formats.
- **macOS Carbon:** May require accessibility permissions for `UCKeyTranslate`.
- **c types safety:** The ctypes bindings lack comprehensive error checking.

---

## Build & Test

No build step required (pure Python).

```bash
# test Linux backend
python3 linux/vachin_core.py -l
python3 linux/vachin_core.py "sghl"

# test config
python3 vachin_config.py show
python3 vachin_config.py shortcut on
```
