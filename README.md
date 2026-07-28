# Windows Cleaner Pro

A comprehensive Windows system maintenance tool built in Python with tkinter.

## Features

- **Deep Windows Cleanup**: Temp files, prefetch, recycle bin, event logs, crash dumps, thumbnail/icon/font caches, Windows Update cache, Delivery Optimization, Defender cache, print spooler, DirectX/GPU shader caches, installer leftovers, WinSxS backups, Windows.old
- **Browser Cleaning**: Chrome, Edge, Firefox, Brave, Opera, Opera GX, Vivaldi, Arc, Chromium — cache, GPU cache, code cache, service workers, IndexedDB, WebRTC logs, shader cache, crash reports
- **App Cleanup**: Adobe, Steam, Epic Games, Discord, Spotify, OBS, Docker, JetBrains, VS Code, Visual Studio, Autodesk, WSL
- **Developer Mode**: pip, conda, poetry, uv, npm, yarn, pnpm, bun, cargo, go, gradle, maven, Flutter, Unity, Android, CUDA, PyTorch, Hugging Face, Ollama
- **File Tools**: Large file finder, duplicate finder, empty folder finder, broken shortcut finder
- **Registry Cleaner**: Orphaned uninstall entries, MUI cache, App Paths — with preview before deletion
- **System Manager**: Startup programs, scheduled tasks, Windows services, uninstall manager
- **Disk Analyzer**: Visual tree with bar chart
- **Privacy Cleaner**: MRU lists, run history, search history, typed URLs
- **Optimization Tweaks**: Telemetry, Cortana, advertising ID, power plans, DNS flush
- **Safety**: Dry-run mode, per-category selection, restore point creation, undo log, exclusions

## Requirements

```
Python 3.11+
pywin32 (for shortcut resolution)
```

## Install & Run

```bash
pip install pywin32
python main.py
```

Run as Administrator for full access to system directories.

## Architecture

```
main.py                  # Entry point
core/
  utils.py               # Shared utilities
  scanner.py             # Scan engine + category registry
  cleaner.py             # Deletion engine + undo log
  registry.py            # Registry scanner/cleaner
categories/
  windows_cleanup.py     # Windows system categories
  browser_cleanup.py     # Browser categories
  app_cleanup.py         # Application categories
  developer_cleanup.py   # Developer tool caches
  file_tools.py          # Large files, duplicates, etc.
gui/
  app.py                 # Main window
  theme.py               # Dark theme + widget helpers
  dashboard.py           # Dashboard tab
  cleaner_tab.py         # Cleaner tab with category tree
  file_tools_tab.py      # File tools tab
  registry_tab.py        # Registry cleaner tab
  system_manager_tab.py  # Startup/tasks/services/uninstall
  disk_analyzer_tab.py   # Disk usage analyzer
  privacy_tab.py         # Privacy + tweaks
  settings_tab.py        # Settings, exclusions, restore points
data/
  settings.json          # User settings
  exclusions.json        # Excluded paths
logs/
  cleaner.log            # Application log
  undo_log.json          # Undo history
```
