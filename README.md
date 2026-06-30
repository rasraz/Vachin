# Keyboard Layout Mapper

تبدیل متن بین دو چیدمان کیبورد — **لینوکس** (XKB)، **ویندوز** (Win32 API) و **macOS** (Carbon).

---

## لینوکس

### وابستگی‌ها

- `xkbcomp` — استخراج mapping بین layoutها
- `xclip` — کلیپ‌بورد (X11)؛ یا `wl-clipboard` روی Wayland
- `python3`
- `gsettings` — (اختیاری) تنظیم خودکار شورتکات روی GNOME

### نصب

```bash
git clone <repo-url>
cd keyboard-mapper
bash install.sh
```

نصاب:
- فایل‌ها را در `~/.local/share/kbm-clip/` کپی می‌کند
- симлинк در `~/.local/bin/` می‌زند (`kbm-clip`)
- شورتکات **Ctrl+Shift+T** را روی GNOME تنظیم می‌کند

### استفاده

```bash
# تبدیل مستقیم
kbm-clip "sghl"           # → سلام

# تبدیل متن انتخاب‌شده (جایگذاری در-place)
# متن را انتخاب کنید، Ctrl+Shift+T بزنید

# انتخاب دستی layout
python3 ~/.local/share/kbm-clip/keyboard_mapper.py --from ir --to us "سلام"

# لیست layoutهای نصب‌شده
python3 ~/.local/share/kbm-clip/keyboard_mapper.py -l
```

### یونینستال (لینوکس)

```bash
rm -rf ~/.local/share/kbm-clip ~/.local/bin/kbm-clip ~/.local/bin/kbm-clip.sh ~/.local/share/applications/kbm-clip.desktop
gsettings reset-recursively org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/kbm-clip/
```

---

## ویندوز

### وابستگی‌ها

- **Python 3** (نصب‌شده و در PATH)
- **PowerShell 5+** (همراه ویندوز)
- **.NET Framework** (نیازی به نصب جداگانه نیست)

### نصب

```powershell
# PowerShell (Run as Administrator)
.\install.ps1
```

نصاب:
- فایل‌ها را در `%LOCALAPPDATA%\kbm-clip\` کپی می‌کند
- یک `kbm-clip.cmd` (batch) برای دسترسی از Command Prompt می‌سازد
- مسیر را به PATH کاربر اضافه می‌کند

### استفاده

```cmd
:: Command Prompt
kbm-clip "sghl"
```

```powershell
# PowerShell
python %LOCALAPPDATA%\kbm-clip\keyboard_mapper_win.py "sghl"
.\kbm-clip.ps1                    # جایگذاری در-place از کلیپ‌بورد
```

### یونینستال (ویندوز)

```powershell
Remove-Item -Recurse -Force "$env:LOCALAPPDATA\kbm-clip"
# سپس $env:LOCALAPPDATA\kbm-clip را از User PATH حذف کنید
```

---

## macOS

### وابستگی‌ها

- **Python 3** (نصب‌شده)
- **macOS 10.10+**
- نیازی به نصب کتابخانه اضافی نیست (از Carbon و CoreFoundation داخلی استفاده می‌کند)

### نصب

```bash
chmod +x install_mac.sh
./install_mac.sh
```

نصاب:
- فایل‌ها را در `~/Library/Application Support/kbm-clip/` کپی می‌کند
- симлинк در `~/bin/` می‌زند (`kbm-clip`)
- پنجره تنظیمات شورتکات کیبورد را باز می‌کند

### استفاده

```bash
# تبدیل مستقیم
kbm-clip "sghl"
# → سلام

# جایگذاری در-place از کلیپ‌بورد
# متن را کپی کنید، سپس:
python3 ~/Library/Application\ Support/kbm-clip/kbm-clip_mac.sh

# انتخاب دستی layout
python3 ~/Library/Application\ Support/kbm-clip/keyboard_mapper_mac.py --from com.apple.keylayout.US --to com.apple.keylayout.Arabic "sghl"

# لیست layoutها
python3 ~/Library/Application\ Support/kbm-clip/keyboard_mapper_mac.py -l
```

### تنظیم شورتکات (macOS)

```
System Preferences → Keyboard → Shortcuts → Services → kbm-clip
```
یک شورتکات مثل **^⇧T** (Ctrl+Shift+T) اختصاص دهید.

### یونینستال (macOS)

```bash
rm -rf "$HOME/Library/Application Support/kbm-clip" "$HOME/bin/kbm-clip" "$HOME/bin/kbm-clip.sh"
```

---

## ساختار پروژه

### لینوکس

| فایل | توضیح |
|------|-------|
| `keyboard_mapper.py` | هسته: بارگیری mapping از XKB و تبدیل متن |
| `kbm-clip.sh` | wrapper کلیپ‌بورد |
| `install.sh` | نصاب لینوکس |

### ویندوز

| فایل | توضیح |
|------|-------|
| `keyboard_mapper_win.py` | هسته: بارگیری mapping از Win32 API |
| `kbm-clip.ps1` | wrapper کلیپ‌بورد |
| `install.ps1` | نصاب ویندوز |

### macOS

| فایل | توضیح |
|------|-------|
| `keyboard_mapper_mac.py` | هسته: بارگیری mapping از Carbon API |
| `kbm-clip_mac.sh` | wrapper کلیپ‌بورد با AppleScript |
| `install_mac.sh` | نصاب macOS |

---

## عملکرد

### هسته مشترک
هر سه نسخه یک logic یکسان دارند:
1. برای هر virtual key / keycode، کاراکتر معادل را در دو layout متفاوت می‌گیرد
2. mapping دوطرفه می‌سازد
3. تبدیل کاراکتر به کاراکتر (متن مختلط پشتیبانی می‌شود)

### لینوکس
- از `xkbcomp` برای کامپایل keymap دو layout استفاده می‌کند
- keycode → keysym را از خروجی XKB پارس می‌کند

### ویندوز
- از `LoadKeyboardLayout` + `ToUnicodeEx` (Win32 API) استفاده می‌کند
- از طریق `ctypes` بدون نیاز به کتابخانه اضافی

### macOS
- از `TISCopyInputSourceList` + `UCKeyTranslate` (Carbon API) استفاده می‌کند
- از طریق `ctypes` بدون نیاز به کتابخانه اضافی
