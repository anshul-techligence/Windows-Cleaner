"""Cleaner tab: category tree with checkboxes, sizes, and per-item preview."""
import tkinter as tk
from tkinter import ttk
from gui.theme import *
from core.scanner import CategoryResult


class CleanerTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._cat_vars: dict[str, tk.BooleanVar] = {}
        self._results: list[CategoryResult] = []
        self._build()

    def _build(self):
        toolbar = ttk.Frame(self, padding=(12, 8))
        toolbar.pack(fill="x")
        ttk.Button(toolbar, text="Select All", command=self._select_all,
                   style="Secondary.TButton").pack(side="left", padx=(0, 4))
        ttk.Button(toolbar, text="Deselect All", command=self._deselect_all,
                   style="Secondary.TButton").pack(side="left", padx=(0, 4))
        self.total_label = ttk.Label(toolbar, text="Total: 0 B", style="Accent.TLabel")
        self.total_label.pack(side="right")

        # Treeview: Category | Items | Size | Selected
        cols = ("items", "size", "selected")
        self.tree = ttk.Treeview(self, columns=cols, show="tree headings", selectmode="browse")
        self.tree.heading("#0", text="Category")
        self.tree.heading("items", text="Items")
        self.tree.heading("size", text="Size")
        self.tree.heading("selected", text="Include")
        self.tree.column("#0", width=260, stretch=True)
        self.tree.column("items", width=70, anchor="center")
        self.tree.column("size", width=90, anchor="e")
        self.tree.column("selected", width=70, anchor="center")

        sb = ttk.Scrollbar(self, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=(0, 12))
        sb.pack(side="right", fill="y", pady=(0, 12), padx=(0, 12))

        self.tree.bind("<Double-1>", self._on_double_click)
        self.tree.bind("<space>", self._on_space)

    def populate(self, results: list[CategoryResult]):
        self._results = results
        self._cat_vars.clear()
        for row in self.tree.get_children():
            self.tree.delete(row)

        for r in results:
            var = tk.BooleanVar(value=r.selected)
            self._cat_vars[r.category_id] = var
            check = "☑" if r.selected else "☐"
            iid = self.tree.insert("", "end", iid=r.category_id,
                                   text=f"  {r.label}",
                                   values=(r.count, r.total_size_str, check),
                                   tags=("cat",))
            # Add child items (up to 200 for performance)
            for item in r.items[:200]:
                self.tree.insert(iid, "end",
                                 text=f"    {item.path.name}",
                                 values=("", item.size // 1024 and f"{item.size//1024} KB" or f"{item.size} B",
                                         item.description),
                                 tags=("item",))
        self._update_total()

    def _toggle(self, cat_id: str):
        var = self._cat_vars.get(cat_id)
        if var:
            var.set(not var.get())
            check = "☑" if var.get() else "☐"
            self.tree.set(cat_id, "selected", check)
            for r in self._results:
                if r.category_id == cat_id:
                    r.selected = var.get()
        self._update_total()

    def _on_double_click(self, event):
        iid = self.tree.focus()
        if iid in self._cat_vars:
            self._toggle(iid)

    def _on_space(self, event):
        iid = self.tree.focus()
        if iid in self._cat_vars:
            self._toggle(iid)

    def _select_all(self):
        for cat_id, var in self._cat_vars.items():
            var.set(True)
            self.tree.set(cat_id, "selected", "☑")
        for r in self._results:
            r.selected = True
        self._update_total()

    def _deselect_all(self):
        for cat_id, var in self._cat_vars.items():
            var.set(False)
            self.tree.set(cat_id, "selected", "☐")
        for r in self._results:
            r.selected = False
        self._update_total()

    def _update_total(self):
        total = sum(r.total_size for r in self._results if r.selected)
        from core.utils import format_size
        self.total_label.configure(text=f"Total: {format_size(total)}")

    def get_selected_results(self) -> list[CategoryResult]:
        return [r for r in self._results if r.selected]
