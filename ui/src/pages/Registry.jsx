import { useState } from 'react'
import { api } from '../api'

export default function Registry() {
  const [findings, setFindings] = useState([])
  const [selected, setSelected] = useState(new Set())
  const [loading, setLoading] = useState(false)
  const [status, setStatus] = useState('')

  const scan = async () => {
    setLoading(true); setFindings([]); setSelected(new Set()); setStatus('Scanning…')
    try {
      const data = await api.registryScan()
      setFindings(data.findings || [])
      setStatus(`Found ${(data.findings || []).length} issues`)
    } catch (e) { setStatus('Error: ' + e.message) }
    finally { setLoading(false) }
  }

  const toggle = (i) => setSelected(prev => {
    const s = new Set(prev)
    s.has(i) ? s.delete(i) : s.add(i)
    return s
  })

  const deleteSelected = async () => {
    if (!selected.size || !confirm(`Delete ${selected.size} registry entries?`)) return
    const items = [...selected].map(i => findings[i])
    const data = await api.registryDelete(items)
    setStatus(`Deleted ${data.deleted} entries`)
    setFindings(prev => prev.filter((_, i) => !selected.has(i)))
    setSelected(new Set())
  }

  const typeLabel = (desc = '') => {
    if (desc.toLowerCase().includes('uninstall')) return { label: 'Orphaned', cls: 'badge-red' }
    if (desc.includes('MUI')) return { label: 'MUI Cache', cls: 'badge-yellow' }
    return { label: 'App Paths', cls: 'badge-blue' }
  }

  return (
    <div>
      <div className="page-header">
        <div className="page-title">Registry Cleaner</div>
        <div className="page-subtitle">Orphaned entries, MUI cache, App Paths</div>
      </div>

      <div className="glass-card mb-3" style={{ background: 'rgba(251,191,36,0.05)', borderColor: 'rgba(251,191,36,0.2)' }}>
        <span className="text-warning text-sm">⚠  Registry changes can affect system stability. Create a restore point before cleaning.</span>
      </div>

      <div className="flex gap-3 mb-4">
        <button className="btn btn-primary" onClick={scan} disabled={loading}>
          {loading ? '⏳ Scanning…' : '🔍 Scan Registry'}
        </button>
        <button className="btn btn-danger" onClick={deleteSelected} disabled={!selected.size}>
          🗑 Delete Selected ({selected.size})
        </button>
        <span className="text-muted text-sm" style={{ alignSelf: 'center' }}>{status}</span>
      </div>

      <div className="glass-card" style={{ padding: 0, overflow: 'hidden' }}>
        <table className="data-table">
          <thead>
            <tr>
              <th style={{ width: 40 }}></th>
              <th style={{ width: 120 }}>Type</th>
              <th>Registry Key</th>
              <th>Description</th>
            </tr>
          </thead>
          <tbody>
            {findings.length === 0 && (
              <tr><td colSpan={4} style={{ textAlign: 'center', padding: 32, color: 'var(--text-3)' }}>
                Run a scan to find registry issues
              </td></tr>
            )}
            {findings.map((f, i) => {
              const { label, cls } = typeLabel(f.description)
              return (
                <tr key={i} onClick={() => toggle(i)} style={{ cursor: 'pointer' }}>
                  <td>
                    <div className={`cat-check ${selected.has(i) ? 'checked' : ''}`} style={{ margin: '0 auto' }}>
                      {selected.has(i) && <span style={{ color: '#fff', fontSize: 11 }}>✓</span>}
                    </div>
                  </td>
                  <td><span className={`badge ${cls}`}>{label}</span></td>
                  <td className="truncate" style={{ maxWidth: 300, fontFamily: 'Consolas', fontSize: 11 }}>{f.key}</td>
                  <td className="truncate" style={{ maxWidth: 280 }}>{f.description}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </div>
  )
}
