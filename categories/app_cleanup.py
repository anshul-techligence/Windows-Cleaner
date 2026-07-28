"""App-specific cleanup: Adobe, Steam, Discord, Spotify, Epic, Docker, etc."""
from pathlib import Path
from core.scanner import register, ScanItem
from core.utils import expand_env, iter_files

LOCAL = expand_env("%LOCALAPPDATA%")
APPDATA = expand_env("%APPDATA%")
PROGRAMDATA = Path("C:/ProgramData")


def _collect(dirs: list[Path], desc: str, patterns: list[str] = None) -> list[ScanItem]:
    items = []
    for d in dirs:
        for f in iter_files(d, patterns):
            if f.is_file():
                items.append(ScanItem(f, description=desc))
    return items


@register("app_adobe", "Adobe Cache")
def scan_adobe():
    dirs = [
        LOCAL / "Adobe/Common/Media Cache Files",
        LOCAL / "Adobe/Common/Media Cache",
        APPDATA / "Adobe/Common/Media Cache Files",
        LOCAL / "Temp/Adobe",
        PROGRAMDATA / "Adobe/Setup",
    ]
    return _collect(dirs, "Adobe cache/temp")


@register("app_steam", "Steam Cache & Logs")
def scan_steam():
    steam = Path("C:/Program Files (x86)/Steam")
    dirs = [
        steam / "logs",
        steam / "appcache",
        steam / "depotcache",
        LOCAL / "Steam/htmlcache",
    ]
    return _collect(dirs, "Steam cache/log")


@register("app_epic", "Epic Games Cache")
def scan_epic():
    dirs = [
        LOCAL / "EpicGamesLauncher/Saved/Logs",
        LOCAL / "EpicGamesLauncher/Saved/webcache",
        LOCAL / "EpicGamesLauncher/Saved/HttpRequestCache",
    ]
    return _collect(dirs, "Epic Games cache/log")


@register("app_discord", "Discord Cache")
def scan_discord():
    dirs = [
        APPDATA / "discord/Cache",
        APPDATA / "discord/Code Cache",
        APPDATA / "discord/GPUCache",
        APPDATA / "discord/logs",
    ]
    return _collect(dirs, "Discord cache/log")


@register("app_spotify", "Spotify Cache")
def scan_spotify():
    dirs = [
        LOCAL / "Spotify/Data",
        LOCAL / "Spotify/Storage",
        APPDATA / "Spotify/Data",
    ]
    return _collect(dirs, "Spotify cache")


@register("app_obs", "OBS Cache & Logs")
def scan_obs():
    dirs = [
        APPDATA / "obs-studio/logs",
        APPDATA / "obs-studio/crashes",
    ]
    return _collect(dirs, "OBS log/crash")


@register("app_docker", "Docker Cache")
def scan_docker():
    dirs = [
        LOCAL / "Docker/log",
        APPDATA / "Docker/log",
    ]
    return _collect(dirs, "Docker log")


@register("app_jetbrains", "JetBrains IDE Caches")
def scan_jetbrains():
    items = []
    for d in LOCAL.glob("JetBrains/*"):
        for sub in ["caches", "log", "tmp"]:
            for f in iter_files(d / sub):
                if f.is_file():
                    items.append(ScanItem(f, description=f"JetBrains {d.name} {sub}"))
    return items


@register("app_vscode", "VS Code Cache")
def scan_vscode():
    dirs = [
        APPDATA / "Code/Cache",
        APPDATA / "Code/CachedData",
        APPDATA / "Code/Code Cache",
        APPDATA / "Code/GPUCache",
        APPDATA / "Code/logs",
    ]
    return _collect(dirs, "VS Code cache/log")


@register("app_visualstudio", "Visual Studio Cache")
def scan_visual_studio():
    dirs = [
        LOCAL / "Microsoft/VisualStudio",
        APPDATA / "Microsoft/VisualStudio",
    ]
    items = []
    for d in dirs:
        for sub in d.glob("*/ComponentModelCache"):
            for f in iter_files(sub):
                if f.is_file():
                    items.append(ScanItem(f, description="Visual Studio component cache"))
        for sub in d.glob("*/ActivityLog.xml"):
            if sub.is_file():
                items.append(ScanItem(sub, description="Visual Studio activity log"))
    return items


@register("app_autodesk", "Autodesk Cache")
def scan_autodesk():
    dirs = [
        APPDATA / "Autodesk",
        LOCAL / "Autodesk",
    ]
    items = []
    for d in dirs:
        for sub in ["Logs", "Cache", "Temp"]:
            for f in iter_files(d / sub):
                if f.is_file():
                    items.append(ScanItem(f, description="Autodesk cache/log"))
    return items


@register("app_wsl", "WSL Temp Files")
def scan_wsl():
    dirs = [
        LOCAL / "Packages",
    ]
    items = []
    for d in dirs:
        for pkg in d.glob("CanonicalGroupLimited*"):
            for f in iter_files(pkg / "LocalState/rootfs/tmp"):
                if f.is_file():
                    items.append(ScanItem(f, description="WSL /tmp file"))
    return items
