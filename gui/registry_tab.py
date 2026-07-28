"""Registry Cleaner tab."""
import tkinter as tk
from tkinter import ttk, messagebox
import threading
from gui.theme import *
from core.registry import full_registry_scan, delete_registry_entry
import winreg


class RegistryTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._findings = []
        self._build()

    def _build(self):
        ctrl = ttk.Frame(self, padding=12)
        ctrl.pack(fill="x")
        ttk.Label(ctrl, text="Registry Cleaner", font=FONT_BOLD).pack(side="left")
        ttk.Button(ctrl, text="Scan Registry", command=self._scan).pack(side="left", padx=8)
        ttk.Button(ctrl, text="Delete Selected", command=self._delete,
                   style="Secondary.TButton").pack(side="left")
        self._status = ttk.Label(ctrl, text="", style="Sub.TLabel")
        self._status.pack(side="right")

        warn = ttk.Label(self,
                         text="⚠  Registry changes can affect system stability. A restore point is recommended before cleaning.",
                         foreground=WARNING, background=BG, font=FONT_SMALL)
        warn.pack(padx=12, anchor="w")

        cols = ("type", "key", "description")
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=12, pady=8)
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="extended")
        self.tree.heading("type", text="Type")
        self.tree.heading("key", text="Registry Key")
        self.tree.heading("description", text="Description")
        self.tree.column("type", width=120)
        self.tree.column("key", width=350)
        self.tree.column("description", width=300)
        sb = ttk.Scrollbar(frame, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def _scan(self):
        self.tree.delete(*self.tree.get_children())
        self._status.configure(text="Scanning...")
        def run():
            findings = full_registry_scan()
            self.after(0, lambda: self._populate(findings))
        threading.Thread(target=run, daemon=True).start()

    def _populate(self, findings):
        self._findings = findings
        for f in findings:
            kind = "Orphaned Uninstall" if "uninstall" in f.get("description", "").lower() \
                   else "MUI Cache" if "MUI" in f.get("description", "") \
                   else "App Paths"
            self.tree.insert("", "end", values=(kind, f.get("key", ""), f.get("description", "")))
        self._status.configure(text=f"Found {len(findings)} issues")

    def _delete(self):
        sel = self.tree.selection()
        if not sel:
            return
        if not messagebox.askyesno("Confirm", f"Delete {len(sel)} registry entries?"):
            return
        deleted = 0
        for iid in sel:
            idx = self.tree.index(iid)
            if idx < len(self._findings):
                f = self._findings[idx]
                ok = delete_registry_entry(
                    f.get("hive", winreg.HKEY_CURRENT_USER),
                    f.get("key", ""),
                    f.get("value"),
                )
                if ok:
                    self.tree.delete(iid)
                    deleted += 1
        self._status.configure(text=f"Deleted {deleted} entries")
