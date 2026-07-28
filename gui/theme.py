"""Shared theme constants and widget helpers."""
import tkinter as tk
from tkinter import ttk

# Color palette
BG = "#1a1a2e"
BG2 = "#16213e"
BG3 = "#0f3460"
ACCENT = "#e94560"
ACCENT2 = "#533483"
FG = "#eaeaea"
FG2 = "#a0a0b0"
SUCCESS = "#4caf50"
WARNING = "#ff9800"
DANGER = "#f44336"
CARD = "#1e2a45"

FONT = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_LARGE = ("Segoe UI", 14, "bold")
FONT_TITLE = ("Segoe UI", 18, "bold")
FONT_SMALL = ("Segoe UI", 8)
FONT_MONO = ("Consolas", 9)


def apply_theme(root: tk.Tk):
    root.configure(bg=BG)
    style = ttk.Style(root)
    style.theme_use("clam")

    style.configure(".", background=BG, foreground=FG, font=FONT,
                    borderwidth=0, relief="flat")
    style.configure("TFrame", background=BG)
    style.configure("Card.TFrame", background=CARD)
    style.configure("TLabel", background=BG, foreground=FG, font=FONT)
    style.configure("Title.TLabel", background=BG, foreground=FG, font=FONT_TITLE)
    style.configure("Sub.TLabel", background=BG, foreground=FG2, font=FONT)
    style.configure("Card.TLabel", background=CARD, foreground=FG, font=FONT)
    style.configure("Accent.TLabel", background=BG, foreground=ACCENT, font=FONT_BOLD)
    style.configure("Success.TLabel", background=BG, foreground=SUCCESS, font=FONT_BOLD)
    style.configure("Warning.TLabel", background=BG, foreground=WARNING, font=FONT_BOLD)

    style.configure("TButton", background=ACCENT, foreground=FG, font=FONT_BOLD,
                    padding=(12, 6), relief="flat", borderwidth=0)
    style.map("TButton",
              background=[("active", "#c73652"), ("disabled", "#444")],
              foreground=[("disabled", "#888")])

    style.configure("Secondary.TButton", background=BG3, foreground=FG, font=FONT,
                    padding=(10, 5), relief="flat")
    style.map("Secondary.TButton", background=[("active", "#1a4a80")])

    style.configure("TCheckbutton", background=BG, foreground=FG, font=FONT)
    style.map("TCheckbutton", background=[("active", BG)])

    style.configure("TNotebook", background=BG2, borderwidth=0)
    style.configure("TNotebook.Tab", background=BG2, foreground=FG2, font=FONT,
                    padding=(16, 8))
    style.map("TNotebook.Tab",
              background=[("selected", BG3)],
              foreground=[("selected", FG)])

    style.configure("Treeview", background=CARD, foreground=FG, fieldbackground=CARD,
                    font=FONT, rowheight=24)
    style.configure("Treeview.Heading", background=BG3, foreground=FG, font=FONT_BOLD)
    style.map("Treeview", background=[("selected", ACCENT2)])

    style.configure("TProgressbar", troughcolor=BG2, background=ACCENT,
                    thickness=6, borderwidth=0)

    style.configure("TScrollbar", background=BG2, troughcolor=BG,
                    arrowcolor=FG2, borderwidth=0)
    style.map("TScrollbar", background=[("active", BG3)])

    style.configure("TEntry", fieldbackground=CARD, foreground=FG,
                    insertcolor=FG, font=FONT)
    style.configure("TCombobox", fieldbackground=CARD, foreground=FG, font=FONT)


def scrolled_frame(parent) -> tuple[ttk.Frame, ttk.Frame]:
    """Returns (outer_frame, inner_frame). Outer has scrollbar."""
    outer = ttk.Frame(parent)
    canvas = tk.Canvas(outer, bg=BG, highlightthickness=0, bd=0)
    sb = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
    inner = ttk.Frame(canvas)
    inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=inner, anchor="nw")
    canvas.configure(yscrollcommand=sb.set)
    canvas.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")

    def _on_mousewheel(e):
        canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
    canvas.bind_all("<MouseWheel>", _on_mousewheel)
    return outer, inner


def card(parent, **kwargs) -> ttk.Frame:
    f = ttk.Frame(parent, style="Card.TFrame", padding=12)
    return f


def stat_card(parent, title: str, value: str, color: str = FG) -> ttk.Frame:
    f = card(parent)
    ttk.Label(f, text=title, style="Card.TLabel", foreground=FG2, font=FONT_SMALL).pack(anchor="w")
    ttk.Label(f, text=value, background=CARD, foreground=color, font=FONT_LARGE).pack(anchor="w")
    return f
