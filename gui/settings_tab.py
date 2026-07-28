"""Settings tab: exclusions, scheduled scans, restore points, developer mode toggle."""
import json
import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
from pathlib import Path
from gui.theme import *

SETTINGS_FILE = Path("data/settings.json")
EXCLUSIONS_FILE = Path("data/exclusions.json")


def load_settings() -> dict:
    if SETTINGS_FILE.exists():
        try:
            return json.loads(SETTINGS_FILE.read_text())
        except Exception:
            pass
    return {"developer_mode": False, "dry_run": False, "auto_restore_point": True}


def save_settings(s: dict):
    SETTINGS_FILE.parent.mkdir(exist_ok=True)
    SETTINGS_FILE.write_text(json.dumps(s, indent=2))


def load_exclusions() -> list[str]:
    if EXCLUSIONS_FILE.exists():
        try:
            return json.loads(EXCLUSIONS_FILE.read_text())
        except Exception:
            pass
    return []


def save_exclusions(excl: list[str]):
    EXCLUSIONS_FILE.parent.mkdir(exist_ok=True)
    EXCLUSIONS_FILE.write_text(json.dumps(excl, indent=2))


class SettingsTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.settings = load_settings()
        self.exclusions = load_exclusions()
        self._build()

    def _build(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=8, pady=8)
        nb.add(self._general_pane(nb), text="General")
        nb.add(self._exclusions_pane(nb), text="Exclusions")
        nb.add(self._restore_pane(nb), text="Restore Points")

    def _general_pane(self, parent):
        f = ttk.Frame(parent, padding=16)
        self._dev_var = tk.BooleanVar(value=self.settings.get("developer_mode", False))
        self._dry_var = tk.BooleanVar(value=self.settings.get("dry_run", False))
        self._rp_var = tk.BooleanVar(value=self.settings.get("auto_restore_point", True))

        ttk.Checkbutton(f, text="Developer Mode (show dev tool caches)",
                        variable=self._dev_var, command=self._save).pack(anchor="w", pady=4)
        ttk.Checkbutton(f, text="Dry Run (preview only, don't delete)",
                        variable=self._dry_var, command=self._save).pack(anchor="w", pady=4)
        ttk.Checkbutton(f, text="Auto-create restore point before cleaning",
                        variable=self._rp_var, command=self._save).pack(anchor="w", pady=4)
        return f

    def _exclusions_pane(self, parent):
        f = ttk.Frame(parent, padding=8)
        ttk.Label(f, text="Paths excluded from cleaning:", font=FONT_BOLD).pack(anchor="w")

        frame = ttk.Frame(f)
        frame.pack(fill="both", expand=True, pady=4)
        self.excl_list = tk.Listbox(frame, bg=CARD, fg=FG, font=FONT_MONO,
                                    selectmode="extended", relief="flat")
        sb = ttk.Scrollbar(frame, command=self.excl_list.yview)
        self.excl_list.configure(yscrollcommand=sb.set)
        self.excl_list.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        for e in self.exclusions:
            self.excl_list.insert("end", e)

        ctrl = ttk.Frame(f)
        ctrl.pack(fill="x", pady=4)
        self._excl_var = tk.StringVar()
        ttk.Entry(ctrl, textvariable=self._excl_var, width=40).pack(side="left", padx=(0, 4))
        ttk.Button(ctrl, text="Add", command=self._add_excl).pack(side="left", padx=(0, 4))
        ttk.Button(ctrl, text="Remove Selected", command=self._remove_excl,
                   style="Secondary.TButton").pack(side="left")
        return f

    def _restore_pane(self, parent):
        f = ttk.Frame(parent, padding=16)
        ttk.Label(f, text="System Restore Points", font=FONT_BOLD).pack(anchor="w", pady=(0, 8))
        ttk.Button(f, text="Create Restore Point Now",
                   command=self._create_restore_point).pack(anchor="w")
        self._rp_status = ttk.Label(f, text="", style="Sub.TLabel")
        self._rp_status.pack(anchor="w", pady=4)
        return f

    def _save(self):
        self.settings["developer_mode"] = self._dev_var.get()
        self.settings["dry_run"] = self._dry_var.get()
        self.settings["auto_restore_point"] = self._rp_var.get()
        save_settings(self.settings)
        self.app.apply_settings(self.settings)

    def _add_excl(self):
        val = self._excl_var.get().strip()
        if val and val not in self.exclusions:
            self.exclusions.append(val)
            self.excl_list.insert("end", val)
            save_exclusions(self.exclusions)
            self._excl_var.set("")

    def _remove_excl(self):
        sel = list(self.excl_list.curselection())
        for idx in reversed(sel):
            self.excl_list.delete(idx)
            self.exclusions.pop(idx)
        save_exclusions(self.exclusions)

    def _create_restore_point(self):
        self._rp_status.configure(text="Creating restore point...")
        try:
            script = (
                'Checkpoint-Computer -Description "Cleaner Pro Backup" '
                '-RestorePointType "MODIFY_SETTINGS"'
            )
            subprocess.run(
                ["powershell", "-Command", script],
                check=True, capture_output=True, timeout=60
            )
            self._rp_status.configure(text="✓ Restore point created", foreground=SUCCESS)
        except Exception as e:
            self._rp_status.configure(text=f"Failed: {e}", foreground=DANGER)
