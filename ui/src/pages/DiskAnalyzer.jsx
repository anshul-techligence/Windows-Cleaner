import { useState } from 'react'
import { api } from '../api'

export default function DiskAnalyzer() {
  const [path, setPath] = useState('C:\\')
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(false)
  const [total, setTotal] = useState(0)

  const analyze = async () => {
    setLoading(true); setResults([])
    const data = await api.diskAnalyze(path)
    const items = data.results || []
    setResults(items)
    setTotal(items[0]?.size || 0)
    setLoading(false)
  }

  const COLORS = ['#7c6aff','#38bdf8','#f472b6','#34d399','#fbbf24','#a78bfa','#fb923c','#60a5fa','#4ade80','#f87171']

  const top = results.filter(r => r.depth === 1).slice(0, 10)

  return (
    <div>
      <div className="page-header">
        <div className="page-title">Disk Analyzer</div>
        <div className="page-subtitle">Visual breakdown of disk usage</div>
      </div>

      <div className="flex gap-3 mb-4 items-center">
        <input className="glass-input" style={{ maxWidth: 320 }} value={path}
               onChange={e => setPath(e.target.value)} placeholder="Drive or folder…" />
        <button className="btn btn-primary" onClick={analyze} disabled={loading}>
          {loading ? '⏳ Analyzing…' : '📊 Analyze'}
        </button>
        {total > 0 && <span className="text-accent font-bold">{results[0]?.size_str}</span>}
      </div>

      {/* Bar chart */}
      {top.length > 0 && (
        <div className="glass-card mb-4">
          <div className="font-semibold mb-3 text-sm">Top Folders</div>
          {top.map((item, i) => {
            const pct = total ? (item.size / total * 100) : 0
            return (
              <div key={i} className="mb-2">
                <div className="flex justify-between mb-1">
                  <span className="text-sm truncate" style={{ maxWidth: 300 }}>{item.path}</span>
                  <span className="text-sm text-accent">{item.size_str}</span>
                </div>
                <div className="progress-wrap" style={{ height: 8 }}>
                  <div className="progress-bar" style={{ width: `${pct}%`, background: COLORS[i % COLORS.length] }} />
                </div>
              </div>
            )
          })}
        </div>
      )}

      {/* Tree table */}
      <div className="glass-card" style={{ padding: 0, overflow: 'hidden' }}>
        <table className="data-table">
          <thead><tr><th>Path</th><th style={{width:120,textAlign:'right'}}>Size</th><th style={{width:120,textAlign:'right'}}>% of Root</th></tr></thead>
          <tbody>
            {results.length === 0 && (
              <tr><td colSpan={3} style={{textAlign:'center',padding:32,color:'var(--text-3)'}}>
                {loading ? 'Analyzing…' : 'Select a path and click Analyze'}
              </td></tr>
            )}
            {results.map((r, i) => (
              <tr key={i}>
                <td style={{ paddingLeft: 14 + r.depth * 16 }} className="truncate" style={{ maxWidth: 400, paddingLeft: 14 + r.depth * 16 }}>
                  {'📁 '}{r.path}
                </td>
                <td style={{textAlign:'right'}} className="text-accent">{r.size_str}</td>
                <td style={{textAlign:'right'}} className="text-muted text-sm">
                  {total ? `${(r.size/total*100).toFixed(1)}%` : '—'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
