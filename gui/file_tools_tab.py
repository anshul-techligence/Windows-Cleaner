"""File Tools tab: large files, duplicates, empty folders, broken shortcuts."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
from pathlib import Path
from gui.theme import *
from categories.file_tools import (
    find_large_files, find_duplicates, find_empty_folders, find_broken_shortcuts
)
from core.utils import format_size, safe_delete


class FileToolsTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self._build()

    def _build(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=8, pady=8)

        self.large_tab = _LargeFilesPane(nb)
        self.dupes_tab = _DuplicatesPane(nb)
        self.empty_tab = _EmptyFoldersPane(nb)
        self.broken_tab = _BrokenShortcutsPane(nb)

        nb.add(self.large_tab, text="Large Files")
        nb.add(self.dupes_tab, text="Duplicates")
        nb.add(self.empty_tab, text="Empty Folders")
        nb.add(self.broken_tab, text="Broken Shortcuts")


class _BasePane(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self._root_path = Path.home()

    def _path_row(self, parent, label="Scan folder:"):
        row = ttk.Frame(parent, padding=(0, 0, 0, 8))
        row.pack(fill="x")
        ttk.Label(row, text=label).pack(side="left")
        self._path_var = tk.StringVar(value=str(self._root_path))
        ttk.Entry(row, textvariable=self._path_var, width=40).pack(side="left", padx=4)
        ttk.Button(row, text="Browse", style="Secondary.TButton",
                   command=self._browse).pack(side="left")
        return row

    def _browse(self):
        d = filedialog.askdirectory(initialdir=self._path_var.get())
        if d:
            self._path_var.set(d)

    def _tree_with_scroll(self, parent, cols, headings, widths):
        frame = ttk.Frame(parent)
        frame.pack(fill="both", expand=True)
        tree = ttk.Treeview(frame, columns=cols, show="headings")
        for col, hdr, w in zip(cols, headings, widths):
            tree.heading(col, text=hdr)
            tree.column(col, width=w)
        sb = ttk.Scrollbar(frame, command=tree.yview)
        tree.configure(yscrollcommand=sb.set)
        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return tree


class _LargeFilesPane(_BasePane):
    def __init__(self, parent):
        super().__init__(parent)
        self._build()

    def _build(self):
        ctrl = ttk.Frame(self, padding=8)
        ctrl.pack(fill="x")
        self._path_row(ctrl)
        row2 = ttk.Frame(ctrl)
        row2.pack(fill="x")
        ttk.Label(row2, text="Min size (MB):").pack(side="left")
        self._min_var = tk.IntVar(value=100)
        ttk.Entry(row2, textvariable=self._min_var, width=6).pack(side="left", padx=4)
        ttk.Button(row2, text="Find Large Files", command=self._scan).pack(side="left", padx=8)
        self._status = ttk.Label(ctrl, text="", style="Sub.TLabel")
        self._status.pack(anchor="w")

        self.tree = self._tree_with_scroll(self, ("path", "size"),
                                           ("File Path", "Size"), (500, 100))
        self.tree.bind("<Delete>", self._delete_selected)

    def _scan(self):
        self.tree.delete(*self.tree.get_children())
        self._status.configure(text="Scanning...")
        root = Path(self._path_var.get())
        min_mb = self._min_var.get()
        def run():
            results = find_large_files([root], min_mb)
            self.after(0, lambda: self._populate(results))
        threading.Thread(target=run, daemon=True).start()

    def _populate(self, results):
        for r in results:
            self.tree.insert("", "end", values=(str(r["path"]), r["size_str"]))
        self._status.configure(text=f"Found {len(results)} files")

    def _delete_selected(self, event=None):
        sel = self.tree.selection()
        if not sel:
            return
        if not messagebox.askyesno("Delete", f"Delete {len(sel)} file(s)?"):
            return
        for iid in sel:
            path = Path(self.tree.item(iid)["values"][0])
            safe_delete(path)
            self.tree.delete(iid)


class _DuplicatesPane(_BasePane):
    def __init__(self, parent):
        super().__init__(parent)
        self._build()

    def _build(self):
        ctrl = ttk.Frame(self, padding=8)
        ctrl.pack(fill="x")
        self._path_row(ctrl)
        ttk.Button(ctrl, text="Find Duplicates", command=self._scan).pack(anchor="w", pady=4)
        self._status = ttk.Label(ctrl, text="", style="Sub.TLabel")
        self._status.pack(anchor="w")

        self.tree = self._tree_with_scroll(self, ("group", "path", "size"),
                                           ("Group", "File Path", "Size"), (60, 480, 100))
        self.tree.bind("<Delete>", self._delete_selected)

    def _scan(self):
        self.tree.delete(*self.tree.get_children())
        self._status.configure(text="Scanning (may take a while)...")
        root = Path(self._path_var.get())
        def run():
            groups = find_duplicates([root])
            self.after(0, lambda: self._populate(groups))
        threading.Thread(target=run, daemon=True).start()

    def _populate(self, groups):
        total_waste = 0
        for g_idx, group in enumerate(groups, 1):
            for i, item in enumerate(group):
                self.tree.insert("", "end", values=(g_idx, str(item["path"]), item["size_str"]))
                if i > 0:
                    total_waste += item["size"]
        self._status.configure(text=f"{len(groups)} duplicate groups | Waste: {format_size(total_waste)}")

    def _delete_selected(self, event=None):
        sel = self.tree.selection()
        if not sel or not messagebox.askyesno("Delete", f"Delete {len(sel)} file(s)?"):
            return
        for iid in sel:
            path = Path(self.tree.item(iid)["values"][1])
            safe_delete(path)
            self.tree.delete(iid)


class _EmptyFoldersPane(_BasePane):
    def __init__(self, parent):
        super().__init__(parent)
        self._build()

    def _build(self):
        ctrl = ttk.Frame(self, padding=8)
        ctrl.pack(fill="x")
        self._path_row(ctrl)
        ttk.Button(ctrl, text="Find Empty Folders", command=self._scan).pack(anchor="w", pady=4)
        self._status = ttk.Label(ctrl, text="", style="Sub.TLabel")
        self._status.pack(anchor="w")
        self.tree = self._tree_with_scroll(self, ("path",), ("Folder Path",), (600,))
        self.tree.bind("<Delete>", self._delete_selected)

    def _scan(self):
        self.tree.delete(*self.tree.get_children())
        root = Path(self._path_var.get())
        def run():
            results = find_empty_folders([root])
            self.after(0, lambda: self._populate(results))
        threading.Thread(target=run, daemon=True).start()

    def _populate(self, results):
        for p in results:
            self.tree.insert("", "end", values=(str(p),))
        self._status.configure(text=f"Found {len(results)} empty folders")

    def _delete_selected(self, event=None):
        sel = self.tree.selection()
        if not sel or not messagebox.askyesno("Delete", f"Delete {len(sel)} folder(s)?"):
            return
        for iid in sel:
            path = Path(self.tree.item(iid)["values"][0])
            safe_delete(path)
            self.tree.delete(iid)


class _BrokenShortcutsPane(_BasePane):
    def __init__(self, parent):
        super().__init__(parent)
        self._build()

    def _build(self):
        ctrl = ttk.Frame(self, padding=8)
        ctrl.pack(fill="x")
        self._path_row(ctrl)
        ttk.Button(ctrl, text="Find Broken Shortcuts", command=self._scan).pack(anchor="w", pady=4)
        self._status = ttk.Label(ctrl, text="", style="Sub.TLabel")
        self._status.pack(anchor="w")
        self.tree = self._tree_with_scroll(self, ("shortcut", "target"),
                                           ("Shortcut", "Missing Target"), (300, 350))
        self.tree.bind("<Delete>", self._delete_selected)

    def _scan(self):
        self.tree.delete(*self.tree.get_children())
        root = Path(self._path_var.get())
        def run():
            results = find_broken_shortcuts([root])
            self.after(0, lambda: self._populate(results))
        threading.Thread(target=run, daemon=True).start()

    def _populate(self, results):
        for r in results:
            self.tree.insert("", "end", values=(str(r["shortcut"]), r["target"]))
        self._status.configure(text=f"Found {len(results)} broken shortcuts")

    def _delete_selected(self, event=None):
        sel = self.tree.selection()
        if not sel or not messagebox.askyesno("Delete", f"Delete {len(sel)} shortcut(s)?"):
            return
        for iid in sel:
            path = Path(self.tree.item(iid)["values"][0])
            safe_delete(path)
            self.tree.delete(iid)
