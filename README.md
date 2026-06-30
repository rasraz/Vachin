# Keyboard Layout Mapper

تبدیل متن بین دو چیدمان کیبورد — **لینوکس** (XKB)، **ویندوز** (Win32 API) و **macOS** (Carbon).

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

## نصب و استفاده

### لینوکس

```bash
cd linux && bash install.sh
kbm-clip "sghl"           # → سلام
python3 linux/keyboard_mapper.py --from ir --to us "سلام"
python3 linux/keyboard_mapper.py -l   # لیست layoutها
```

### ویندوز

```powershell
cd windows && .\install.ps1
kbm-clip "sghl"
python windows\keyboard_mapper_win.py "sghl"
```

### macOS

```bash
cd mac && chmod +x install_mac.sh && ./install_mac.sh
kbm-clip "sghl"
python3 mac/keyboard_mapper_mac.py "sghl"
```

## وابستگی‌ها (هر پلتفرم)

| پلتفرم | وابستگی | خودکار |
|--------|---------|--------|
| لینوکس | `xkbcomp`, `xclip` |  |
| ویندوز | Python 3 |  |
| macOS  | Python 3 |  |
| همه | `python3` |  |

## عملکرد

هر سه نسخه یک logic مشترک دارند:
1. برای هر virtual key / keycode، کاراکتر معادل را در دو layout متفاوت می‌گیرد
2. mapping دوطرفه می‌سازد
3. تبدیل کاراکتر به کاراکتر (متن مختلط پشتیبانی می‌شود)

### لینوکس
- با `xkbcomp` keymap دو layout را کامپایل می‌کند
- keycode → keysym را از خروجی XKB پارس می‌کند

### ویندوز
- با `LoadKeyboardLayout` + `ToUnicodeEx` (Win32 API)
- از طریق `ctypes`

### macOS
- با `TISCopyInputSourceList` + `UCKeyTranslate` (Carbon API)
- از طریق `ctypes`
