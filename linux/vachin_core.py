"""
Copyright (C) 2024  Vachin Contributors

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

Vachin — Convert text between keyboard layouts using XKB system tooling.
"""

import subprocess
import tempfile
import re
import os


_KEYSYM_TO_CHAR = {
    "exclam": "!", "at": "@", "numbersign": "#", "dollar": "$",
    "percent": "%", "asciicircum": "^", "ampersand": "&",
    "asterisk": "*", "parenleft": "(", "parenright": ")",
    "minus": "-", "underscore": "_", "equal": "=", "plus": "+",
    "bracketleft": "[", "bracketright": "]", "braceleft": "{",
    "braceright": "}", "semicolon": ";", "colon": ":",
    "apostrophe": "'", "quotedbl": '"', "comma": ",", "period": ".",
    "slash": "/", "less": "<", "greater": ">", "question": "?",
    "grave": "`", "asciitilde": "~", "bar": "|", "backslash": "\\",
    "space": " ",
    "degree": "\u00b0", "division": "\u00f7", "multiply": "\u00d7",
    "EuroSign": "\u20ac", "ellipsis": "\u2026",
    "guillemotright": "\u00bb", "guillemotleft": "\u00ab",
    "nobreakspace": "\u00a0",
}

_KEYSYM_TO_CHAR_PERSIAN = {
    "Arabic_dad": "\u0636", "Arabic_sad": "\u0635",
    "Arabic_theh": "\u062b", "Arabic_qaf": "\u0642",
    "Arabic_feh": "\u0641", "Arabic_ghain": "\u063a",
    "Arabic_ain": "\u0639", "Arabic_ha": "\u0647",
    "Arabic_khah": "\u062e", "Arabic_hah": "\u062d",
    "Arabic_jeem": "\u062c", "Arabic_tcheh": "\u0686",
    "Arabic_sheen": "\u0634", "Arabic_seen": "\u0633",
    "Farsi_yeh": "\u06cc", "Arabic_yeh": "\u064a",
    "Arabic_beh": "\u0628", "Arabic_lam": "\u0644",
    "Arabic_alef": "\u0627", "Arabic_teh": "\u062a",
    "Arabic_noon": "\u0646", "Arabic_meem": "\u0645",
    "Arabic_keheh": "\u06a9", "Arabic_gaf": "\u06af",
    "Arabic_zah": "\u0638", "Arabic_tah": "\u0637",
    "Arabic_zain": "\u0632", "Arabic_jeh": "\u0698",
    "Arabic_ra": "\u0631", "Arabic_thal": "\u0630",
    "Arabic_dal": "\u062f", "Arabic_peh": "\u067e",
    "Arabic_waw": "\u0648",
    "Arabic_fatha": "\u064e",
    "Arabic_damma": "\u064f",
    "Arabic_kasra": "\u0650",
    "Arabic_sukun": "\u0652",
    "Arabic_shadda": "\u0651",
    "Arabic_maddaonalef": "\u0622",
    "Arabic_hamzaonalef": "\u0623",
    "Arabic_hamzaonwaw": "\u0624",
    "Arabic_hamzaonyeh": "\u0626",
    "Arabic_hamzaunderalef": "\u0625",
    "Arabic_hamza_above": "\u0654",
    "Arabic_hamza_below": "\u0655",
    "Arabic_superscript_alef": "\u0670",
    "Arabic_tehmarbuta": "\u0629",
    "Arabic_alefmaksura": "\u0649",
    "Arabic_tatweel": "\u0640",
    "Arabic_percent": "\u066a",
    "Arabic_comma": "\u060c",
    "Arabic_semicolon": "\u061b",
    "Arabic_question_mark": "\u061f",
    "Arabic_dammatan": "\u064c",
    "Arabic_kasratan": "\u064d",
    "Arabic_fathatan": "\u064b",
    "Arabic_madda_above": "\u0653",
    "Farsi_0": "\u06f0", "Farsi_1": "\u06f1",
    "Farsi_2": "\u06f2", "Farsi_3": "\u06f3",
    "Farsi_4": "\u06f4", "Farsi_5": "\u06f5",
    "Farsi_6": "\u06f6", "Farsi_7": "\u06f7",
    "Farsi_8": "\u06f8", "Farsi_9": "\u06f9",
}


def _keysym_to_char(name: str) -> str | None:
    name = name.strip()
    if not name or name in ("NoSymbol", "VoidSymbol"):
        return None

    m = re.match(r"^U([0-9A-Fa-f]+)$", name)
    if m:
        return chr(int(m.group(1), 16))

    if len(name) == 1:
        return name

    ch = _KEYSYM_TO_CHAR.get(name)
    if ch:
        return ch

    ch = _KEYSYM_TO_CHAR_PERSIAN.get(name)
    if ch:
        return ch

    return None


def _get_layout_keymap(layout: str) -> dict[int, str]:
    xkb_desc = f"""xkb_keymap {{
        xkb_keycodes {{ include "evdev+aliases(qwerty)" }};
        xkb_types     {{ include "complete" }};
        xkb_compat    {{ include "complete" }};
        xkb_symbols   {{ include "pc+{layout}+inet(evdev)" }};
    }};"""

    with tempfile.TemporaryDirectory() as tmpdir:
        inpath = os.path.join(tmpdir, "layout.xkb")
        outpath = os.path.join(tmpdir, "out.xkb")
        with open(inpath, "w") as f:
            f.write(xkb_desc)

        result = subprocess.run(
            ["xkbcomp", "-xkb", inpath, outpath],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode != 0:
            raise RuntimeError(
                f"xkbcomp failed for layout '{layout}': {result.stderr}"
            )

        with open(outpath) as f:
            content = f.read()

    keycode_map: dict[int, str] = {}

    symbols_match = re.search(
        r'xkb_symbols\s+"[^"]*"\s*\{', content
    )
    if not symbols_match:
        return keycode_map

    symbols_start = symbols_match.end()
    bracket_depth = 1
    i = symbols_start
    while i < len(content) and bracket_depth > 0:
        if content[i] == '{':
            bracket_depth += 1
        elif content[i] == '}':
            bracket_depth -= 1
        i += 1
    symbols_section = content[symbols_match.start():i]

    pattern_explicit = re.compile(
        r'key\s+<(\w+)>\s*\{[^}]*symbols\[Group1\]\s*=\s*\[([^\]]+)\]',
        re.DOTALL
    )
    pattern_implicit = re.compile(
        r'key\s+<(\w+)>\s*\{\s*\[([^\]]+)\]',
        re.DOTALL
    )

    for match in pattern_explicit.finditer(symbols_section):
        keycode_str = match.group(1)
        syms_str = match.group(2)
        level1 = syms_str.split(",")[0].strip()
        keycode_map[keycode_str] = level1

    for match in pattern_implicit.finditer(symbols_section):
        keycode_str = match.group(1)
        if keycode_str in keycode_map:
            continue
        syms_str = match.group(2)
        level1 = syms_str.split(",")[0].strip()
        keycode_map[keycode_str] = level1

    return keycode_map


def _build_mapping(layout_a: str, layout_b: str) -> tuple[dict[str, str], dict[str, str]]:
    map_a = _get_layout_keymap(layout_a)
    map_b = _get_layout_keymap(layout_b)

    common_keys = set(map_a.keys()) & set(map_b.keys())

    a_to_b: dict[str, str] = {}
    b_to_a: dict[str, str] = {}

    for key in common_keys:
        sym_a = map_a[key]
        sym_b = map_b[key]
        if sym_a == sym_b:
            continue

        char_a = _keysym_to_char(sym_a)
        char_b = _keysym_to_char(sym_b)

        if char_a is not None and char_b is not None:
            a_to_b[char_a] = char_b
            b_to_a[char_b] = char_a

    return a_to_b, b_to_a


def list_layouts() -> list[str]:
    result = subprocess.run(
        ["localectl", "list-x11-keymap-layouts"],
        capture_output=True, text=True, timeout=10
    )
    if result.returncode == 0:
        return [l for l in result.stdout.strip().split("\n") if l]
    result2 = subprocess.run(
        ["setxkbmap", "-query"],
        capture_output=True, text=True, timeout=5
    )
    if result2.returncode == 0:
        m = re.search(r"layout:\s+(\S+)", result2.stdout)
        if m:
            return m.group(1).split(",")
    return ["us", "ir"]


def get_current_layouts() -> list[str]:
    result = subprocess.run(
        ["setxkbmap", "-query"],
        capture_output=True, text=True, timeout=5
    )
    if result.returncode == 0:
        m = re.search(r"layout:\s+(\S+)", result.stdout)
        if m:
            return m.group(1).split(",")
    return ["us"]


class KeyboardMapper:
    def __init__(self, layout_a: str = "us", layout_b: str = "ir"):
        self._layout_a = layout_a
        self._layout_b = layout_b
        self._a_to_b: dict[str, str] = {}
        self._b_to_a: dict[str, str] = {}
        self._init_layouts()

    def _init_layouts(self) -> None:
        self._a_to_b, self._b_to_a = _build_mapping(
            self._layout_a, self._layout_b
        )

    @property
    def a_chars(self) -> set[str]:
        return set(self._a_to_b.keys())

    @property
    def b_chars(self) -> set[str]:
        return set(self._b_to_a.keys())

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


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(
        description="Keyboard Layout Mapper (uses system XKB tooling)"
    )
    parser.add_argument("text", nargs="*", help="Text to convert")
    parser.add_argument("-l", "--list", action="store_true",
                        help="List available keyboard layouts")
    parser.add_argument("--from", dest="layout_a", default=None,
                        help="Source layout (default: current or 'us')")
    parser.add_argument("--to", dest="layout_b", default=None,
                        help="Target layout (default: current second or 'ir')")
    args = parser.parse_args()

    if args.list:
        layouts = list_layouts()
        for l in layouts:
            print(l)
        return

    current = get_current_layouts()
    layout_a = args.layout_a or current[0]
    layout_b = args.layout_b or (current[1] if len(current) > 1 else "ir")

    mapper = KeyboardMapper(layout_a, layout_b)

    if args.text:
        text = " ".join(args.text)
        print(mapper.convert(text))
    else:
        print(f"Keyboard Layout Mapper: {layout_a} <-> {layout_b}")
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
