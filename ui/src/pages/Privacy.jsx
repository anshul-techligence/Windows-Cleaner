import { useState } from 'react'
import { api } from '../api'

const PRIVACY_ITEMS = [
  { id: 'recent_docs',    label: 'Recent Files (MRU)' },
  { id: 'run_history',    label: 'Run History' },
  { id: 'search_history', label: 'Search History' },
  { id: 'open_save',      label: 'Open/Save Dialog History' },
  { id: 'typed_urls',     label: 'Typed URLs (IE/Edge)' },
]

const TWEAKS = [
  { id: 'disable_telemetry',    label: 'Disable Telemetry (DiagTrack)', risk: 'low' },
  { id: 'disable_cortana',      label: 'Disable Cortana', risk: 'low' },
  { id: 'disable_tips',         label: 'Disable Windows Tips & Suggestions', risk: 'low' },
  { id: 'disable_activity',     label: 'Disable Activity History', risk: 'low' },
  { id: 'disable_adid',         label: 'Disable Advertising ID', risk: 'low' },
  { id: 'ultimate_power',       label: 'Enable Ultimate Performance Power Plan', risk: 'medium' },
  { id: 'disable_hibernation',  label: 'Disable Hibernation (frees hiberfil.sys)', risk: 'medium' },
  { id: 'flush_dns',            label: 'Flush DNS Cache', risk: 'low' },
  { id: 'flush_store',          label: 'Flush Windows Store Cache', risk: 'low' },
]

export default function Privacy() {
  const [tab, setTab] = useState(0)
  const [privSel, setPrivSel] = useState(new Set(PRIVACY_ITEMS.map(i => i.id)))
  const [tweakSel, setTweakSel] = useState(new Set())
  const [status, setStatus] = useState('')

  const togglePriv = id => setPrivSel(prev => { const s = new Set(prev); s.has(id) ? s.delete(id) : s.add(id); return s })
  const toggleTweak = id => setTweakSel(prev => { const s = new Set(prev); s.has(id) ? s.delete(id) : s.add(id); return s })

  const clearPrivacy = async () => {
    if (!privSel.size) return
    const data = await api.privacyClear([...privSel])
    setStatus(`Cleared ${data.cleared} entries`)
  }

  const applyTweaks = async () => {
    if (!tweakSel.size) return
    const names = [...tweakSel].map(id => TWEAKS.find(t => t.id === id)?.label).join('\n• ')
    if (!confirm(`Apply these tweaks?\n\n• ${names}`)) return
    const data = await api.applyTweaks([...tweakSel])
    setStatus(`Applied ${data.applied}/${tweakSel.size} tweaks`)
  }

  const riskBadge = r => r === 'medium' ? 'badge-yellow' : 'badge-green'

  return (
    <div>
      <div className="page-header">
        <div className="page-title">Privacy & Tweaks</div>
        <div className="page-subtitle">Clear usage history and apply Windows optimizations</div>
      </div>

      <div className="tab-bar mb-4">
        {['Privacy Cleaner', 'Optimization Tweaks'].map((t, i) => (
          <button key={i} className={`tab-btn ${tab === i ? 'active' : ''}`} onClick={() => setTab(i)}>{t}</button>
        ))}
      </div>

      {tab === 0 && (
        <div className="glass-card">
          <div className="font-semibold mb-4" style={{fontSize:14}}>Select history to clear</div>
          {PRIVACY_ITEMS.map(item => (
            <div key={item.id} className={`cat-row ${privSel.has(item.id) ? 'selected' : ''}`}
                 onClick={() => togglePriv(item.id)}>
              <div className={`cat-check ${privSel.has(item.id) ? 'checked' : ''}`}>
                {privSel.has(item.id) && <span style={{color:'#fff',fontSize:11}}>✓</span>}
              </div>
              <span className="cat-name">{item.label}</span>
            </div>
          ))}
          <div className="flex gap-3 mt-4 items-center">
            <button className="btn btn-primary" onClick={clearPrivacy}>🔒 Clear Selected</button>
            <span className="text-muted text-sm">{status}</span>
          </div>
        </div>
      )}

      {tab === 1 && (
        <div className="glass-card">
          <div className="glass-card-sm mb-4" style={{background:'rgba(251,191,36,0.05)',borderColor:'rgba(251,191,36,0.2)'}}>
            <span className="text-warning text-sm">⚠  Review each tweak before applying. Some require Administrator rights.</span>
          </div>
          {TWEAKS.map(t => (
            <div key={t.id} className={`cat-row ${tweakSel.has(t.id) ? 'selected' : ''}`}
                 onClick={() => toggleTweak(t.id)}>
              <div className={`cat-check ${tweakSel.has(t.id) ? 'checked' : ''}`}>
                {tweakSel.has(t.id) && <span style={{color:'#fff',fontSize:11}}>✓</span>}
              </div>
              <span className="cat-name">{t.label}</span>
              <span className={`badge ${riskBadge(t.risk)}`}>{t.risk}</span>
            </div>
          ))}
          <div className="flex gap-3 mt-4 items-center">
            <button className="btn btn-primary" onClick={applyTweaks} disabled={!tweakSel.size}>
              ⚡ Apply Selected ({tweakSel.size})
            </button>
            <span className="text-muted text-sm">{status}</span>
          </div>
        </div>
      )}
    </div>
  )
}
