import { useState, useEffect, useRef, useCallback } from 'react'
import { api } from './api'
import Dashboard from './pages/Dashboard'
import Cleaner from './pages/Cleaner'
import FileTools from './pages/FileTools'
import Registry from './pages/Registry'
import SystemManager from './pages/SystemManager'
import DiskAnalyzer from './pages/DiskAnalyzer'
import Privacy from './pages/Privacy'
import Settings from './pages/Settings'

const NAV = [
  { id: 'dashboard',  icon: '⬡', label: 'Dashboard' },
  { id: 'cleaner',    icon: '🗑', label: 'Cleaner' },
  { id: 'filetools',  icon: '📁', label: 'File Tools' },
  { id: 'registry',   icon: '🔧', label: 'Registry' },
  { id: 'system',     icon: '⚙', label: 'System' },
  { id: 'disk',       icon: '💾', label: 'Disk' },
  { id: 'privacy',    icon: '🔒', label: 'Privacy' },
  { id: 'settings',   icon: '⚙', label: 'Settings' },
]

export default function App() {
  const [page, setPage] = useState('dashboard')
  const [scanning, setScanning] = useState(false)
  const [cleaning, setCleaning] = useState(false)
  const [results, setResults] = useState([])
  const [progress, setProgress] = useState({ label: '', pct: 0 })
  const [logs, setLogs] = useState([])
  const [stats, setStats] = useState({ items: 0, size: '—', freed: '—', cats: 0 })
  const [settings, setSettings] = useState({ developer_mode: false, dry_run: false, auto_restore_point: true })
  const pollRef = useRef(null)

  const log = useCallback((msg, type = 'info') => {
    setLogs(prev => [...prev.slice(-200), { msg, type, ts: Date.now() }])
  }, [])

  useEffect(() => {
    api.getSettings().then(s => s && setSettings(s)).catch(() => {})
  }, [])

  const startScan = useCallback(async () => {
    if (scanning) return
    setScanning(true)
    setResults([])
    setProgress({ label: 'Starting scan…', pct: 0 })
    log('▶  Scan started', 'info')
    try {
      const data = await api.scan(settings.developer_mode)
      setResults(data.results || [])
      const items = data.results?.reduce((a, r) => a + r.count, 0) || 0
      const size  = data.results?.reduce((a, r) => a + r.total_size, 0) || 0
      setStats(s => ({ ...s, items, size: data.total_size_str || '—', cats: data.results?.length || 0 }))
      setProgress({ label: 'Scan complete', pct: 100 })
      log(`✓  Found ${items} items — ${data.total_size_str}`, 'ok')
      setPage('cleaner')
    } catch (e) {
      log(`✗  Scan failed: ${e.message}`, 'warn')
    } finally {
      setScanning(false)
    }
  }, [scanning, settings.developer_mode, log])

  const startClean = useCallback(async () => {
    if (cleaning || !results.length) return
    setCleaning(true)
    setProgress({ label: 'Cleaning…', pct: 0 })
    log('▶  Cleaning started', 'info')
    try {
      const data = await api.clean(settings.dry_run)
      setStats(s => ({ ...s, freed: data.freed_str }))
      setProgress({ label: 'Done', pct: 100 })
      const mode = settings.dry_run ? 'Would free' : 'Freed'
      log(`✓  ${mode}: ${data.freed_str} | Failed: ${data.failed}`, 'ok')
    } catch (e) {
      log(`✗  Clean failed: ${e.message}`, 'warn')
    } finally {
      setCleaning(false)
    }
  }, [cleaning, results, settings.dry_run, log])

  const toggleCategory = useCallback(async (id, selected) => {
    setResults(prev => prev.map(r => r.category_id === id ? { ...r, selected } : r))
    await api.toggleCategory(id, selected).catch(() => {})
  }, [])

  const saveSettings = useCallback(async (s) => {
    setSettings(s)
    await api.saveSettings(s).catch(() => {})
  }, [])

  const pages = { dashboard: Dashboard, cleaner: Cleaner, filetools: FileTools,
                  registry: Registry, system: SystemManager, disk: DiskAnalyzer,
                  privacy: Privacy, settings: Settings }
  const PageComponent = pages[page] || Dashboard

  return (
    <>
      <div className="aurora-bg"><div className="aurora-mid" /></div>
      <div className="app-layout">
        {/* Sidebar */}
        <nav className="sidebar">
          <div className="sidebar-logo">
            <span className="logo-icon">✦</span>
            <span className="logo-text">Cleaner Pro</span>
          </div>
          {NAV.map(n => (
            <div key={n.id}
                 className={`nav-item ${page === n.id ? 'active' : ''}`}
                 onClick={() => setPage(n.id)}>
              <span className="nav-icon">{n.icon}</span>
              {n.label}
            </div>
          ))}
        </nav>

        {/* Content */}
        <main className="main-content">
          <PageComponent
            results={results}
            stats={stats}
            progress={progress}
            logs={logs}
            scanning={scanning}
            cleaning={cleaning}
            settings={settings}
            onScan={startScan}
            onClean={startClean}
            onToggleCategory={toggleCategory}
            onSaveSettings={saveSettings}
            onNavigate={setPage}
            log={log}
          />
        </main>
      </div>
    </>
  )
}
