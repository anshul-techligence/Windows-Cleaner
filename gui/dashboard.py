"""Dashboard tab: summary stats and quick actions."""
import tkinter as tk
from tkinter import ttk
from gui.theme import *


class DashboardTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.configure(style="TFrame")
        self._build()

    def _build(self):
        # Header
        hdr = ttk.Frame(self, padding=(24, 20, 24, 10))
        hdr.pack(fill="x")
        ttk.Label(hdr, text="🧹 Windows Cleaner Pro", style="Title.TLabel").pack(side="left")
        ttk.Label(hdr, text="  Advanced System Maintenance", style="Sub.TLabel").pack(side="left", pady=(6, 0))

        sep = tk.Frame(self, bg=BG3, height=1)
        sep.pack(fill="x", padx=24)

        # Stat cards row
        self.stats_frame = ttk.Frame(self, padding=(24, 16))
        self.stats_frame.pack(fill="x")

        self.card_found = self._stat("Files Found", "—", FG2)
        self.card_size = self._stat("Reclaimable", "—", ACCENT)
        self.card_freed = self._stat("Last Cleaned", "—", SUCCESS)
        self.card_cats = self._stat("Categories", "—", FG2)

        # Quick action buttons
        btn_frame = ttk.Frame(self, padding=(24, 8))
        btn_frame.pack(fill="x")
        ttk.Button(btn_frame, text="⚡ Quick Scan", command=self.app.start_scan).pack(side="left", padx=(0, 8))
        ttk.Button(btn_frame, text="🗑 Clean Selected", command=self.app.start_clean,
                   style="Secondary.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(btn_frame, text="↩ Undo Last Clean", command=self.app.show_undo,
                   style="Secondary.TButton").pack(side="left")

        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_label = ttk.Label(self, text="", style="Sub.TLabel")
        self.progress_label.pack(padx=24, anchor="w")
        self.progress_bar = ttk.Progressbar(self, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", padx=24, pady=(2, 12))

        # Recent activity log
        log_frame = ttk.Frame(self, padding=(24, 0))
        log_frame.pack(fill="both", expand=True)
        ttk.Label(log_frame, text="Activity Log", font=FONT_BOLD).pack(anchor="w", pady=(0, 4))
        self.log_text = tk.Text(log_frame, bg=CARD, fg=FG2, font=FONT_MONO,
                                relief="flat", height=10, state="disabled",
                                insertbackground=FG)
        sb = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=sb.set)
        self.log_text.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def _stat(self, title, value, color):
        f = stat_card(self.stats_frame, title, value, color)
        f.pack(side="left", padx=(0, 12), ipadx=8, ipady=4)
        return f

    def update_stats(self, found: int, size_str: str, cats: int):
        for widget in self.card_found.winfo_children():
            if widget.cget("font") == str(FONT_LARGE):
                widget.configure(text=str(found))
        # Rebuild cards cleanly
        self._refresh_card(self.card_found, str(found))
        self._refresh_card(self.card_size, size_str)
        self._refresh_card(self.card_cats, str(cats))

    def _refresh_card(self, frame, value):
        children = frame.winfo_children()
        if len(children) >= 2:
            children[1].configure(text=value)

    def update_freed(self, freed_str: str):
        children = self.card_freed.winfo_children()
        if len(children) >= 2:
            children[1].configure(text=freed_str)

    def set_progress(self, label: str, pct: float):
        self.progress_label.configure(text=label)
        self.progress_var.set(pct)

    def log(self, msg: str):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", msg + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")
