"""
Scan engine: discovers files/dirs to clean per category.
Each category returns a list of ScanResult items.
"""
from __future__ import annotations
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from core.utils import get_size, format_size

log = logging.getLogger(__name__)


@dataclass
class ScanItem:
    path: Path
    size: int = 0
    description: str = ""
    safe: bool = True          # False = requires explicit opt-in

    def __post_init__(self):
        if self.size == 0:
            self.size = get_size(self.path)


@dataclass
class CategoryResult:
    category_id: str
    label: str
    items: list[ScanItem] = field(default_factory=list)
    selected: bool = True

    @property
    def total_size(self) -> int:
        return sum(i.size for i in self.items)

    @property
    def total_size_str(self) -> str:
        return format_size(self.total_size)

    @property
    def count(self) -> int:
        return len(self.items)


# Registry of scanner functions: id -> (label, callable)
_SCANNERS: dict[str, tuple[str, Callable]] = {}


def register(category_id: str, label: str):
    """Decorator to register a scanner function."""
    def decorator(fn: Callable):
        _SCANNERS[category_id] = (label, fn)
        return fn
    return decorator


def run_scan(
    enabled_ids: set[str] | None = None,
    exclusions: set[str] | None = None,
    progress_cb: Callable[[str, int, int], None] | None = None,
) -> list[CategoryResult]:
    exclusions = exclusions or set()
    results = []
    ids = list(_SCANNERS.keys())
    if enabled_ids:
        ids = [i for i in ids if i in enabled_ids]

    for idx, cat_id in enumerate(ids):
        label, fn = _SCANNERS[cat_id]
        if progress_cb:
            progress_cb(label, idx, len(ids))
        try:
            items: list[ScanItem] = fn()
            # Apply exclusions
            items = [i for i in items if str(i.path) not in exclusions]
            results.append(CategoryResult(cat_id, label, items))
        except Exception as e:
            log.error(f"Scanner {cat_id} failed: {e}")
    return results
