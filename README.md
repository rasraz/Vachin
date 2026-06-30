# Keyboard Layout Mapper

Convert text between keyboard layouts across **Linux** (XKB), **Windows** (Win32 API), and **macOS** (Carbon).

## Default Shortcut: `Ctrl + Shift + T`

Select text and press `Ctrl+Shift+T` → converted text replaces your selection.

| Platform | Shortcut Setup |
|----------|----------------|
| **Linux** | `gsettings` (GNOME) — automatic |
| **Windows** | `WScript.Shell` → Desktop shortcut — automatic |
| **macOS** | Automator Service → `defaults` — automatic |

---

## Project Structure

```
keyboard-mapper/
├── kbm_config.py        ← cross-platform config CLI
├── linux/
│   ├── keyboard_mapper.py
│   ├── kbm-clip.sh
│   └── install.sh
├── windows/
│   ├── keyboard_mapper_win.py
│   ├── kbm-clip.ps1
│   └── install.ps1
├── mac/
│   ├── keyboard_mapper_mac.py
│   ├── kbm-clip_mac.sh
│   └── install_mac.sh
└── README.md
```

---

## Installation

### Linux

```bash
cd linux && bash install.sh
```

### Windows

```powershell
cd windows && .\install.ps1
```

### macOS

```bash
cd mac && chmod +x install_mac.sh && ./install_mac.sh
```

---

## Configuration

```bash
# show current config
python3 kbm_config.py show

# change default shortcut
python3 kbm_config.py set shortcut "<Ctrl><Alt>k"

# set default layouts
python3 kbm_config.py set layout_a us
python3 kbm_config.py set layout_b ir

# register/unregister the shortcut with the OS
python3 kbm_config.py shortcut on
python3 kbm_config.py shortcut off
```

Config file location (auto-detected per OS):

| Platform | Path |
|----------|------|
| Linux | `~/.config/kbm-clip/config.json` |
| Windows | `%APPDATA%\kbm-clip\config.json` |
| macOS | `~/Library/Application Support/kbm-clip/config.json` |

---

## Usage

### Method 1 — Shortcut (fastest)

1. **Select** text typed with the wrong keyboard layout
2. Press **Ctrl+Shift+T**
3. Converted text replaces the selection

```
Example: select "sghl" → press Ctrl+Shift+T → "سلام"
```

### Method 2 — Command line

```bash
# Direct conversion
kbm-clip "sghl"           # → سلام
python3 linux/keyboard_mapper.py "sghl"

# Specify layouts manually
python3 linux/keyboard_mapper.py --from ir --to us "سلام"

# List installed layouts
python3 linux/keyboard_mapper.py -l
```

### Method 3 — Clipboard fallback

```
Copy text → run script → Ctrl+V to paste
```

---

## Dependencies

| Platform | Requirements | Notes |
|----------|-------------|-------|
| **Linux** | `xkbcomp`, `xclip` | XKB & clipboard tools |
| **Windows** | Python 3 | No extra libraries (ctypes) |
| **macOS**  | Python 3 | No extra libraries (ctypes) |

---

## How It Works

All three backends share the same logic:

1. For each virtual key / keycode, get the equivalent character in **two different layouts**
2. Build a **bidirectional mapping**
3. **Character-by-character conversion** — mixed-language text is supported

```
Input:  "sghl سلام Hello چطوری"
Output: "سلام sghl Hثممخ ]x,vd"
```

### Linux
Compiles keymaps for both layouts with `xkbcomp`, parses keycode → keysym from XKB output.

### Windows
Uses `LoadKeyboardLayout` + `ToUnicodeEx` (Win32 API) via `ctypes`.

### macOS
Uses `TISCopyInputSourceList` + `UCKeyTranslate` (Carbon API) via `ctypes`.
