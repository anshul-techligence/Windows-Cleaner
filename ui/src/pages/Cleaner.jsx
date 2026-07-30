import { useMemo } from 'react'

export default function Cleaner({ results, scanning, cleaning, onScan, onClean, onToggleCategory }) {
  const totalSize = useMemo(() =>
    results.filter(r => r.selected).reduce((a, r) => a + (r.total_size || 0), 0), [results])

  const fmt = (n) => {
    if (n < 1024) return `${n} B`
    if (n < 1024 * 1024) return `${(n / 1024).toFixed(1)} KB`
    if (n < 1024 ** 3) return `${(n / 1024 / 1024).toFixed(1)} MB`
    return `${(n / 1024 ** 3).toFixed(2)} GB`
  }

  const selectAll   = () => results.forEach(r => onToggleCategory(r.category_id, true))
  const deselectAll = () => results.forEach(r => onToggleCategory(r.category_id, false))

  return (
    <div>
      <div className="page-header">
        <div className="flex items-center justify-between">
          <div>
            <div className="page-title">Cleaner</div>
            <div className="page-subtitle">Select categories to clean</div>
          </div>
          <div className="flex gap-2 items-center">
            <span className="text-accent font-bold" style={{ fontSize: 18 }}>{fmt(totalSize)}</span>
            <span className="text-muted text-sm">selected</span>
          </div>
        </div>
      </div>

      {/* Toolbar */}
      <div className="flex gap-2 mb-4">
        <button className="btn btn-primary" onClick={onScan} disabled={scanning || cleaning}>
          {scanning ? '⏳ Scanning…' : '⚡ Scan'}
        </button>
        <button className="btn btn-ghost" onClick={onClean} disabled={cleaning || !results.length}>
          {cleaning ? '⏳ Cleaning…' : '🗑 Clean Selected'}
        </button>
        <button className="btn btn-ghost" onClick={selectAll}>Select All</button>
        <button className="btn btn-ghost" onClick={deselectAll}>Deselect All</button>
      </div>

      {/* Category list */}
      <div className="glass-card">
        {results.length === 0 && (
          <div className="text-muted text-sm" style={{ padding: '40px 0', textAlign: 'center' }}>
            Run a scan to discover cleanable files
          </div>
        )}
        {results.map(r => (
          <div key={r.category_id}
               className={`cat-row ${r.selected ? 'selected' : ''}`}
               onClick={() => onToggleCategory(r.category_id, !r.selected)}>
            <div className={`cat-check ${r.selected ? 'checked' : ''}`}>
              {r.selected && <span style={{ color: '#fff', fontSize: 11, lineHeight: 1 }}>✓</span>}
            </div>
            <span className="cat-name">{r.label}</span>
            <span className="cat-count">{r.count} items</span>
            <span className="cat-size">{r.total_size_str}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
