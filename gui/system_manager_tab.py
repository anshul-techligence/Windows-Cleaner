"""Startup Manager, Scheduled Tasks, Services, Uninstall Manager tabs."""
import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import winreg
from gui.theme import *

STARTUP_KEYS = [
    (winreg.HKEY_CURRENT_USER,  r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"),
    (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run"),
    (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Run"),
]


class SystemManagerTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._build()

    def _build(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=8, pady=8)
        nb.add(_StartupPane(nb), text="Startup Programs")
        nb.add(_TasksPane(nb), text="Scheduled Tasks")
        nb.add(_ServicesPane(nb), text="Windows Services")
        nb.add(_UninstallPane(nb), text="Uninstall Manager")


class _StartupPane(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self._entries = []
        self._build()

    def _build(self):
        ctrl = ttk.Frame(self, padding=8)
        ctrl.pack(fill="x")
        ttk.Button(ctrl, text="Refresh", command=self._load).pack(side="left")
        ttk.Button(ctrl, text="Disable Selected", command=self._disable,
                   style="Secondary.TButton").pack(side="left", padx=4)
        ttk.Button(ctrl, text="Delete Selected", command=self._delete,
                   style="Secondary.TButton").pack(side="left")

        cols = ("name", "command", "hive")
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=8, pady=4)
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="extended")
        self.tree.heading("name", text="Name")
        self.tree.heading("command", text="Command")
        self.tree.heading("hive", text="Scope")
        self.tree.column("name", width=180)
        self.tree.column("command", width=380)
        self.tree.column("hive", width=80)
        sb = ttk.Scrollbar(frame, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self._load()

    def _load(self):
        self.tree.delete(*self.tree.get_children())
        self._entries.clear()
        for hive, subkey in STARTUP_KEYS:
            scope = "User" if hive == winreg.HKEY_CURRENT_USER else "System"
            try:
                key = winreg.OpenKey(hive, subkey, 0, winreg.KEY_READ)
                i = 0
                while True:
                    try:
                        name, val, _ = winreg.EnumValue(key, i)
                        i += 1
                        self._entries.append((hive, subkey, name))
                        self.tree.insert("", "end", values=(name, val, scope))
                    except OSError:
                        break
                key.Close()
            except FileNotFoundError:
                pass

    def _disable(self):
        # Move to disabled key
        sel = self.tree.selection()
        for iid in sel:
            idx = self.tree.index(iid)
            if idx < len(self._entries):
                hive, subkey, name = self._entries[idx]
                try:
                    src = winreg.OpenKey(hive, subkey, 0, winreg.KEY_ALL_ACCESS)
                    val, _ = winreg.QueryValueEx(src, name)
                    disabled_key = subkey.replace("\\Run", "\\Run (disabled)")
                    dst = winreg.CreateKey(hive, disabled_key)
                    winreg.SetValueEx(dst, name, 0, winreg.REG_SZ, val)
                    winreg.DeleteValue(src, name)
                    src.Close(); dst.Close()
                    self.tree.delete(iid)
                except Exception as e:
                    messagebox.showerror("Error", str(e))
        self._load()

    def _delete(self):
        sel = self.tree.selection()
        if not sel or not messagebox.askyesno("Confirm", f"Delete {len(sel)} startup entries?"):
            return
        for iid in sel:
            idx = self.tree.index(iid)
            if idx < len(self._entries):
                hive, subkey, name = self._entries[idx]
                try:
                    key = winreg.OpenKey(hive, subkey, 0, winreg.KEY_ALL_ACCESS)
                    winreg.DeleteValue(key, name)
                    key.Close()
                    self.tree.delete(iid)
                except Exception as e:
                    messagebox.showerror("Error", str(e))
        self._load()


class _TasksPane(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self._build()

    def _build(self):
        ctrl = ttk.Frame(self, padding=8)
        ctrl.pack(fill="x")
        ttk.Button(ctrl, text="Refresh", command=self._load).pack(side="left")
        ttk.Button(ctrl, text="Disable Selected", command=self._disable,
                   style="Secondary.TButton").pack(side="left", padx=4)

        cols = ("name", "status", "next_run", "path")
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=8, pady=4)
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="extended")
        for col, hdr, w in zip(cols, ("Task Name", "Status", "Next Run", "Path"),
                               (200, 80, 160, 300)):
            self.tree.heading(col, text=hdr)
            self.tree.column(col, width=w)
        sb = ttk.Scrollbar(frame, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self._load()

    def _load(self):
        self.tree.delete(*self.tree.get_children())
        try:
            out = subprocess.check_output(
                ["schtasks", "/query", "/fo", "CSV", "/v"],
                stderr=subprocess.DEVNULL, text=True, timeout=15
            )
            lines = out.strip().splitlines()
            if len(lines) < 2:
                return
            for line in lines[1:]:
                parts = [p.strip('"') for p in line.split('","')]
                if len(parts) >= 7:
                    self.tree.insert("", "end", values=(parts[1], parts[3], parts[6], parts[0]))
        except Exception:
            pass

    def _disable(self):
        sel = self.tree.selection()
        for iid in sel:
            name = self.tree.item(iid)["values"][0]
            try:
                subprocess.run(["schtasks", "/change", "/tn", name, "/disable"],
                               check=True, capture_output=True)
                self.tree.set(iid, "status", "Disabled")
            except Exception as e:
                messagebox.showerror("Error", str(e))


class _ServicesPane(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self._build()

    def _build(self):
        ctrl = ttk.Frame(self, padding=8)
        ctrl.pack(fill="x")
        ttk.Button(ctrl, text="Refresh", command=self._load).pack(side="left")
        ttk.Button(ctrl, text="Stop Selected", command=self._stop,
                   style="Secondary.TButton").pack(side="left", padx=4)

        cols = ("name", "display", "status", "start")
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=8, pady=4)
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="extended")
        for col, hdr, w in zip(cols, ("Service Name", "Display Name", "Status", "Start Type"),
                               (160, 240, 80, 100)):
            self.tree.heading(col, text=hdr)
            self.tree.column(col, width=w)
        sb = ttk.Scrollbar(frame, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self._load()

    def _load(self):
        self.tree.delete(*self.tree.get_children())
        try:
            out = subprocess.check_output(
                ["sc", "query", "type=", "all", "state=", "all"],
                stderr=subprocess.DEVNULL, text=True, timeout=15
            )
            # Parse sc query output
            current = {}
            for line in out.splitlines():
                line = line.strip()
                if line.startswith("SERVICE_NAME:"):
                    current = {"name": line.split(":", 1)[1].strip()}
                elif line.startswith("DISPLAY_NAME:") and current:
                    current["display"] = line.split(":", 1)[1].strip()
                elif "STATE" in line and current:
                    parts = line.split()
                    current["status"] = parts[-1] if parts else ""
                elif line == "" and current.get("name"):
                    self.tree.insert("", "end", values=(
                        current.get("name", ""),
                        current.get("display", ""),
                        current.get("status", ""),
                        "",
                    ))
                    current = {}
        except Exception:
            pass

    def _stop(self):
        sel = self.tree.selection()
        for iid in sel:
            name = self.tree.item(iid)["values"][0]
            try:
                subprocess.run(["sc", "stop", name], check=True, capture_output=True)
                self.tree.set(iid, "status", "STOPPED")
            except Exception as e:
                messagebox.showerror("Error", str(e))


class _UninstallPane(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self._entries = []
        self._build()

    def _build(self):
        ctrl = ttk.Frame(self, padding=8)
        ctrl.pack(fill="x")
        ttk.Button(ctrl, text="Refresh", command=self._load).pack(side="left")
        ttk.Button(ctrl, text="Uninstall Selected", command=self._uninstall,
                   style="Secondary.TButton").pack(side="left", padx=4)
        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", lambda *_: self._filter())
        ttk.Entry(ctrl, textvariable=self._search_var, width=24).pack(side="right")
        ttk.Label(ctrl, text="Search:").pack(side="right", padx=4)

        cols = ("name", "version", "publisher", "size")
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=8, pady=4)
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", selectmode="browse")
        for col, hdr, w in zip(cols, ("Application", "Version", "Publisher", "Size"),
                               (260, 100, 200, 80)):
            self.tree.heading(col, text=hdr, command=lambda c=col: self._sort(c))
            self.tree.column(col, width=w)
        sb = ttk.Scrollbar(frame, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self._load()

    def _load(self):
        self._entries.clear()
        KEYS = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall"),
            (winreg.HKEY_CURRENT_USER,  r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"),
        ]
        for hive, base in KEYS:
            try:
                key = winreg.OpenKey(hive, base, 0, winreg.KEY_READ)
                i = 0
                while True:
                    try:
                        sub = winreg.EnumKey(key, i); i += 1
                        sk = winreg.OpenKey(hive, f"{base}\\{sub}", 0, winreg.KEY_READ)
                        def qv(n):
                            try: v, _ = winreg.QueryValueEx(sk, n); return str(v)
                            except: return ""
                        name = qv("DisplayName")
                        if not name:
                            sk.Close(); continue
                        self._entries.append({
                            "name": name, "version": qv("DisplayVersion"),
                            "publisher": qv("Publisher"),
                            "size": qv("EstimatedSize"),
                            "uninstall": qv("UninstallString"),
                        })
                        sk.Close()
                    except OSError:
                        break
                key.Close()
            except FileNotFoundError:
                pass
        self._entries.sort(key=lambda x: x["name"].lower())
        self._render(self._entries)

    def _render(self, entries):
        self.tree.delete(*self.tree.get_children())
        for e in entries:
            size_str = f"{int(e['size'])//1024} MB" if e['size'].isdigit() else ""
            self.tree.insert("", "end", values=(e["name"], e["version"], e["publisher"], size_str))

    def _filter(self):
        q = self._search_var.get().lower()
        filtered = [e for e in self._entries if q in e["name"].lower() or q in e["publisher"].lower()]
        self._render(filtered)

    def _sort(self, col):
        key_map = {"name": "name", "version": "version", "publisher": "publisher"}
        k = key_map.get(col, "name")
        self._entries.sort(key=lambda x: x[k].lower())
        self._render(self._entries)

    def _uninstall(self):
        sel = self.tree.selection()
        if not sel:
            return
        name = self.tree.item(sel[0])["values"][0]
        entry = next((e for e in self._entries if e["name"] == name), None)
        if not entry or not entry["uninstall"]:
            messagebox.showinfo("Info", "No uninstall command found.")
            return
        if messagebox.askyesno("Uninstall", f"Run uninstaller for:\n{name}?"):
            import subprocess
            subprocess.Popen(entry["uninstall"], shell=True)
