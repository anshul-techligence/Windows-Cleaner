"""Browser cleanup categories for all major browsers."""
from pathlib import Path
from core.scanner import register, ScanItem
from core.utils import expand_env, iter_files

LOCAL = expand_env("%LOCALAPPDATA%")
APPDATA = expand_env("%APPDATA%")

BROWSER_PROFILES = {
    "chrome":    LOCAL / "Google/Chrome/User Data",
    "edge":      LOCAL / "Microsoft/Edge/User Data",
    "brave":     LOCAL / "BraveSoftware/Brave-Browser/User Data",
    "opera":     APPDATA / "Opera Software/Opera Stable",
    "opera_gx":  APPDATA / "Opera Software/Opera GX Stable",
    "vivaldi":   LOCAL / "Vivaldi/User Data",
    "chromium":  LOCAL / "Chromium/User Data",
    "arc":       LOCAL / "Packages/TheBrowserCompany.Arc_ttt1ap7aakyb4/LocalCache/Local/Arc/User Data",
}

FIREFOX_BASE = APPDATA / "Mozilla/Firefox/Profiles"

CHROMIUM_CACHE_DIRS = [
    "Cache", "Cache2", "Code Cache", "GPUCache", "ShaderCache",
    "Service Worker/CacheStorage", "Service Worker/ScriptCache",
    "Network", "Media Cache", "IndexedDB", "databases",
    "WebRTC Logs", "crash reports", "Crashpad/reports",
]

CHROMIUM_SAFE_FILES = [
    "Visited Links", "Top Sites", "Favicons",
]


def _scan_chromium_profile(profile_dir: Path, browser: str) -> list[ScanItem]:
    items = []
    if not profile_dir.exists():
        return items
    # Scan all profiles (Default, Profile 1, Profile 2, ...)
    profiles = [profile_dir / "Default"] + list(profile_dir.glob("Profile *"))
    for prof in profiles:
        if not prof.is_dir():
            continue
        for cache_dir in CHROMIUM_CACHE_DIRS:
            d = prof / cache_dir
            if d.exists():
                for f in iter_files(d):
                    if f.is_file():
                        items.append(ScanItem(f, description=f"{browser} {cache_dir}"))
        # Safe standalone files
        for fname in CHROMIUM_SAFE_FILES:
            f = prof / fname
            if f.is_file():
                items.append(ScanItem(f, description=f"{browser} {fname}"))
    # Top-level cache
    for cache_dir in ["GrShaderCache", "ShaderCache"]:
        d = profile_dir / cache_dir
        if d.exists():
            for f in iter_files(d):
                if f.is_file():
                    items.append(ScanItem(f, description=f"{browser} {cache_dir}"))
    return items


def _scan_firefox_profiles() -> list[ScanItem]:
    items = []
    if not FIREFOX_BASE.exists():
        return items
    for prof in FIREFOX_BASE.iterdir():
        if not prof.is_dir():
            continue
        for subdir in ["cache2", "startupCache", "thumbnails", "crashes/submitted", "crashes/events"]:
            d = prof / subdir
            if d.exists():
                for f in iter_files(d):
                    if f.is_file():
                        items.append(ScanItem(f, description=f"Firefox {subdir}"))
        # storage/default (IndexedDB etc.)
        for f in iter_files(prof / "storage/default"):
            if f.is_file():
                items.append(ScanItem(f, description="Firefox IndexedDB/storage"))
    return items


for _browser, _path in BROWSER_PROFILES.items():
    def _make_scanner(b, p):
        @register(f"browser_{b}", f"{b.replace('_',' ').title()} Cache")
        def _scanner(browser=b, path=p):
            return _scan_chromium_profile(path, browser)
        return _scanner
    _make_scanner(_browser, _path)


@register("browser_firefox", "Firefox Cache")
def scan_firefox():
    return _scan_firefox_profiles()
