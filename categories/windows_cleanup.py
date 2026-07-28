"""Windows system cleanup categories."""
import os
import subprocess
from pathlib import Path
from core.scanner import register, ScanItem
from core.utils import expand_env, iter_files, get_size

TEMP = expand_env("%TEMP%")
WIN_TEMP = Path("C:/Windows/Temp")
PREFETCH = Path("C:/Windows/Prefetch")
RECYCLE = Path("C:/\$Recycle.Bin")


@register("win_temp", "Windows Temp Files")
def scan_win_temp():
    items = []
    for root in [TEMP, WIN_TEMP]:
        for f in iter_files(root):
            if f.is_file():
                items.append(ScanItem(f, description="Temporary file"))
    return items


@register("win_prefetch", "Prefetch Files")
def scan_prefetch():
    items = []
    for f in iter_files(PREFETCH, ["*.pf"]):
        items.append(ScanItem(f, description="Prefetch cache"))
    return items


@register("win_recycle", "Recycle Bin")
def scan_recycle():
    items = []
    for f in iter_files(RECYCLE):
        if f.is_file() and not f.name.startswith("desktop.ini"):
            items.append(ScanItem(f, description="Deleted file in Recycle Bin"))
    return items


@register("win_event_logs", "Windows Event Logs")
def scan_event_logs():
    log_dir = Path("C:/Windows/System32/winevt/Logs")
    items = []
    for f in iter_files(log_dir, ["*.evtx"]):
        s = get_size(f)
        if s > 0:
            items.append(ScanItem(f, size=s, description="Event log"))
    return items


@register("win_crash_dumps", "Crash & Memory Dumps")
def scan_crash_dumps():
    dirs = [
        Path("C:/Windows/Minidump"),
        Path("C:/Windows/MEMORY.DMP"),
        expand_env("%LOCALAPPDATA%/CrashDumps"),
        expand_env("%APPDATA%/Microsoft/Windows/WER/ReportArchive"),
        expand_env("%APPDATA%/Microsoft/Windows/WER/ReportQueue"),
    ]
    items = []
    for d in dirs:
        if d.is_file():
            items.append(ScanItem(d, description="Memory dump"))
        elif d.is_dir():
            for f in iter_files(d, ["*.dmp", "*.mdmp", "*.hdmp"]):
                items.append(ScanItem(f, description="Crash/memory dump"))
    return items


@register("win_thumbnail_cache", "Thumbnail & Icon Cache")
def scan_thumbnail_cache():
    dirs = [
        expand_env("%LOCALAPPDATA%/Microsoft/Windows/Explorer"),
    ]
    items = []
    for d in dirs:
        for f in iter_files(d, ["thumbcache_*.db", "iconcache_*.db"]):
            items.append(ScanItem(f, description="Thumbnail/icon cache"))
    return items


@register("win_font_cache", "Font Cache")
def scan_font_cache():
    items = []
    for f in iter_files(Path("C:/Windows/ServiceProfiles/LocalService/AppData/Local"), ["*.dat"]):
        if "FontCache" in f.name:
            items.append(ScanItem(f, description="Font cache"))
    return items


@register("win_update_cache", "Windows Update Cache")
def scan_update_cache():
    dirs = [
        Path("C:/Windows/SoftwareDistribution/Download"),
        Path("C:/Windows/SoftwareDistribution/DataStore/Logs"),
    ]
    items = []
    for d in dirs:
        for f in iter_files(d):
            if f.is_file():
                items.append(ScanItem(f, description="Windows Update cache"))
    return items


@register("win_delivery_opt", "Delivery Optimization Cache")
def scan_delivery_opt():
    d = Path("C:/Windows/ServiceProfiles/NetworkService/AppData/Local/Microsoft/Windows/DeliveryOptimization/Cache")
    items = []
    for f in iter_files(d):
        if f.is_file():
            items.append(ScanItem(f, description="Delivery Optimization cache"))
    return items


@register("win_defender_cache", "Windows Defender Cache")
def scan_defender():
    dirs = [
        Path("C:/ProgramData/Microsoft/Windows Defender/Scans/History"),
        Path("C:/ProgramData/Microsoft/Windows Defender/LocalCopy"),
    ]
    items = []
    for d in dirs:
        for f in iter_files(d):
            if f.is_file():
                items.append(ScanItem(f, description="Defender scan history/cache"))
    return items


@register("win_print_spooler", "Print Spooler Queue")
def scan_print_spooler():
    d = Path("C:/Windows/System32/spool/PRINTERS")
    items = []
    for f in iter_files(d, ["*.SPL", "*.SHD"]):
        items.append(ScanItem(f, description="Print spooler file"))
    return items


@register("win_directx_shader", "DirectX Shader Cache")
def scan_directx_shader():
    d = expand_env("%LOCALAPPDATA%/D3DSCache")
    items = []
    for f in iter_files(d):
        if f.is_file():
            items.append(ScanItem(f, description="DirectX shader cache"))
    return items


@register("win_gpu_cache", "GPU Driver Caches")
def scan_gpu_cache():
    dirs = [
        expand_env("%LOCALAPPDATA%/NVIDIA/DXCache"),
        expand_env("%LOCALAPPDATA%/NVIDIA/GLCache"),
        expand_env("%LOCALAPPDATA%/AMD/DxCache"),
        expand_env("%LOCALAPPDATA%/Intel/ShaderCache"),
    ]
    items = []
    for d in dirs:
        for f in iter_files(d):
            if f.is_file():
                items.append(ScanItem(f, description="GPU driver cache"))
    return items


@register("win_installer_cache", "Installer Leftovers")
def scan_installer_cache():
    dirs = [
        Path("C:/Windows/Installer/$PatchCache$"),
        expand_env("%TEMP%/Low"),
    ]
    items = []
    for d in dirs:
        for f in iter_files(d, ["*.msi", "*.msp", "*.tmp"]):
            items.append(ScanItem(f, description="Installer leftover"))
    return items


@register("win_winsxs_backup", "WinSxS Backup Components")
def scan_winsxs():
    # Only report size; actual cleanup via DISM
    d = Path("C:/Windows/WinSxS/Backup")
    items = []
    for f in iter_files(d):
        if f.is_file():
            items.append(ScanItem(f, description="WinSxS backup component"))
    return items


@register("win_old", "Windows.old Folder")
def scan_windows_old():
    d = Path("C:/Windows.old")
    if d.exists():
        return [ScanItem(d, description="Previous Windows installation")]
    return []
