import { useState, useEffect } from 'react'
import { api } from '../api'

export default function Settings({ settings, onSaveSettings }) {
  const [local, setLocal] = useState(settings)
  const [exclusions, setExclusions] = useState([])
  const [newExcl, setNewExcl] = useState('')
  const [rpStatus, setRpStatus] = useState('')
  const [tab, setTab] = useState(0)

  useEffect(() => { setLocal(settings) }, [settings])
  useEffect(() => { api.getExclusions().then(d => setExclusions(d.exclusions || [])) }, [])

  const save = (patch) => {
    const updated = { ...local, ...patch }
    setLocal(updated)
    onSaveSettings(updated)
  }

  const addExcl = async () => {
    if (!newExcl.trim() || exclusions.includes(newExcl)) return
    const updated = [...exclusions, newExcl.trim()]
    setExclusions(updated)
    await api.saveExclusions(updated)
    setNewExcl('')
  }

  const removeExcl = async (i) => {
    const updated = exclusions.filter((_, idx) => idx !== i)
    setExclusions(updated)
    await api.saveExclusions(updated)
  }

  const createRestore = async () => {
    setRpStatus('Creating…')
    const data = await api.createRestore()
    setRpStatus(data.ok ? '✓ Restore point created' : `Failed: ${data.error}`)
  }

  const Toggle = ({ label, desc, value, onChange }) => (
    <div className="flex items-center justify-between" style={{ padding: '14px 0', borderBottom: '1px solid var(--glass-border)' }}>
      <div>
        <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--text)' }}>{label}</div>
        {desc && <div className="text-xs text-muted mt-1">{desc}</div>}
      </div>
      <label className="toggle">
        <input type="checkbox" checked={value} onChange={e => onChange(e.target.checked)} />
        <span className="toggle-slider" />
      </label>
    </div>
  )

  return (
    <div>
      <div className="page-header">
        <div className="page-title">Settings</div>
        <div className="page-subtitle">Configure cleaning behavior and exclusions</div>
      </div>

      <div className="tab-bar mb-4">
        {['General', 'Exclusions', 'Restore Points'].map((t, i) => (
          <button key={i} className={`tab-btn ${tab === i ? 'active' : ''}`} onClick={() => setTab(i)}>{t}</button>
        ))}
      </div>

      {tab === 0 && (
        <div className="glass-card">
          <Toggle label="Developer Mode"
                  desc="Show Python, Node, Rust, Go, AI/ML and other dev tool caches"
                  value={local.developer_mode}
                  onChange={v => save({ developer_mode: v })} />
          <Toggle label="Dry Run (Preview Only)"
                  desc="Simulate cleaning without deleting any files"
                  value={local.dry_run}
                  onChange={v => save({ dry_run: v })} />
          <Toggle label="Auto Restore Point"
                  desc="Create a system restore point before each clean operation"
                  value={local.auto_restore_point}
                  onChange={v => save({ auto_restore_point: v })} />
        </div>
      )}

      {tab === 1 && (
        <div className="glass-card">
          <div className="font-semibold mb-3" style={{fontSize:13}}>Excluded Paths</div>
          <div className="flex gap-2 mb-4">
            <input className="glass-input" value={newExcl} onChange={e => setNewExcl(e.target.value)}
                   placeholder="C:\path\to\exclude…"
                   onKeyDown={e => e.key === 'Enter' && addExcl()} />
            <button className="btn btn-ghost" onClick={addExcl}>Add</button>
          </div>
          {exclusions.length === 0 && <div className="text-muted text-sm">No exclusions configured</div>}
          {exclusions.map((e, i) => (
            <div key={i} className="flex items-center justify-between" style={{
              padding: '9px 12px', borderRadius: 8, marginBottom: 4,
              background: 'rgba(255,255,255,0.03)', border: '1px solid var(--glass-border)'
            }}>
              <span style={{ fontFamily: 'Consolas', fontSize: 12, color: 'var(--text-2)' }}>{e}</span>
              <button className="btn btn-danger" style={{ padding: '3px 10px', fontSize: 11 }}
                      onClick={() => removeExcl(i)}>Remove</button>
            </div>
          ))}
        </div>
      )}

      {tab === 2 && (
        <div className="glass-card">
          <div className="font-semibold mb-2" style={{fontSize:13}}>System Restore Points</div>
          <div className="text-muted text-sm mb-4">
            Create a restore point before making system changes. Requires Administrator rights.
          </div>
          <button className="btn btn-primary" onClick={createRestore}>🛡 Create Restore Point Now</button>
          {rpStatus && (
            <div className={`mt-3 text-sm ${rpStatus.startsWith('✓') ? 'text-success' : 'text-warning'}`}>
              {rpStatus}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
