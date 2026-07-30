import { useRef, useEffect } from 'react'

export default function Dashboard({ stats, progress, logs, scanning, cleaning, onScan, onClean, onNavigate }) {
  const logRef = useRef(null)

  useEffect(() => {
    if (logRef.current) logRef.current.scrollTop = logRef.current.scrollHeight
  }, [logs])

  const statCards = [
    { label: 'Files Found',   value: stats.items || '—',  color: 'var(--text)' },
    { label: 'Reclaimable',   value: stats.size,           color: 'var(--accent-2)' },
    { label: 'Last Cleaned',  value: stats.freed,          color: 'var(--success)' },
    { label: 'Categories',    value: stats.cats || '—',    color: 'var(--accent-3)' },
  ]

  return (
    <div>
      <div className="page-header">
        <div className="page-title">Dashboard</div>
        <div className="page-subtitle">System overview and quick actions</div>
      </div>

      {/* Stat cards */}
      <div className="stats-grid mb-5">
        {statCards.map(s => (
          <div key={s.label} className="stat-card">
            <div className="stat-label">{s.label}</div>
            <div className="stat-value" style={{ color: s.color }}>{s.value}</div>
          </div>
        ))}
      </div>

      {/* Actions */}
      <div className="glass-card mb-4">
        <div className="flex items-center justify-between mb-3">
          <span className="font-semibold" style={{ fontSize: 14 }}>Quick Actions</span>
          {scanning && <span className="badge badge-purple">Scanning…</span>}
          {cleaning && <span className="badge badge-blue">Cleaning…</span>}
        </div>
        <div className="flex gap-3 mb-4">
          <button className="btn btn-primary" onClick={onScan} disabled={scanning || cleaning}>
            {scanning ? '⏳ Scanning…' : '⚡ Quick Scan'}
          </button>
          <button className="btn btn-ghost" onClick={onClean} disabled={cleaning || scanning}>
            🗑 Clean Selected
          </button>
          <button className="btn btn-ghost" onClick={() => onNavigate('cleaner')}>
            ☰ View Results
          </button>
        </div>

        {/* Progress */}
        <div className="text-xs text-muted mb-2">{progress.label}</div>
        <div className="progress-wrap">
          <div className="progress-bar" style={{ width: `${progress.pct}%` }} />
        </div>
      </div>

      {/* Log */}
      <div className="glass-card">
        <div className="font-semibold mb-3" style={{ fontSize: 13 }}>Activity Log</div>
        <div className="log-box" ref={logRef}>
          {logs.length === 0 && <span className="text-muted">Run a scan to get started…</span>}
          {logs.map((l, i) => (
            <div key={i} className={`log-${l.type}`}>{l.msg}</div>
          ))}
        </div>
      </div>
    </div>
  )
}
