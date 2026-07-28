import os
import shutil
import ctypes
import winreg
import hashlib
import logging
from pathlib import Path
from typing import Generator

log = logging.getLogger(__name__)


def format_size(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} PB"


def get_size(path: str | Path) -> int:
    p = Path(path)
    try:
        if p.is_file():
            return p.stat().st_size
        total = 0
        for f in p.rglob("*"):
            try:
                if f.is_file():
                    total += f.stat().st_size
            except (PermissionError, OSError):
                pass
        return total
    except (PermissionError, OSError):
        return 0


def iter_files(path: str | Path, patterns: list[str] = None) -> Generator[Path, None, None]:
    p = Path(path)
    if not p.exists():
        return
    try:
        if patterns:
            for pat in patterns:
                yield from p.rglob(pat)
        else:
            yield from p.rglob("*")
    except (PermissionError, OSError):
        pass


def safe_delete(path: Path, dry_run: bool = False) -> tuple[bool, int]:
    """Delete file or directory. Returns (success, bytes_freed)."""
    try:
        size = get_size(path)
        if dry_run:
            return True, size
        if path.is_file() or path.is_symlink():
            path.unlink(missing_ok=True)
        elif path.is_dir():
            shutil.rmtree(path, ignore_errors=True)
        return True, size
    except (PermissionError, OSError) as e:
        log.warning(f"Cannot delete {path}: {e}")
        return False, 0


def expand_env(path: str) -> Path:
    return Path(os.path.expandvars(path))


def is_admin() -> bool:
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False


def file_hash(path: Path, block=65536) -> str | None:
    h = hashlib.md5()
    try:
        with open(path, "rb") as f:
            while chunk := f.read(block):
                h.update(chunk)
        return h.hexdigest()
    except (PermissionError, OSError):
        return None


def open_reg_key(hive, subkey: str):
    try:
        return winreg.OpenKey(hive, subkey, 0, winreg.KEY_READ)
    except FileNotFoundError:
        return None


def reg_value(hive, subkey: str, name: str):
    key = open_reg_key(hive, subkey)
    if not key:
        return None
    try:
        val, _ = winreg.QueryValueEx(key, name)
        return val
    except FileNotFoundError:
        return None
    finally:
        key.Close()
