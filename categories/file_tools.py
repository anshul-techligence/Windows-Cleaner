"""
Advanced file tools: large file finder, duplicate finder,
empty folder finder, broken shortcut finder.
"""
from __future__ import annotations
import os
from pathlib import Path
from collections import defaultdict
from core.utils import file_hash, get_size, format_size


def find_large_files(roots: list[Path], min_size_mb: int = 100) -> list[dict]:
    min_bytes = min_size_mb * 1024 * 1024
    results = []
    for root in roots:
        for dirpath, _, files in os.walk(root, onerror=lambda e: None):
            for fname in files:
                f = Path(dirpath) / fname
                try:
                    s = f.stat().st_size
                    if s >= min_bytes:
                        results.append({"path": f, "size": s, "size_str": format_size(s)})
                except (PermissionError, OSError):
                    pass
    results.sort(key=lambda x: x["size"], reverse=True)
    return results


def find_duplicates(roots: list[Path], min_size_kb: int = 1) -> list[list[dict]]:
    min_bytes = min_size_kb * 1024
    size_map: dict[int, list[Path]] = defaultdict(list)
    for root in roots:
        for dirpath, _, files in os.walk(root, onerror=lambda e: None):
            for fname in files:
                f = Path(dirpath) / fname
                try:
                    s = f.stat().st_size
                    if s >= min_bytes:
                        size_map[s].append(f)
                except (PermissionError, OSError):
                    pass

    groups = []
    for size, paths in size_map.items():
        if len(paths) < 2:
            continue
        hash_map: dict[str, list[Path]] = defaultdict(list)
        for p in paths:
            h = file_hash(p)
            if h:
                hash_map[h].append(p)
        for h, dupes in hash_map.items():
            if len(dupes) > 1:
                groups.append([{"path": p, "size": size, "size_str": format_size(size)} for p in dupes])
    return groups


def find_empty_folders(roots: list[Path]) -> list[Path]:
    empties = []
    for root in roots:
        for dirpath, dirs, files in os.walk(root, topdown=False, onerror=lambda e: None):
            p = Path(dirpath)
            if not files and not dirs:
                empties.append(p)
    return empties


def find_broken_shortcuts(roots: list[Path]) -> list[dict]:
    results = []
    for root in roots:
        for dirpath, _, files in os.walk(root, onerror=lambda e: None):
            for fname in files:
                if not fname.endswith(".lnk"):
                    continue
                f = Path(dirpath) / fname
                try:
                    import winreg, ctypes
                    # Use Windows Shell to resolve shortcut target
                    target = _resolve_lnk(f)
                    if target and not Path(target).exists():
                        results.append({"shortcut": f, "target": target})
                except Exception:
                    pass
    return results


def _resolve_lnk(lnk_path: Path) -> str | None:
    try:
        import win32com.client
        shell = win32com.client.Dispatch("WScript.Shell")
        sc = shell.CreateShortCut(str(lnk_path))
        return sc.Targetpath
    except Exception:
        return None


def disk_usage_tree(root: Path, depth: int = 2) -> list[dict]:
    """Return sorted list of (path, size) up to given depth."""
    results = []
    _walk_tree(root, 0, depth, results)
    results.sort(key=lambda x: x["size"], reverse=True)
    return results


def _walk_tree(path: Path, current_depth: int, max_depth: int, out: list):
    if not path.is_dir():
        return
    try:
        size = get_size(path)
        out.append({"path": path, "size": size, "size_str": format_size(size), "depth": current_depth})
        if current_depth < max_depth:
            for child in path.iterdir():
                if child.is_dir():
                    _walk_tree(child, current_depth + 1, max_depth, out)
    except (PermissionError, OSError):
        pass
