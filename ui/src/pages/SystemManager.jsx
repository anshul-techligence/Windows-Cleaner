import { useState, useEffect } from 'react'
import { api } from '../api'

const TABS = ['Startup', 'Scheduled Tasks', 'Services', 'Uninstall']

export default function SystemManager() {
  const [tab, setTab] = useState(0)
  return (
    <div>
      <div className="page-header">
        <div className="page-title">System Manager</div>
        <div className="page-subtitle">Startup programs, tasks, services, installed apps</div>
      </div>
      <div className="tab-bar mb-4">
        {TABS.map((t, i) => (
          <button key={i} className={`tab-btn ${tab === i ? 'active' : ''}`} onClick={() => setTab(i)}>{t}</button>
        ))}
      </div>
      {tab === 0 && <StartupPane />}
      {tab === 1 && <TasksPane />}
      {tab === 2 && <ServicesPane />}
      {tab === 3 && <UninstallPane />}
    </div>
  )
}

function useTableData(loader) {
  const [data, setData] = useState([])
  const [loading, setLoading] = useState(false)
  const load = async () => { setLoading(true); const d = await loader(); setData(d.items || []); setLoading(false) }
  useEffect(() => { load() }, [])
  return { data, setData, loading, reload: load }
}

function StartupPane() {
  const { data, setData, loading, reload } = useTableData(api.getStartup)
  const [sel, setSel] = useState(new Set())

  const toggle = i => setSel(prev => { const s = new Set(prev); s.has(i) ? s.delete(i) : s.add(i); return s })
  const del = async () => {
    if (!sel.size || !confirm(`Delete ${sel.size} startup entries?`)) return
    await api.deleteStartup([...sel].map(i => data[i]))
    reload(); setSel(new Set())
  }

  return (
    <div>
      <div className="flex gap-2 mb-3">
        <button className="btn btn-ghost" onClick={reload}>↺ Refresh</button>
        <button className="btn btn-danger" onClick={del} disabled={!sel.size}>Delete ({sel.size})</button>
      </div>
      <TableCard cols={[['name','Name',180],['command','Command',380],['scope','Scope',80]]}
                 rows={data} sel={sel} onToggle={toggle} loading={loading} />
    </div>
  )
}

function TasksPane() {
  const { data, loading, reload } = useTableData(api.getTasks)
  const disable = async (name) => { await api.disableTask(name); reload() }
  return (
    <div>
      <div className="flex gap-2 mb-3">
        <button className="btn btn-ghost" onClick={reload}>↺ Refresh</button>
      </div>
      <div className="glass-card" style={{ padding: 0, overflow: 'hidden' }}>
        <table className="data-table">
          <thead><tr><th>Task Name</th><th>Status</th><th>Next Run</th><th style={{width:100}}>Action</th></tr></thead>
          <tbody>
            {loading && <tr><td colSpan={4} style={{textAlign:'center',padding:24,color:'var(--text-3)'}}>Loading…</td></tr>}
            {data.map((r, i) => (
              <tr key={i}>
                <td className="truncate" style={{maxWidth:240}}>{r.name}</td>
                <td><span className={`badge ${r.status === 'Ready' ? 'badge-green' : 'badge-yellow'}`}>{r.status}</span></td>
                <td className="text-sm">{r.next_run}</td>
                <td><button className="btn btn-ghost" style={{padding:'3px 10px',fontSize:11}} onClick={() => disable(r.name)}>Disable</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function ServicesPane() {
  const { data, loading, reload } = useTableData(api.getServices)
  const stop = async (name) => { await api.stopService(name); reload() }
  return (
    <div>
      <div className="flex gap-2 mb-3">
        <button className="btn btn-ghost" onClick={reload}>↺ Refresh</button>
      </div>
      <div className="glass-card" style={{ padding: 0, overflow: 'hidden' }}>
        <table className="data-table">
          <thead><tr><th>Service</th><th>Display Name</th><th>Status</th><th style={{width:100}}>Action</th></tr></thead>
          <tbody>
            {loading && <tr><td colSpan={4} style={{textAlign:'center',padding:24,color:'var(--text-3)'}}>Loading…</td></tr>}
            {data.map((r, i) => (
              <tr key={i}>
                <td className="truncate" style={{maxWidth:160,fontFamily:'Consolas',fontSize:11}}>{r.name}</td>
                <td className="truncate" style={{maxWidth:240}}>{r.display}</td>
                <td><span className={`badge ${r.status === 'RUNNING' ? 'badge-green' : 'badge-red'}`}>{r.status}</span></td>
                <td><button className="btn btn-ghost" style={{padding:'3px 10px',fontSize:11}} onClick={() => stop(r.name)}>Stop</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function UninstallPane() {
  const { data, loading, reload } = useTableData(api.getApps)
  const [q, setQ] = useState('')
  const filtered = data.filter(r => r.name?.toLowerCase().includes(q.toLowerCase()))
  const uninstall = async (name) => {
    if (!confirm(`Uninstall ${name}?`)) return
    await api.uninstallApp(name)
  }
  return (
    <div>
      <div className="flex gap-2 mb-3">
        <button className="btn btn-ghost" onClick={reload}>↺ Refresh</button>
        <input className="glass-input" style={{maxWidth:240}} placeholder="Search apps…" value={q} onChange={e=>setQ(e.target.value)} />
      </div>
      <div className="glass-card" style={{ padding: 0, overflow: 'hidden' }}>
        <table className="data-table">
          <thead><tr><th>Application</th><th>Version</th><th>Publisher</th><th>Size</th><th style={{width:100}}>Action</th></tr></thead>
          <tbody>
            {loading && <tr><td colSpan={5} style={{textAlign:'center',padding:24,color:'var(--text-3)'}}>Loading…</td></tr>}
            {filtered.map((r, i) => (
              <tr key={i}>
                <td className="truncate" style={{maxWidth:240}}>{r.name}</td>
                <td className="text-sm text-muted">{r.version}</td>
                <td className="truncate text-sm" style={{maxWidth:180}}>{r.publisher}</td>
                <td className="text-sm">{r.size}</td>
                <td><button className="btn btn-danger" style={{padding:'3px 10px',fontSize:11}} onClick={() => uninstall(r.name)}>Uninstall</button></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function TableCard({ cols, rows, sel, onToggle, loading }) {
  return (
    <div className="glass-card" style={{ padding: 0, overflow: 'hidden' }}>
      <table className="data-table">
        <thead><tr><th style={{width:40}}></th>{cols.map(([k,h,w]) => <th key={k} style={{width:w}}>{h}</th>)}</tr></thead>
        <tbody>
          {loading && <tr><td colSpan={cols.length+1} style={{textAlign:'center',padding:24,color:'var(--text-3)'}}>Loading…</td></tr>}
          {rows.map((r, i) => (
            <tr key={i} onClick={() => onToggle(i)} style={{cursor:'pointer'}}>
              <td>
                <div className={`cat-check ${sel?.has(i) ? 'checked' : ''}`} style={{margin:'0 auto'}}>
                  {sel?.has(i) && <span style={{color:'#fff',fontSize:11}}>✓</span>}
                </div>
              </td>
              {cols.map(([k]) => <td key={k} className="truncate" style={{maxWidth:380}}>{r[k]}</td>)}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
