"""
Copyright (C) 2024  Vachin Contributors

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

Vachin for macOS — Convert text between keyboard layouts using Carbon APIs.
"""

import ctypes
import ctypes.util
import sys
import subprocess
import plistlib


def _cf() -> dict[str, any]:
    d = {}
    d["CoreFoundation"] = ctypes.cdll.LoadLibrary(
        ctypes.util.find_library("CoreFoundation")
    )
    d["Carbon"] = ctypes.cdll.LoadLibrary(ctypes.util.find_library("Carbon"))
    return d


_cf_ref = None


def _get_cf():
    global _cf_ref
    if _cf_ref is None:
        _cf_ref = _cf()
    return _cf_ref


def _load_carbon():
    cf = _get_cf()
    carbon = cf["Carbon"]

    carbon.TISCopyCurrentKeyboardInputSource.argtypes = []
    carbon.TISCopyCurrentKeyboardInputSource.restype = ctypes.c_void_p

    carbon.TISCopyInputSourceList.argtypes = [ctypes.c_void_p]
    carbon.TISCopyInputSourceList.restype = ctypes.c_void_p

    carbon.TISGetInputSourceProperty.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    carbon.TISGetInputSourceProperty.restype = ctypes.c_void_p

    carbon.CFStringGetCStringPtr.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    carbon.CFStringGetCStringPtr.restype = ctypes.c_char_p

    carbon.CFStringGetLength.argtypes = [ctypes.c_void_p]
    carbon.CFStringGetLength.restype = ctypes.c_long

    carbon.CFRelease.argtypes = [ctypes.c_void_p]
    carbon.CFRelease.restype = None

    carbon.CFArrayGetCount.argtypes = [ctypes.c_void_p]
    carbon.CFArrayGetCount.restype = ctypes.c_long

    carbon.CFArrayGetValueAtIndex.argtypes = [ctypes.c_void_p, ctypes.c_long]
    carbon.CFArrayGetValueAtIndex.restype = ctypes.c_void_p

    carbon.CFDictionaryGetValue.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    carbon.CFDictionaryGetValue.restype = ctypes.c_void_p

    carbon.LMGetKbdType.argtypes = []
    carbon.LMGetKbdType.restype = ctypes.c_uint8

    carbon.UCKeyTranslate.argtypes = [
        ctypes.c_void_p,
        ctypes.c_uint16,
        ctypes.c_uint16,
        ctypes.c_uint32,
        ctypes.c_uint32,
        ctypes.c_uint32,
        ctypes.POINTER(ctypes.c_uint32),
        ctypes.c_uint8,
        ctypes.POINTER(ctypes.c_uint16),
        ctypes.POINTER(ctypes.c_uint32),
        ctypes.c_void_p,
    ]
    carbon.UCKeyTranslate.restype = ctypes.c_int32

    carbon.CFStringCreateWithCString.argtypes = [
        ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint32
    ]
    carbon.CFStringCreateWithCString.restype = ctypes.c_void_p

    carbon = _get_cf()["Carbon"]
    return carbon


kCFStringEncodingUTF8 = 0x08000100
kTISPropertyInputSourceID = ctypes.c_void_p(0)
kTISPropertyInputSourceIsSelectable = ctypes.c_void_p(0)
kTISPropertyUnicodeKeyLayoutData = ctypes.c_void_p(0)

kUCKeyActionDown = 0
kUCKeyTranslateNoDeadKeysBit = 0


def _init_constants(carbon):
    cf = _get_cf()["CoreFoundation"]

    for name in [
        "kTISPropertyInputSourceID",
        "kTISPropertyInputSourceIsSelectable",
        "kTISPropertyUnicodeKeyLayoutData",
    ]:
        func = carbon.CFDictionaryGetValue  # placeholder
        pass

    kTISPropertyInputSourceID.value = _cf_string(
        "TISPropertyInputSourceID", cf, carbon
    )
    kTISPropertyInputSourceIsSelectable.value = _cf_string(
        "TISPropertyInputSourceIsSelectable", cf, carbon
    )
    kTISPropertyUnicodeKeyLayoutData.value = _cf_string(
        "TISPropertyUnicodeKeyLayoutData", cf, carbon
    )


def _cf_string(s, cf, carbon):
    kCFAllocatorDefault = ctypes.c_void_p(0)
    cfs = carbon.CFStringCreateWithCString(kCFAllocatorDefault, s.encode(), 0x08000100)
    return cfs


def _get_layout_id(source_ref) -> str:
    carbon = _get_cf()["Carbon"]
    cf = _get_cf()["CoreFoundation"]
    prop = carbon.TISGetInputSourceProperty(
        source_ref, kTISPropertyInputSourceID
    )
    if not prop:
        return "unknown"
    ptr = carbon.CFStringGetCStringPtr(prop, kCFStringEncodingUTF8)
    if ptr:
        return ptr.decode()
    length = carbon.CFStringGetLength(prop) * 4 + 1
    buf = ctypes.create_string_buffer(length)
    carbon.CFStringGetCString(prop, buf, length, kCFStringEncodingUTF8)
    return buf.value.decode()


def _get_layout_data(source_ref) -> ctypes.c_void_p | None:
    carbon = _get_cf()["Carbon"]
    data = carbon.TISGetInputSourceProperty(
        source_ref, kTISPropertyUnicodeKeyLayoutData
    )
    return data if data else None


def _list_input_sources() -> list[str]:
    carbon = _load_carbon()
    cf = _get_cf()["CoreFoundation"]

    sources = carbon.TISCopyInputSourceList(ctypes.c_void_p(0))
    if not sources:
        return []

    count = carbon.CFArrayGetCount(sources)
    layouts = []
    for i in range(count):
        src = carbon.CFArrayGetValueAtIndex(sources, i)
        if not src:
            continue
        lid = _get_layout_id(src)
        layouts.append(lid)

    carbon.CFRelease(sources)
    return layouts


def _get_current_layout_id() -> str | None:
    carbon = _load_carbon()
    src = carbon.TISCopyCurrentKeyboardInputSource()
    if not src:
        return None
    lid = _get_layout_id(src)
    carbon.CFRelease(src)
    return lid


def _build_mapping(
    layout_a_id: str, layout_b_id: str,
) -> tuple[dict[str, str], dict[str, str]]:
    carbon = _load_carbon()

    sources = carbon.TISCopyInputSourceList(ctypes.c_void_p(0))
    if not sources:
        return {}, {}

    count = carbon.CFArrayGetCount(sources)
    data_a = None
    data_b = None

    for i in range(count):
        src = carbon.CFArrayGetValueAtIndex(sources, i)
        if not src:
            continue
        lid = _get_layout_id(src)
        if lid == layout_a_id:
            data_a = _get_layout_data(src)
        if lid == layout_b_id:
            data_b = _get_layout_data(src)

    carbon.CFRelease(sources)

    if not data_a or not data_b:
        return {}, {}

    kbd_type = carbon.LMGetKbdType()

    a_to_b: dict[str, str] = {}
    b_to_a: dict[str, str] = {}

    dead_key_state = ctypes.c_uint32(0)
    char_buf = (ctypes.c_uint16 * 4)()
    actual_length = ctypes.c_uint32(0)

    for vk in range(0x00, 0x7F):
        char_a = _char_for_vk(
            carbon, data_a, vk, kbd_type, char_buf, actual_length, dead_key_state
        )
        char_b = _char_for_vk(
            carbon, data_b, vk, kbd_type, char_buf, actual_length, dead_key_state
        )
        if not char_a or not char_b or char_a == char_b:
            continue
        a_to_b[char_a] = char_b
        b_to_a[char_b] = char_a

    return a_to_b, b_to_a


def _char_for_vk(
    carbon, layout_data, vk, kbd_type, char_buf, actual_length, dead_key_state
) -> str | None:
    modifier_state = 0
    ret = carbon.UCKeyTranslate(
        layout_data,
        ctypes.c_uint16(vk),
        ctypes.c_uint16(kUCKeyActionDown),
        ctypes.c_uint32(modifier_state),
        ctypes.c_uint32(kbd_type),
        ctypes.c_uint32(0),
        ctypes.byref(dead_key_state),
        ctypes.c_uint8(4),
        ctypes.byref(char_buf),
        ctypes.byref(actual_length),
        ctypes.c_void_p(0),
    )
    if ret == 0 and actual_length.value > 0:
        chars = "".join(chr(char_buf[i]) for i in range(actual_length.value))
        return chars
    return None


class KeyboardMapper:
    def __init__(self, layout_a: str | None = None, layout_b: str | None = None):
        layouts = _list_input_sources()
        current = _get_current_layout_id()

        self._layout_a = layout_a or current or (layouts[0] if layouts else "com.apple.keylayout.US")
        self._layout_b = layout_b or (
            next((l for l in layouts if l != self._layout_a), None)
            or "com.apple.keylayout.Arabic"
        )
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
    try:
        cmd = [
            "defaults",
            "read",
            "~/Library/Preferences/com.apple.HIToolbox.plist",
            "AppleEnabledInputSources",
        ]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
        if r.returncode == 0:
            layouts = []
            data = plistlib.loads(r.stdout.encode())
            for entry in data:
                if "InputSourceKind" in entry and entry["InputSourceKind"] == "Keyboard Layout":
                    lid = entry.get("InputSourceID", "")
                    if lid:
                        layouts.append(lid)
            if layouts:
                return layouts
    except Exception:
        pass

    if sys.platform == "darwin":
        import Foundation
        sources = Foundation.TISCreateInputSourceList(None, False)
        if sources:
            return [
                s.valueForKey_("InputSourceID")
                for s in sources
                if s.valueForKey_("InputSourceID")
            ]
    return ["com.apple.keylayout.US"]


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Keyboard Layout Mapper (macOS)"
    )
    parser.add_argument("text", nargs="*", help="Text to convert")
    parser.add_argument("-l", "--list", action="store_true",
                        help="List available keyboard layouts")
    parser.add_argument("--from", dest="layout_a", default=None,
                        help="Source layout ID (e.g. com.apple.keylayout.US)")
    parser.add_argument("--to", dest="layout_b", default=None,
                        help="Target layout ID (e.g. com.apple.keylayout.Arabic)")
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
