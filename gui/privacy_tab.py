"""Privacy Cleaner and Windows Optimization Tweaks tabs."""
import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import winreg
from gui.theme import *


PRIVACY_ITEMS = [
    ("Recent Files (MRU)", r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\RecentDocs"),
    ("Run History", r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\RunMRU"),
    ("Search History", r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\WordWheelQuery"),
    ("Open/Save Dialog History", r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\ComDlg32\OpenSavePidlMRU"),
    ("Typed URLs (IE/Edge)", r"SOFTWARE\Microsoft\Internet Explorer\TypedURLs"),
    ("Network Passwords (prompt only)", None),
]

TWEAKS = [
    ("Disable Telemetry (DiagTrack service)", "sc config DiagTrack start= disabled && sc stop DiagTrack"),
    ("Disable Cortana", 'reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\Windows Search" /v AllowCortana /t REG_DWORD /d 0 /f'),
    ("Disable Windows Tips & Suggestions", 'reg add "HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\ContentDeliveryManager" /v SoftLandingEnabled /t REG_DWORD /d 0 /f'),
    ("Disable Activity History", 'reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\System" /v EnableActivityFeed /t REG_DWORD /d 0 /f'),
    ("Disable Advertising ID", 'reg add "HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\AdvertisingInfo" /v Enabled /t REG_DWORD /d 0 /f'),
    ("Enable Ultimate Performance Power Plan", "powercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61"),
    ("Disable Hibernation (frees hiberfil.sys)", "powercfg -h off"),
    ("Clear DNS Cache", "ipconfig /flushdns"),
    ("Flush Windows Store Cache", "wsreset.exe"),
]


class PrivacyTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._build()

    def _build(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=8, pady=8)
        nb.add(self._privacy_pane(nb), text="Privacy Cleaner")
        nb.add(self._tweaks_pane(nb), text="Optimization Tweaks")

    def _privacy_pane(self, parent):
        f = ttk.Frame(parent, padding=12)
        ttk.Label(f, text="Select items to clear:", font=FONT_BOLD).pack(anchor="w", pady=(0, 8))
        self._priv_vars = {}
        for label, key in PRIVACY_ITEMS:
            var = tk.BooleanVar(value=True if key else False)
            self._priv_vars[label] = (var, key)
            cb = ttk.Checkbutton(f, text=label, variable=var)
            if not key:
                cb.configure(state="disabled")
            cb.pack(anchor="w", pady=2)

        ttk.Button(f, text="Clear Selected", command=self._clear_privacy).pack(anchor="w", pady=8)
        self._priv_status = ttk.Label(f, text="", style="Sub.TLabel")
        self._priv_status.pack(anchor="w")
        return f

    def _clear_privacy(self):
        cleared = 0
        for label, (var, key) in self._priv_vars.items():
            if not var.get() or not key:
                continue
            try:
                k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key, 0, winreg.KEY_ALL_ACCESS)
                # Delete all values
                while True:
                    try:
                        name, _, _ = winreg.EnumValue(k, 0)
                        winreg.DeleteValue(k, name)
                        cleared += 1
                    except OSError:
                        break
                k.Close()
            except FileNotFoundError:
                pass
            except Exception as e:
                messagebox.showerror("Error", f"{label}: {e}")
        self._priv_status.configure(text=f"Cleared {cleared} entries")

    def _tweaks_pane(self, parent):
        f = ttk.Frame(parent, padding=12)
        ttk.Label(f, text="Windows Optimization Tweaks", font=FONT_BOLD).pack(anchor="w", pady=(0, 4))
        ttk.Label(f, text="⚠  Review each tweak before applying. Some require admin rights.",
                  foreground=WARNING, background=BG, font=FONT_SMALL).pack(anchor="w", pady=(0, 8))

        self._tweak_vars = {}
        for label, cmd in TWEAKS:
            row = ttk.Frame(f)
            row.pack(fill="x", pady=2)
            var = tk.BooleanVar(value=False)
            self._tweak_vars[label] = (var, cmd)
            ttk.Checkbutton(row, text=label, variable=var).pack(side="left")

        ttk.Button(f, text="Apply Selected Tweaks", command=self._apply_tweaks).pack(anchor="w", pady=8)
        self._tweak_status = ttk.Label(f, text="", style="Sub.TLabel")
        self._tweak_status.pack(anchor="w")
        return f

    def _apply_tweaks(self):
        selected = [(l, c) for l, (v, c) in self._tweak_vars.items() if v.get()]
        if not selected:
            return
        names = "\n".join(f"• {l}" for l, _ in selected)
        if not messagebox.askyesno("Confirm Tweaks", f"Apply these tweaks?\n\n{names}"):
            return
        applied = 0
        for label, cmd in selected:
            try:
                subprocess.run(cmd, shell=True, check=True, capture_output=True, timeout=30)
                applied += 1
            except Exception as e:
                messagebox.showerror("Error", f"{label}:\n{e}")
        self._tweak_status.configure(text=f"Applied {applied}/{len(selected)} tweaks")
