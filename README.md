# Keyboard Layout Mapper

تبدیل متن بین دو چیدمان کیبورد (مثلاً فارسی↔انگلیسی) — **لینوکس** (XKB) و **ویندوز** (Win32 API).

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

## ساختار پروژه

### لینوکس

| فایل | توضیح |
|------|-------|
| `keyboard_mapper.py` | هسته: بارگیری mapping از XKB و تبدیل متن |
| `kbm-clip.sh` | wrapper: خواندن Selection، تبدیل، کپی به کلیپ‌بورد |
| `install.sh` | نصاب لینوکس |

### ویندوز

| فایل | توضیح |
|------|-------|
| `keyboard_mapper_win.py` | هسته: بارگیری mapping از Win32 API |
| `kbm-clip.ps1` | wrapper کلیپ‌بورد ویندوز |
| `install.ps1` | نصاب ویندوز |

---

## عملکرد

### لینوکس (`keyboard_mapper.py`)
1. با `xkbcomp` فایل keymap دو layout را در `/tmp` می‌سازد
2. keycode → keysym (سطح ۱) را از هر دو استخراج می‌کند
3. keysym هم‌ارز را در دو layout جفت می‌کند
4. هر کاراکتر ورودی را مستقل تبدیل می‌کند (متن مختلط پشتیبانی می‌شود)

### ویندوز (`keyboard_mapper_win.py`)
1. با `LoadKeyboardLayout` دو layout را بارگیری می‌کند
2. برای هر virtual key (0x08–0xFF) با `ToUnicodeEx` کاراکتر معادل را می‌گیرد
3. mapping دوطرفه می‌سازد
4. تبدیل کاراکتر به کاراکتر (متن مختلط پشتیبانی می‌شود)
