"""
Copyright (C) 2024  Vachin Contributors

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

Vachin for Windows — Convert text between keyboard layouts using Win32 API.
"""

import ctypes
from ctypes import wintypes
import sys


user32 = ctypes.WinDLL("user32", use_last_error=True)

_GetKeyboardLayoutList = user32.GetKeyboardLayoutList
_GetKeyboardLayoutList.argtypes = [wintypes.UINT, ctypes.POINTER(wintypes.HKL)]
_GetKeyboardLayoutList.restype = wintypes.UINT

_LoadKeyboardLayout = user32.LoadKeyboardLayoutW
_LoadKeyboardLayout.argtypes = [wintypes.LPCWSTR, wintypes.UINT]
_LoadKeyboardLayout.restype = wintypes.HKL

_ToUnicodeEx = user32.ToUnicodeExW
_ToUnicodeEx.argtypes = [
    wintypes.UINT,
    wintypes.UINT,
    ctypes.POINTER(wintypes.BYTE * 256),
    ctypes.POINTER(wintypes.WCHAR),
    wintypes.INT,
    wintypes.UINT,
    wintypes.HKL,
]
_ToUnicodeEx.restype = wintypes.INT

_MapVirtualKeyEx = user32.MapVirtualKeyExW
_MapVirtualKeyEx.argtypes = [wintypes.UINT, wintypes.UINT, wintypes.HKL]
_MapVirtualKeyEx.restype = wintypes.UINT

_GetKeyboardLayoutName = user32.GetKeyboardLayoutNameW
_GetKeyboardLayoutName.argtypes = [ctypes.POINTER(wintypes.WCHAR * 9)]
_GetKeyboardLayoutName.restype = wintypes.BOOL

_ActivateKeyboardLayout = user32.ActivateKeyboardLayout
_ActivateKeyboardLayout.argtypes = [wintypes.HKL, wintypes.UINT]
_ActivateKeyboardLayout.restype = wintypes.HKL


KLF_ACTIVATE = 0x00000001
KLF_SUBSTITUTE_OK = 0x00000002
KLF_SET_FOR_PROCESS = 0x00000100
MAPVK_VK_TO_VSC = 0
MAPVK_VSC_TO_VK = 1


def dump_hkl() -> dict[str, str]:
    buf = (wintypes.WCHAR * 9)()
    if _GetKeyboardLayoutName(buf):
        return {"current": buf.value}
    return {"current": "00000409"}


def _get_layouts() -> list[str]:
    count = _GetKeyboardLayoutList(0, None)
    if not count:
        return ["00000409"]
    arr = (wintypes.HKL * count)()
    _GetKeyboardLayoutList(count, arr)
    out = []
    buf = (wintypes.WCHAR * 9)()
    for hkl in arr:
        _GetKeyboardLayoutName(buf)
        out.append(buf.value)
    return out


def _load_layout(layout_id: str) -> int:
    return _LoadKeyboardLayout(layout_id, KLF_ACTIVATE | KLF_SUBSTITUTE_OK)


def _char_for_vk(vk: int, hkl: int) -> str | None:
    key_state = (wintypes.BYTE * 256)()
    buf = (wintypes.WCHAR * 16)()
    ret = _ToUnicodeEx(vk, 0, key_state, buf, 16, 0, hkl)
    if ret > 0:
        return buf[:ret]
    return None


def _build_mapping(
    layout_a: str, layout_b: str,
) -> tuple[dict[str, str], dict[str, str]]:
    hkl_a = _load_layout(layout_a)
    hkl_b = _load_layout(layout_b)

    a_to_b: dict[str, str] = {}
    b_to_a: dict[str, str] = {}

    for vk in range(0x08, 0xFF + 1):
        sc = _MapVirtualKeyEx(vk, MAPVK_VK_TO_VSC, hkl_a)
        if sc == 0:
            continue

        char_a = _char_for_vk(vk, hkl_a)
        char_b = _char_for_vk(vk, hkl_b)

        if not char_a or not char_b or char_a == char_b:
            continue

        for ca, cb in zip(char_a, char_b):
            a_to_b[ca] = cb
            b_to_a[cb] = ca

    return a_to_b, b_to_a


class KeyboardMapper:
    def __init__(self, layout_a: str | None = None, layout_b: str | None = None):
        layouts = _get_layouts()
        self._layout_a = layout_a or layouts[0] if layouts else "00000409"
        self._layout_b = layout_b or layouts[1] if len(layouts) > 1 else "00000429"
        self._a_to_b: dict[str, str] = {}
        self._b_to_a: dict[str, str] = {}
        self._init_layouts()

    def _init_layouts(self) -> None:
        self._a_to_b, self._b_to_a = _build_mapping(
            self._layout_a, self._layout_b
        )

    def convert(self, text: str) -> str:
        result = []
        for ch in text:
            if ch in self._a_to_b:
                result.append(self._a_to_b[ch])
            elif ch in self._b_to_a:
                result.append(self._b_to_a[ch])
            else:
                result.append(ch)
        return "".join(result)


def list_layouts() -> list[str]:
    import subprocess
    import json

    try:
        cmd = [
            "powershell",
            "-NoProfile",
            "-Command",
            "Get-WinUserLanguageList | Select-Object -ExpandProperty LanguageTag",
        ]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        if r.returncode == 0:
            return [l.strip() for l in r.stdout.strip().split("\n") if l.strip()]
    except Exception:
        pass

    try:
        import winreg

        key = r"Keyboard Layout\Preload"
        hkey = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key)
        layouts = []
        i = 0
        while True:
            try:
                layouts.append(winreg.EnumValue(hkey, i)[1])
                i += 1
            except OSError:
                break
        winreg.CloseKey(hkey)
        return layouts
    except Exception:
        pass

    return dump_hkl().values()


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Keyboard Layout Mapper (Windows)")
    parser.add_argument("text", nargs="*", help="Text to convert")
    parser.add_argument("-l", "--list", action="store_true",
                        help="List available keyboard layouts")
    parser.add_argument("--from", dest="layout_a", default=None,
                        help="Source layout ID (e.g. 00000409 for US)")
    parser.add_argument("--to", dest="layout_b", default=None,
                        help="Target layout ID (e.g. 00000429 for Persian)")
    args = parser.parse_args()

    if args.list:
        layouts = list_layouts()
        for l in layouts:
            print(l)
        return

    mapper = KeyboardMapper(args.layout_a, args.layout_b)

    if args.text:
        text = " ".join(args.text)
        print(mapper.convert(text))
    else:
        print(f"Keyboard Layout Mapper: {mapper._layout_a} <-> {mapper._layout_b}")
        print("Type text to convert, or 'q' to quit.\n")
        while True:
            try:
                text = input("> ")
            except (EOFError, KeyboardInterrupt):
                break
            if text.lower() in ("q", "quit", "exit"):
                break
            if text.strip():
                print(mapper.convert(text))


if __name__ == "__main__":
    main()
