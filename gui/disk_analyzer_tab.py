"""Disk Usage Analyzer tab with visual bar chart."""
import tkinter as tk
from tkinter import ttk, filedialog
import threading
from pathlib import Path
from gui.theme import *
from categories.file_tools import disk_usage_tree
from core.utils import format_size


class DiskAnalyzerTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._build()

    def _build(self):
        ctrl = ttk.Frame(self, padding=8)
        ctrl.pack(fill="x")
        ttk.Label(ctrl, text="Analyze:").pack(side="left")
        self._path_var = tk.StringVar(value="C:\\")
        ttk.Entry(ctrl, textvariable=self._path_var, width=36).pack(side="left", padx=4)
        ttk.Button(ctrl, text="Browse", style="Secondary.TButton",
                   command=self._browse).pack(side="left", padx=(0, 4))
        ttk.Button(ctrl, text="Analyze", command=self._scan).pack(side="left")
        self._status = ttk.Label(ctrl, text="", style="Sub.TLabel")
        self._status.pack(side="right")

        # Treeview
        cols = ("size", "pct")
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=8, pady=4)
        self.tree = ttk.Treeview(frame, columns=cols, show="tree headings")
        self.tree.heading("#0", text="Path")
        self.tree.heading("size", text="Size")
        self.tree.heading("pct", text="% of Parent")
        self.tree.column("#0", width=420, stretch=True)
        self.tree.column("size", width=100, anchor="e")
        self.tree.column("pct", width=120, anchor="e")
        sb = ttk.Scrollbar(frame, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        # Canvas bar chart
        self.canvas = tk.Canvas(self, bg=BG2, height=120, highlightthickness=0)
        self.canvas.pack(fill="x", padx=8, pady=(0, 8))

    def _browse(self):
        d = filedialog.askdirectory(initialdir=self._path_var.get())
        if d:
            self._path_var.set(d)

    def _scan(self):
        self.tree.delete(*self.tree.get_children())
        self.canvas.delete("all")
        self._status.configure(text="Analyzing...")
        root = Path(self._path_var.get())
        def run():
            results = disk_usage_tree(root, depth=2)
            self.after(0, lambda: self._populate(results, root))
        threading.Thread(target=run, daemon=True).start()

    def _populate(self, results, root):
        # Build tree structure
        node_map = {}
        root_size = next((r["size"] for r in results if r["path"] == root), 1) or 1

        for r in results:
            p = r["path"]
            pct = f"{r['size']/root_size*100:.1f}%"
            parent_iid = node_map.get(p.parent, "")
            iid = self.tree.insert(parent_iid, "end",
                                   text=f"  {p.name or str(p)}",
                                   values=(r["size_str"], pct))
            node_map[p] = iid

        # Draw bar chart for top-level children
        top = [r for r in results if r["depth"] == 1][:12]
        self._draw_bars(top, root_size)
        self._status.configure(text=f"Total: {format_size(root_size)}")

    def _draw_bars(self, items, total):
        self.canvas.delete("all")
        if not items or not total:
            return
        w = self.canvas.winfo_width() or 800
        bar_h = 18
        pad_x, pad_y = 10, 8
        colors = [ACCENT, ACCENT2, BG3, "#2196f3", "#4caf50", "#ff9800",
                  "#9c27b0", "#00bcd4", "#795548", "#607d8b", "#e91e63", "#3f51b5"]
        y = pad_y
        for i, item in enumerate(items):
            ratio = item["size"] / total
            bar_w = max(2, int((w - 200 - pad_x * 2) * ratio))
            color = colors[i % len(colors)]
            self.canvas.create_rectangle(pad_x, y, pad_x + bar_w, y + bar_h,
                                         fill=color, outline="")
            label = f"{item['path'].name}  {item['size_str']}"
            self.canvas.create_text(pad_x + bar_w + 6, y + bar_h // 2,
                                    text=label, anchor="w", fill=FG, font=FONT_SMALL)
            y += bar_h + 4
