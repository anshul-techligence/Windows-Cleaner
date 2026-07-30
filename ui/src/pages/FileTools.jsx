import { useState } from 'react'
import { api } from '../api'

const TABS = ['Large Files', 'Duplicates', 'Empty Folders', 'Broken Shortcuts']

export default function FileTools() {
  const [tab, setTab] = useState(0)
  const [path, setPath] = useState('C:\\Users')
  const [minMb, setMinMb] = useState(100)
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(false)
  const [status, setStatus] = useState('')

  const scan = async () => {
    setLoading(true); setResults([]); setStatus('Scanning…')
    try {
      let data
      if (tab === 0) data = await api.findLarge(path, minMb)
      if (tab === 1) data = await api.findDupes(path)
      if (tab === 2) data = await api.findEmpty(path)
      if (tab === 3) data = await api.findBroken(path)
      setResults(data.results || [])
      setStatus(`Found ${(data.results || []).length} items`)
    } catch (e) { setStatus('Error: ' + e.message) }
    finally { setLoading(false) }
  }

  const deleteItem = async (p) => {
    if (!confirm(`Delete?\n${p}`)) return
    await api.deleteFile(p)
    setResults(prev => prev.filter(r => (r.path || r.shortcut) !== p))
  }

  const cols = [
    [['path','File Path',460],['size','Size',100]],
    [['group','Group',60],['path','File Path',400],['size','Size',100]],
    [['path','Folder Path',560]],
    [['shortcut','Shortcut',300],['target','Missing Target',300]],
  ][tab]

  return (
    <div>
      <div className="page-header">
        <div className="page-title">File Tools</div>
        <div className="page-subtitle">Find large files, duplicates, empty folders, broken shortcuts</div>
      </div>

      <div className="tab-bar mb-4">
        {TABS.map((t, i) => (
          <button key={i} className={`tab-btn ${tab === i ? 'active' : ''}`}
                  onClick={() => { setTab(i); setResults([]); setStatus('') }}>{t}</button>
        ))}
      </div>

      <div className="glass-card mb-4">
        <div className="flex gap-3 items-center flex-wrap">
          <input className="glass-input" style={{ maxWidth: 340 }}
                 value={path} onChange={e => setPath(e.target.value)}
                 placeholder="Folder path…" />
          {tab === 0 && (
            <div className="flex items-center gap-2">
              <span className="text-muted text-sm">Min MB:</span>
              <input className="glass-input" style={{ width: 70 }} type="number"
                     value={minMb} onChange={e => setMinMb(+e.target.value)} />
            </div>
          )}
          <button className="btn btn-primary" onClick={scan} disabled={loading}>
            {loading ? '⏳ Scanning…' : '🔍 Scan'}
          </button>
          <span className="text-muted text-sm">{status}</span>
        </div>
      </div>

      <div className="glass-card" style={{ padding: 0, overflow: 'hidden' }}>
        <table className="data-table">
          <thead>
            <tr>{cols.map(([k, h]) => <th key={k}>{h}</th>)}
              <th style={{ width: 80 }}>Action</th></tr>
          </thead>
          <tbody>
            {results.length === 0 && (
              <tr><td colSpan={cols.length + 1} style={{ textAlign: 'center', padding: 32, color: 'var(--text-3)' }}>
                No results yet
              </td></tr>
            )}
            {results.map((r, i) => (
              <tr key={i}>
                {cols.map(([k]) => (
                  <td key={k} className="truncate" style={{ maxWidth: 400 }}>{r[k] || ''}</td>
                ))}
                <td>
                  <button className="btn btn-danger" style={{ padding: '4px 10px', fontSize: 11 }}
                          onClick={() => deleteItem(r.path || r.shortcut)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
