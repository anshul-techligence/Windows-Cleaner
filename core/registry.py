"""
Registry cleaner: finds orphaned keys (uninstall entries, MUI cache, etc.)
Returns list of (key_path, value_name, description) tuples.
"""
from __future__ import annotations
import winreg
import logging
from pathlib import Path

log = logging.getLogger(__name__)

UNINSTALL_KEYS = [
    (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
    (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
    (winreg.HKEY_CURRENT_USER,  r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
]

MUI_CACHE = (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Classes\Local Settings\Software\Microsoft\Windows\Shell\MuiCache")
APP_PATHS = (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths")


def _open(hive, subkey):
    try:
        return winreg.OpenKey(hive, subkey, 0, winreg.KEY_READ)
    except FileNotFoundError:
        return None


def scan_orphaned_uninstall() -> list[dict]:
    findings = []
    for hive, base in UNINSTALL_KEYS:
        key = _open(hive, base)
        if not key:
            continue
        i = 0
        while True:
            try:
                sub = winreg.EnumKey(key, i)
                i += 1
                sub_key = _open(hive, f"{base}\\{sub}")
                if not sub_key:
                    continue
                try:
                    install_loc, _ = winreg.QueryValueEx(sub_key, "InstallLocation")
                    if install_loc and not Path(install_loc).exists():
                        try:
                            name, _ = winreg.QueryValueEx(sub_key, "DisplayName")
                        except FileNotFoundError:
                            name = sub
                        findings.append({
                            "hive": hive,
                            "key": f"{base}\\{sub}",
                            "description": f"Orphaned uninstall entry: {name} (location missing)",
                        })
                except FileNotFoundError:
                    pass
                finally:
                    sub_key.Close()
            except OSError:
                break
        key.Close()
    return findings


def scan_mui_cache() -> list[dict]:
    findings = []
    hive, base = MUI_CACHE
    key = _open(hive, base)
    if not key:
        return findings
    i = 0
    while True:
        try:
            name, val, _ = winreg.EnumValue(key, i)
            i += 1
            if name.endswith(".FriendlyAppName"):
                continue
            exe = name.split(",")[0]
            if exe and not Path(exe).exists():
                findings.append({
                    "hive": hive,
                    "key": base,
                    "value": name,
                    "description": f"MUI cache for missing exe: {exe}",
                })
        except OSError:
            break
    key.Close()
    return findings


def scan_app_paths() -> list[dict]:
    findings = []
    hive, base = APP_PATHS
    key = _open(hive, base)
    if not key:
        return findings
    i = 0
    while True:
        try:
            sub = winreg.EnumKey(key, i)
            i += 1
            sub_key = _open(hive, f"{base}\\{sub}")
            if not sub_key:
                continue
            try:
                val, _ = winreg.QueryValueEx(sub_key, "")
                if val and not Path(val).exists():
                    findings.append({
                        "hive": hive,
                        "key": f"{base}\\{sub}",
                        "description": f"App Paths entry for missing exe: {val}",
                    })
            except FileNotFoundError:
                pass
            finally:
                sub_key.Close()
        except OSError:
            break
    key.Close()
    return findings


def full_registry_scan() -> list[dict]:
    results = []
    results.extend(scan_orphaned_uninstall())
    results.extend(scan_mui_cache())
    results.extend(scan_app_paths())
    return results


def delete_registry_entry(hive, key_path: str, value_name: str | None = None) -> bool:
    try:
        if value_name:
            k = winreg.OpenKey(hive, key_path, 0, winreg.KEY_SET_VALUE)
            winreg.DeleteValue(k, value_name)
            k.Close()
        else:
            parent, _, child = key_path.rpartition("\\")
            k = winreg.OpenKey(hive, parent, 0, winreg.KEY_ALL_ACCESS)
            winreg.DeleteKey(k, child)
            k.Close()
        return True
    except Exception as e:
        log.warning(f"Registry delete failed {key_path}: {e}")
        return False
