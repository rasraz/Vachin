# Keyboard Layout Mapper

تبدیل متن بین دو چیدمان کیبورد (مثلاً فارسی↔انگلیسی) با استفاده از XKB سیستم.

## وابستگی‌ها

- **لینوکس** با X11 یا Wayland
- `xkbcomp` — استخراج mapping بین layoutها
- `xclip` — کلیپ‌بورد (X11)
- `python3` — مفسر
- `gsettings` — (اختیاری) تنظیم خودکار شورتکات روی GNOME

## نصب

```bash
git clone <repo-url>
cd keyboard-mapper
bash install.sh
```

نصاب:
- فایل‌ها را در `~/.local/share/kbm-clip/` کپی می‌کند
- симлинк در `~/.local/bin/` می‌زند (`kbm-clip`)
- شورتکات **Ctrl+Shift+T** را روی GNOME تنظیم می‌کند

## استفاده

```bash
# تبدیل مستقیم
kbm-clip "sghl"
# → سلام

# تبدیل متن انتخاب‌شده (جایگذاری در-place)
# متن را Selection کنید، سپس Ctrl+Shift+T بزنید

# انتخاب دستی layout
python3 ~/.local/share/kbm-clip/keyboard_mapper.py --from ir --to us "سلام"
# → sghl

# لیست layoutهای نصب‌شده
python3 ~/.local/share/kbm-clip/keyboard_mapper.py -l
```

## ساختار پروژه

| فایل | توضیح |
|------|-------|
| `keyboard_mapper.py` | هسته: بارگیری mapping از XKB و تبدیل متن |
| `kbm-clip.sh` | wrapper: خواندن Selection، تبدیل، کپی به کلیپ‌بورد |
| `install.sh` | نصاب: کپی فایل‌ها، симлинк، تنظیم شورتکات |
| `README.md` | این فایل |

## عملکرد

`keyboard_mapper.py`:
1. با `xkbcomp` فایل keymap دو layout را در `/tmp` می‌سازد
2. keycode → keysym (سطح ۱) را از هر دو استخراج می‌کند
3. keysym هم‌ارز را در دو layout جفت می‌کند
4. هر کاراکتر ورودی را مستقل تبدیل می‌کند (متن مختلط پشتیبانی می‌شود)

`kbm-clip.sh`:
1. متن انتخاب‌شده را از PRIMARY/CLIPBOARD می‌خواند
2. به `keyboard_mapper.py` می‌دهد
3. خروجی را در کلیپ‌بورد کپی می‌کند

## یونینستال

```bash
rm -rf ~/.local/share/kbm-clip ~/.local/bin/kbm-clip ~/.local/bin/kbm-clip.sh ~/.local/share/applications/kbm-clip.desktop
gsettings reset-recursively org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/kbm-clip/
```
