"""Main application window."""
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import subprocess
from pathlib import Path

from gui.theme import apply_theme, BG, FG, ACCENT, FONT_BOLD
from gui.dashboard import DashboardTab
from gui.cleaner_tab import CleanerTab
from gui.file_tools_tab import FileToolsTab
from gui.registry_tab import RegistryTab
from gui.system_manager_tab import SystemManagerTab
from gui.disk_analyzer_tab import DiskAnalyzerTab
from gui.privacy_tab import PrivacyTab
from gui.settings_tab import SettingsTab, load_settings, load_exclusions

from core.scanner import run_scan
from core.cleaner import clean
from core.utils import is_admin, format_size

# Import all category modules to register their scanners
import categories.windows_cleanup   # noqa
import categories.browser_cleanup   # noqa
import categories.app_cleanup       # noqa
import categories.developer_cleanup # noqa


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Windows Cleaner Pro")
        self.geometry("1100x720")
        self.minsize(900, 600)
        apply_theme(self)

        self.settings = load_settings()
        self.exclusions = set(load_exclusions())
        self._scan_results = []
        self._scanning = False

        self._build_ui()
        self._check_admin()

    def _build_ui(self):
        # Sidebar navigation
        sidebar = tk.Frame(self, bg="#0d1b2a", width=160)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="🧹", bg="#0d1b2a", fg=ACCENT,
                 font=("Segoe UI", 24)).pack(pady=(20, 4))
        tk.Label(sidebar, text="Cleaner Pro", bg="#0d1b2a", fg=FG,
                 font=FONT_BOLD).pack(pady=(0, 20))

        self._nb = ttk.Notebook(self)
        self._nb.pack(side="right", fill="both", expand=True)

        nav_items = [
            ("🏠  Dashboard", 0),
            ("🗑  Cleaner", 1),
            ("📁  File Tools", 2),
            ("🔧  Registry", 3),
            ("⚙  System", 4),
            ("💾  Disk", 5),
            ("🔒  Privacy", 6),
            ("⚙  Settings", 7),
        ]

        self._dash = DashboardTab(self._nb, self)
        self._cleaner = CleanerTab(self._nb, self)
        self._file_tools = FileToolsTab(self._nb, self)
        self._registry = RegistryTab(self._nb, self)
        self._system = SystemManagerTab(self._nb, self)
        self._disk = DiskAnalyzerTab(self._nb, self)
        self._privacy = PrivacyTab(self._nb, self)
        self._settings = SettingsTab(self._nb, self)

        tabs = [self._dash, self._cleaner, self._file_tools, self._registry,
                self._system, self._disk, self._privacy, self._settings]
        labels = ["Dashboard", "Cleaner", "File Tools", "Registry",
                  "System", "Disk Analyzer", "Privacy", "Settings"]

        for tab, label in zip(tabs, labels):
            self._nb.add(tab, text=label)

        for text, idx in nav_items:
            btn = tk.Button(sidebar, text=text, bg="#0d1b2a", fg=FG,
                            font=("Segoe UI", 9), relief="flat", anchor="w",
                            padx=12, cursor="hand2",
                            command=lambda i=idx: self._nb.select(i))
            btn.pack(fill="x", pady=1)
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg="#1a3a5c"))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg="#0d1b2a"))

    def _check_admin(self):
        if not is_admin():
            self._dash.log("⚠  Not running as Administrator. Some cleanups may be limited.")
            self._dash.log("   Right-click the app and choose 'Run as administrator' for full access.")
        else:
            self._dash.log("✓  Running as Administrator")

    def apply_settings(self, settings: dict):
        self.settings = settings

    def start_scan(self):
        if self._scanning:
            return
        self._scanning = True
        self._dash.log("▶  Starting scan...")
        self._dash.set_progress("Scanning...", 0)

        dev_mode = self.settings.get("developer_mode", False)
        enabled_ids = None  # scan all
        if not dev_mode:
            # Exclude developer categories
            from core.scanner import _SCANNERS
            enabled_ids = {k for k in _SCANNERS if not k.startswith("dev_")}

        def run():
            def progress(label, idx, total):
                pct = (idx / total * 100) if total else 0
                self.after(0, lambda: self._dash.set_progress(f"Scanning: {label}", pct))
                self.after(0, lambda: self._dash.log(f"  → {label}"))

            results = run_scan(
                enabled_ids=enabled_ids,
                exclusions=self.exclusions,
                progress_cb=progress,
            )
            self.after(0, lambda: self._on_scan_done(results))

        threading.Thread(target=run, daemon=True).start()

    def _on_scan_done(self, results):
        self._scan_results = results
        self._scanning = False

        total_items = sum(r.count for r in results)
        total_size = sum(r.total_size for r in results)
        cats = len([r for r in results if r.count > 0])

        self._cleaner.populate(results)
        self._dash.update_stats(total_items, format_size(total_size), cats)
        self._dash.set_progress("Scan complete", 100)
        self._dash.log(f"✓  Scan complete: {total_items} items, {format_size(total_size)} reclaimable")
        self._nb.select(1)  # Switch to Cleaner tab

    def start_clean(self):
        if not self._scan_results:
            messagebox.showinfo("Info", "Run a scan first.")
            return

        selected = self._cleaner.get_selected_results()
        if not selected:
            messagebox.showinfo("Info", "No categories selected.")
            return

        total_size = sum(r.total_size for r in selected)
        dry_run = self.settings.get("dry_run", False)
        mode = "preview" if dry_run else "delete"

        if not dry_run:
            if not messagebox.askyesno(
                "Confirm Clean",
                f"This will delete {format_size(total_size)} of files.\n\n"
                f"Categories: {len(selected)}\n\n"
                "A restore point will be created if enabled in Settings.\n\n"
                "Continue?"
            ):
                return
            if self.settings.get("auto_restore_point", True):
                self._create_restore_point_async()

        self._dash.log(f"▶  Cleaning ({mode})...")

        def run():
            def progress(label, idx, total):
                pct = (idx / total * 100) if total else 0
                self.after(0, lambda: self._dash.set_progress(f"Cleaning: {label}", pct))

            result = clean(selected, dry_run=dry_run, progress_cb=progress)
            self.after(0, lambda: self._on_clean_done(result))

        threading.Thread(target=run, daemon=True).start()

    def _on_clean_done(self, result: dict):
        freed = result["freed_str"]
        failed = result["failed"]
        dry = result["dry_run"]
        mode = "Would free" if dry else "Freed"
        self._dash.update_freed(freed)
        self._dash.set_progress("Clean complete", 100)
        self._dash.log(f"✓  {mode}: {freed} | Failed: {failed}")
        if not dry:
            messagebox.showinfo("Clean Complete", f"{mode}: {freed}\nFailed: {failed}")

    def _create_restore_point_async(self):
        def run():
            try:
                script = ('Checkpoint-Computer -Description "Cleaner Pro" '
                          '-RestorePointType "MODIFY_SETTINGS"')
                subprocess.run(["powershell", "-Command", script],
                               capture_output=True, timeout=60)
                self.after(0, lambda: self._dash.log("✓  Restore point created"))
            except Exception as e:
                self.after(0, lambda: self._dash.log(f"⚠  Restore point failed: {e}"))
        threading.Thread(target=run, daemon=True).start()

    def show_undo(self):
        from core.cleaner import UNDO_LOG
        import json
        if not UNDO_LOG.exists():
            messagebox.showinfo("Undo", "No undo history found.")
            return
        try:
            sessions = json.loads(UNDO_LOG.read_text())
        except Exception:
            messagebox.showerror("Error", "Could not read undo log.")
            return
        if not sessions:
            messagebox.showinfo("Undo", "No sessions to undo.")
            return

        last = sessions[-1]
        paths = last.get("paths", [])
        ts = last.get("timestamp", "")
        msg = f"Last clean: {ts}\n{len(paths)} files deleted.\n\nNote: Files cannot be restored automatically (they were permanently deleted).\nUse a restore point to revert system state."
        messagebox.showinfo("Undo History", msg)
