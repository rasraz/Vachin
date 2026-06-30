"""
Copyright (C) 2024  Vachin Contributors

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

vachin-config — Cross-platform configuration manager for Vachin.

Usage:
  python vachin_config.py set shortcut Ctrl+Shift+T
  python vachin_config.py set layout_a us
  python vachin_config.py set layout_b ir
  python vachin_config.py set auto_paste false
  python vachin_config.py get layout_a
  python vachin_config.py show
  python vachin_config.py shortcut on     # register shortcut on current OS
  python vachin_config.py shortcut off    # unregister shortcut
"""

import json
import os
import platform
import subprocess
import sys

CONFIG_FILE_NAME = "config.json"

DEFAULT_CONFIG = {
    "shortcut": "<Ctrl><Shift>t",
    "layout_a": "",
    "layout_b": "",
    "auto_paste": False,
    "restore_clipboard": True,
}


def config_dir() -> str:
    system = platform.system()
    if system == "Windows":
        return os.path.join(os.environ.get("APPDATA", ""), "vachin")
    elif system == "Darwin":
        return os.path.join(
            os.environ.get("HOME", "~"), "Library", "Application Support", "vachin"
        )
    else:
        return os.path.join(
            os.environ.get("XDG_CONFIG_HOME", os.path.join(os.environ.get("HOME", "~"), ".config")),
            "vachin",
        )


def config_path() -> str:
    return os.path.join(config_dir(), CONFIG_FILE_NAME)


def load() -> dict:
    path = config_path()
    if not os.path.exists(path):
        os.makedirs(config_dir(), exist_ok=True)
        cfg = dict(DEFAULT_CONFIG)
        cfg["layout_a"] = _detect_layout_a()
        cfg["layout_b"] = _detect_layout_b()
        save(cfg)
        return cfg
    with open(path) as f:
        merged = dict(DEFAULT_CONFIG)
        merged.update(json.load(f))
        return merged


def save(cfg: dict) -> None:
    os.makedirs(config_dir(), exist_ok=True)
    with open(config_path(), "w") as f:
        json.dump(cfg, f, indent=2)


def _detect_layout_a() -> str:
    try:
        r = subprocess.run(
            ["setxkbmap", "-query"], capture_output=True, text=True, timeout=5
        )
        if r.returncode == 0:
            import re
            m = re.search(r"layout:\s+(\S+)", r.stdout)
            if m:
                return m.group(1).split(",")[0]
    except Exception:
        pass
    return "us"


def _detect_layout_b() -> str:
    try:
        r = subprocess.run(
            ["setxkbmap", "-query"], capture_output=True, text=True, timeout=5
        )
        if r.returncode == 0:
            import re
            m = re.search(r"layout:\s+(\S+)", r.stdout)
            if m:
                parts = m.group(1).split(",")
                if len(parts) > 1:
                    return parts[1]
    except Exception:
        pass
    return "ir"


def set_key(cfg: dict, key: str, value: str) -> None:
    if key in ("auto_paste", "restore_clipboard"):
        cfg[key] = value.lower() in ("true", "1", "yes")
    elif key in ("shortcut", "layout_a", "layout_b"):
        cfg[key] = value
    else:
        print(f"Unknown key: {key}")
        sys.exit(1)


def set_shortcut(cfg: dict, enable: bool) -> None:
    system = platform.system()
    sc = cfg.get("shortcut", DEFAULT_CONFIG["shortcut"])

    if system == "Linux":
        _shortcut_linux(sc, enable)
    elif system == "Windows":
        _shortcut_windows(sc, enable)
    elif system == "Darwin":
        _shortcut_macos(sc, enable)
    else:
        print(f"Shortcut management not implemented for {system}")


def _parse_shortcut(sc: str) -> tuple[list[str], str]:
    parts = sc.replace("<", "").split(">")
    modifiers = [p for p in parts[:-1] if p]
    key = parts[-1].lower()
    return modifiers, key


def _shortcut_linux(sc: str, enable: bool) -> None:
    if not enable:
        subprocess.run(
            ["gsettings", "reset-recursively",
             "org.gnome.settings-daemon.plugins.media-keys.custom-keybinding:"
             "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/vachin/"],
            capture_output=True, timeout=10,
        )
        print("Shortcut removed")
        return

    schema = "org.gnome.settings-daemon.plugins.media-keys"
    path = "/org/gnome/settings-daemon/plugins/media-keys/custom-keybindings/custom0/vachin/"
    share_dir = os.path.join(
        os.environ.get("HOME", "~"), ".local", "share", "vachin"
    )

    existing = subprocess.run(
        ["gsettings", "get", schema, "custom-keybindings"],
        capture_output=True, text=True, timeout=5,
    ).stdout.strip()

    if path not in existing:
        if existing == "@as []":
            new_list = f"['{path}']"
        else:
            new_list = existing.replace("]", f", '{path}']")
        subprocess.run(
            ["gsettings", "set", schema, "custom-keybindings", new_list],
            capture_output=True, timeout=5,
        )

    subprocess.run(
        ["gsettings", "set", f"{schema}.custom-keybinding:{path}",
         "name", "Vachin"],
        capture_output=True, timeout=5,
    )
    subprocess.run(
        ["gsettings", "set", f"{schema}.custom-keybinding:{path}",
         "command", f"{share_dir}/vachin.sh"],
        capture_output=True, timeout=5,
    )
    subprocess.run(
        ["gsettings", "set", f"{schema}.custom-keybinding:{path}",
         "binding", sc],
        capture_output=True, timeout=5,
    )
    print(f"Shortcut set: {sc}")


def _shortcut_windows(sc: str, enable: bool) -> None:
    shortcut_path = os.path.join(
        os.environ.get("USERPROFILE", ""), "Desktop", "vachin.lnk"
    )

    if not enable:
        if os.path.exists(shortcut_path):
            os.remove(shortcut_path)
        print("Desktop shortcut removed")
        return

    install_dir = os.path.join(os.environ.get("LOCALAPPDATA", ""), "vachin")
    target = os.path.join(os.environ.get("SYSTEMROOT", "C:\\Windows"), "py.exe")

    if not os.path.exists(target):
        target = "python.exe"

    mod, key = _parse_shortcut(sc)
    mod_map = {"ctrl": "^", "shift": "+", "alt": "%", "super": " "}
    win_mod = "".join(mod_map.get(m.lower(), m) for m in mod)

    ps_code = f"""
    $ws = New-Object -ComObject WScript.Shell
    $s = $ws.CreateShortcut('{shortcut_path}')
    $s.TargetPath = '{target}'
    $s.Arguments = '"{install_dir}\\vachin_core_win.py"'
    $s.WorkingDirectory = '{install_dir}'
    $s.Description = 'Keyboard Layout Mapper'
    $s.HotKey = '{win_mod}+{key.upper()}'
    $s.Save()
    """
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_code], timeout=15)
    print(f"Desktop shortcut created: {win_mod}+{key.upper()}")


def _shortcut_macos(sc: str, enable: bool) -> None:
    if not enable:
        subprocess.run(
            ["defaults", "delete", "pbs", "NSServicesStatus"],
            capture_output=True, timeout=5,
        )
        subprocess.run(["/System/Library/CoreServices/pbs", "-flush"], capture_output=True, timeout=5)
        print("Shortcut removed")
        return

    mod, key = _parse_shortcut(sc)
    mod_map = {"ctrl": "^", "shift": "$", "alt": "~", "cmd": "@"}
    mac_mod = "".join(mod_map.get(m.lower(), m) for m in mod)
    key_equiv = mac_mod + key.upper()

    subprocess.run(
        ["defaults", "write", "pbs", "NSServicesStatus", "-dict-add",
         "com.user.vachin.service",
         "-dict",
         "keyEquivalent", key_equiv,
         "keyModifierFlags", "768"],
        capture_output=True, timeout=5,
    )
    subprocess.run(["/System/Library/CoreServices/pbs", "-flush"], capture_output=True, timeout=5)
    print(f"Shortcut set: {sc}")


def cmd_show(cfg: dict) -> None:
    print(json.dumps(cfg, indent=2))


def cmd_get(cfg: dict, key: str) -> None:
    if key in cfg:
        print(cfg[key])
    else:
        print(f"Unknown key: {key}")
        sys.exit(1)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="vachin-config: manage Vachin configuration")
    sub = parser.add_subparsers(dest="command")

    p_set = sub.add_parser("set", help="Set a config value")
    p_set.add_argument("key", choices=["shortcut", "layout_a", "layout_b", "auto_paste", "restore_clipboard"])
    p_set.add_argument("value", help="New value")

    p_get = sub.add_parser("get", help="Get a config value")
    p_get.add_argument("key", help="Key name")

    sub.add_parser("show", help="Show full config")

    p_sc = sub.add_parser("shortcut", help="Register or unregister the keyboard shortcut")
    p_sc.add_argument("state", choices=["on", "off"], help="on = register, off = unregister")

    p_sync = sub.add_parser("sync", help="Sync config to all installers")

    args = parser.parse_args()
    cfg = load()

    if args.command == "set":
        set_key(cfg, args.key, args.value)
        save(cfg)
        print(f"{args.key} = {cfg[args.key]}")

    elif args.command == "get":
        cmd_get(cfg, args.key)

    elif args.command == "show":
        cmd_show(cfg)

    elif args.command == "shortcut":
        set_shortcut(cfg, args.state == "on")

    elif args.command == "sync":
        set_shortcut(cfg, True)
        print("Config synced")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
