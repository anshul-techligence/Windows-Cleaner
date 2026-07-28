"""
Cleaning engine: deletes selected items, supports dry-run and undo log.
"""
from __future__ import annotations
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Callable

from core.scanner import CategoryResult, ScanItem
from core.utils import safe_delete, format_size

log = logging.getLogger(__name__)
UNDO_LOG = Path("logs/undo_log.json")


def clean(
    results: list[CategoryResult],
    dry_run: bool = False,
    progress_cb: Callable[[str, int, int], None] | None = None,
) -> dict:
    freed = 0
    failed = 0
    undo_entries = []
    all_items: list[tuple[str, ScanItem]] = [
        (r.label, item)
        for r in results if r.selected
        for item in r.items
    ]
    total = len(all_items)

    for idx, (label, item) in enumerate(all_items):
        if progress_cb:
            progress_cb(f"{label}: {item.path.name}", idx, total)
        ok, size = safe_delete(item.path, dry_run=dry_run)
        if ok:
            freed += size
            if not dry_run:
                undo_entries.append(str(item.path))
        else:
            failed += 1

    if not dry_run and undo_entries:
        _write_undo(undo_entries)

    return {
        "freed": freed,
        "freed_str": format_size(freed),
        "failed": failed,
        "total": total,
        "dry_run": dry_run,
    }


def _write_undo(paths: list[str]):
    UNDO_LOG.parent.mkdir(exist_ok=True)
    existing = []
    if UNDO_LOG.exists():
        try:
            existing = json.loads(UNDO_LOG.read_text())
        except Exception:
            pass
    entry = {"timestamp": datetime.now().isoformat(), "paths": paths}
    existing.append(entry)
    UNDO_LOG.write_text(json.dumps(existing[-50:], indent=2))  # keep last 50 sessions
