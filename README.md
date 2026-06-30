# Keyboard Layout Mapper

تبدیل متن بین دو چیدمان کیبورد — **لینوکس** (XKB)، **ویندوز** (Win32 API) و **macOS** (Carbon).

## شورتکات پیش‌فرض: `Ctrl + Shift + T`

متن را انتخاب کنید و `Ctrl+Shift+T` بزنید → متن تبدیل‌شده جایگزین می‌شود.

| پلتفرم | تنظیم شورتکات |
|--------|---------------|
| **لینوکس** | `gsettings` (GNOME) — خودکار |
| **ویندوز** | `WScript.Shell` → Desktop shortcut — خودکار |
| **macOS** | Automator Service → `defaults` — خودکار |

---

## ساختار پروژه

```
keyboard-mapper/
├── linux/          ← XKB-based (xkbcomp)
│   ├── keyboard_mapper.py
│   ├── kbm-clip.sh
│   └── install.sh
├── windows/        ← Win32 API (ctypes)
│   ├── keyboard_mapper_win.py
│   ├── kbm-clip.ps1
│   └── install.ps1
├── mac/            ← Carbon API (ctypes)
│   ├── keyboard_mapper_mac.py
│   ├── kbm-clip_mac.sh
│   └── install_mac.sh
└── README.md
```

---

## نصب

### لینوکس

```bash
cd linux && bash install.sh
```

### ویندوز

```powershell
cd windows && .\install.ps1
```

### macOS

```bash
cd mac && chmod +x install_mac.sh && ./install_mac.sh
```

---

## نحوه استفاده

### روش ۱ — شورتکات (سریع)

1. متنی را که با کیبورد اشتباه تایپ شده **انتخاب** (Select) کنید
2. **Ctrl+Shift+T** بزنید
3. متن تبدیل‌شده جایگزین می‌شود

```
مثال: "sghl" را انتخاب کنید → Ctrl+Shift+T → "سلام"
```

### روش ۲ — خط فرمان

```bash
# تبدیل مستقیم
kbm-clip "sghl"           # → سلام
python3 linux/keyboard_mapper.py "sghl"

# انتخاب دستی layout
python3 linux/keyboard_mapper.py --from ir --to us "سلام"

# لیست layoutهای نصب‌شده
python3 linux/keyboard_mapper.py -l
```

### روش ۳ — جایگذاری از کلیپ‌بورد (در صورت عدم کارکرد شورتکات)

```
متن را Copy کنید → اسکریپت را اجرا کنید → Ctrl+V بزنید
```

---

## وابستگی‌ها

| پلتفرم | نیازمندی | توضیح |
|--------|----------|-------|
| **لینوکس** | `xkbcomp`, `xclip` | ابزار XKB و کلیپ‌بورد |
| **ویندوز** | Python 3 | بدون کتابخانه اضافی (ctypes) |
| **macOS**  | Python 3 | بدون کتابخانه اضافی (ctypes) |

---

## عملکرد

هر سه نسخه یک logic مشترک دارند:

1. برای هر virtual key / keycode، کاراکتر معادل را در **دو layout** متفاوت می‌گیرد
2. **mapping دوطرفه** می‌سازد
3. **تبدیل کاراکتر به کاراکتر** — متن مختلط (چند زبانه) پشتیبانی می‌شود

```
ورودی: "sghl سلام Hello چطوری"
خروجی: "سلام sghl Hثممخ ]x,vd"
```

### لینوکس
با `xkbcomp` keymap دو layout را کامپایل می‌کند، keycode → keysym را از خروجی XKB پارس می‌کند.

### ویندوز
با `LoadKeyboardLayout` + `ToUnicodeEx` (Win32 API) از طریق `ctypes`.

### macOS
با `TISCopyInputSourceList` + `UCKeyTranslate` (Carbon API) از طریق `ctypes`.
