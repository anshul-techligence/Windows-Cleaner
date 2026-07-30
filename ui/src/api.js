const BASE = '/api'

async function req(path, options = {}) {
  const res = await fetch(BASE + path, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  return res.json()
}

export const api = {
  scan:           (devMode) => req('/scan', { method: 'POST', body: JSON.stringify({ dev_mode: devMode }) }),
  clean:          (dryRun)  => req('/clean', { method: 'POST', body: JSON.stringify({ dry_run: dryRun }) }),
  toggleCategory: (id, sel) => req('/category/toggle', { method: 'POST', body: JSON.stringify({ id, selected: sel }) }),
  getResults:     ()        => req('/results'),
  getSettings:    ()        => req('/settings'),
  saveSettings:   (s)       => req('/settings', { method: 'POST', body: JSON.stringify(s) }),
  getExclusions:  ()        => req('/exclusions'),
  saveExclusions: (e)       => req('/exclusions', { method: 'POST', body: JSON.stringify({ exclusions: e }) }),
  registryScan:   ()        => req('/registry/scan'),
  registryDelete: (items)   => req('/registry/delete', { method: 'POST', body: JSON.stringify({ items }) }),
  createRestore:  ()        => req('/restore-point', { method: 'POST' }),
  getUndoLog:     ()        => req('/undo-log'),
  privacyClear:   (items)   => req('/privacy/clear', { method: 'POST', body: JSON.stringify({ items }) }),
  applyTweaks:    (tweaks)  => req('/tweaks/apply', { method: 'POST', body: JSON.stringify({ tweaks }) }),
  diskAnalyze:    (path)    => req('/disk/analyze', { method: 'POST', body: JSON.stringify({ path }) }),
  findLarge:      (path, mb)=> req('/files/large', { method: 'POST', body: JSON.stringify({ path, min_mb: mb }) }),
  findDupes:      (path)    => req('/files/duplicates', { method: 'POST', body: JSON.stringify({ path }) }),
  findEmpty:      (path)    => req('/files/empty', { method: 'POST', body: JSON.stringify({ path }) }),
  findBroken:     (path)    => req('/files/broken', { method: 'POST', body: JSON.stringify({ path }) }),
  deleteFile:     (path)    => req('/files/delete', { method: 'POST', body: JSON.stringify({ path }) }),
  getStartup:     ()        => req('/startup'),
  deleteStartup:  (items)   => req('/startup/delete', { method: 'POST', body: JSON.stringify({ items }) }),
  getTasks:       ()        => req('/tasks'),
  disableTask:    (name)    => req('/tasks/disable', { method: 'POST', body: JSON.stringify({ name }) }),
  getServices:    ()        => req('/services'),
  stopService:    (name)    => req('/services/stop', { method: 'POST', body: JSON.stringify({ name }) }),
  getApps:        ()        => req('/apps'),
  uninstallApp:   (name)    => req('/apps/uninstall', { method: 'POST', body: JSON.stringify({ name }) }),
}
