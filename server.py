"""
Flask API server — bridges React UI to Python backend.
Runs on localhost:5000, served via pywebview.
"""
from __future__ import annotations
import json
import subprocess
import winreg
from pathlib import Path
from flask import Flask, jsonify, request
from flask_cors import CORS

import categories.windows_cleanup   # noqa — registers scanners
import categories.browser_cleanup   # noqa
import categories.app_cleanup       # noqa
import categories.developer_cleanup # noqa

from core.scanner import run_scan, _SCANNERS, CategoryResult
from core.cleaner import clean
from core.registry import full_registry_scan, delete_registry_entry
from core.utils import format_size, safe_delete
from categories.file_tools import (
    find_large_files, find_duplicates, find_empty_folders,
    find_broken_shortcuts, disk_usage_tree,
)
from gui.settings_tab import load_settings, save_settings, load_exclusions, save_exclusions

app = Flask(__name__, static_folder='static', static_url_path='/')
CORS(app)

# In-memory scan state
_results: list[CategoryResult] = []


@app.route('/')
def index():
    return app.send_static_file('index.html')


# ── Scan & Clean ──────────────────────────────────────────────────────────────

@app.route('/api/scan', methods=['POST'])
def api_scan():
    global _results
    body = request.get_json(silent=True) or {}
    dev_mode = body.get('dev_mode', False)
    enabled = None
    if not dev_mode:
        enabled = {k for k in _SCANNERS if not k.startswith('dev_')}
    excl = set(load_exclusions())
    _results = run_scan(enabled_ids=enabled, exclusions=excl)
    total = sum(r.total_size for r in _results)
    return jsonify({
        'results': [_serialize(r) for r in _results],
        'total_size_str': format_size(total),
    })


@app.route('/api/results')
def api_results():
    return jsonify({'results': [_serialize(r) for r in _results]})


@app.route('/api/category/toggle', methods=['POST'])
def api_toggle():
    body = request.get_json()
    cat_id, selected = body['id'], body['selected']
    for r in _results:
        if r.category_id == cat_id:
            r.selected = selected
    return jsonify({'ok': True})


@app.route('/api/clean', methods=['POST'])
def api_clean():
    body = request.get_json(silent=True) or {}
    dry_run = body.get('dry_run', False)
    result = clean(_results, dry_run=dry_run)
    return jsonify(result)


# ── Settings & Exclusions ─────────────────────────────────────────────────────

@app.route('/api/settings', methods=['GET', 'POST'])
def api_settings():
    if request.method == 'POST':
        save_settings(request.get_json())
        return jsonify({'ok': True})
    return jsonify(load_settings())


@app.route('/api/exclusions', methods=['GET', 'POST'])
def api_exclusions():
    if request.method == 'POST':
        save_exclusions(request.get_json().get('exclusions', []))
        return jsonify({'ok': True})
    return jsonify({'exclusions': load_exclusions()})


# ── Registry ──────────────────────────────────────────────────────────────────

@app.route('/api/registry/scan')
def api_registry_scan():
    findings = full_registry_scan()
    return jsonify({'findings': findings})


@app.route('/api/registry/delete', methods=['POST'])
def api_registry_delete():
    items = request.get_json().get('items', [])
    deleted = 0
    for item in items:
        ok = delete_registry_entry(item.get('hive', winreg.HKEY_CURRENT_USER),
                                   item.get('key', ''), item.get('value'))
        if ok:
            deleted += 1
    return jsonify({'deleted': deleted})


# ── Restore Point ─────────────────────────────────────────────────────────────

@app.route('/api/restore-point', methods=['POST'])
def api_restore():
    try:
        script = ('Checkpoint-Computer -Description "Cleaner Pro" '
                  '-RestorePointType "MODIFY_SETTINGS"')
        subprocess.run(['powershell', '-Command', script],
                       check=True, capture_output=True, timeout=60)
        return jsonify({'ok': True})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)})


# ── Undo Log ──────────────────────────────────────────────────────────────────

@app.route('/api/undo-log')
def api_undo():
    from core.cleaner import UNDO_LOG
    if not UNDO_LOG.exists():
        return jsonify({'sessions': []})
    try:
        return jsonify({'sessions': json.loads(UNDO_LOG.read_text())})
    except Exception:
        return jsonify({'sessions': []})


# ── Privacy ───────────────────────────────────────────────────────────────────

PRIVACY_KEYS = {
    'recent_docs':    r'SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\RecentDocs',
    'run_history':    r'SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\RunMRU',
    'search_history': r'SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\WordWheelQuery',
    'open_save':      r'SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\ComDlg32\OpenSavePidlMRU',
    'typed_urls':     r'SOFTWARE\Microsoft\Internet Explorer\TypedURLs',
}


@app.route('/api/privacy/clear', methods=['POST'])
def api_privacy_clear():
    items = request.get_json().get('items', [])
    cleared = 0
    for item_id in items:
        key_path = PRIVACY_KEYS.get(item_id)
        if not key_path:
            continue
        try:
            k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_ALL_ACCESS)
            while True:
                try:
                    name, _, _ = winreg.EnumValue(k, 0)
                    winreg.DeleteValue(k, name)
                    cleared += 1
                except OSError:
                    break
            k.Close()
        except FileNotFoundError:
            pass
    return jsonify({'cleared': cleared})


# ── Tweaks ────────────────────────────────────────────────────────────────────

TWEAK_CMDS = {
    'disable_telemetry':   'sc config DiagTrack start= disabled && sc stop DiagTrack',
    'disable_cortana':     'reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\Windows Search" /v AllowCortana /t REG_DWORD /d 0 /f',
    'disable_tips':        'reg add "HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\ContentDeliveryManager" /v SoftLandingEnabled /t REG_DWORD /d 0 /f',
    'disable_activity':    'reg add "HKLM\\SOFTWARE\\Policies\\Microsoft\\Windows\\System" /v EnableActivityFeed /t REG_DWORD /d 0 /f',
    'disable_adid':        'reg add "HKCU\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\AdvertisingInfo" /v Enabled /t REG_DWORD /d 0 /f',
    'ultimate_power':      'powercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61',
    'disable_hibernation': 'powercfg -h off',
    'flush_dns':           'ipconfig /flushdns',
    'flush_store':         'wsreset.exe',
}


@app.route('/api/tweaks/apply', methods=['POST'])
def api_tweaks():
    tweaks = request.get_json().get('tweaks', [])
    applied = 0
    for t in tweaks:
        cmd = TWEAK_CMDS.get(t)
        if cmd:
            try:
                subprocess.run(cmd, shell=True, capture_output=True, timeout=30)
                applied += 1
            except Exception:
                pass
    return jsonify({'applied': applied})


# ── Disk Analyzer ─────────────────────────────────────────────────────────────

@app.route('/api/disk/analyze', methods=['POST'])
def api_disk():
    path = request.get_json().get('path', 'C:\\')
    results = disk_usage_tree(Path(path), depth=2)
    return jsonify({'results': [
        {'path': str(r['path']), 'size': r['size'], 'size_str': r['size_str'], 'depth': r['depth']}
        for r in results
    ]})


# ── File Tools ────────────────────────────────────────────────────────────────

@app.route('/api/files/large', methods=['POST'])
def api_large():
    body = request.get_json()
    results = find_large_files([Path(body['path'])], body.get('min_mb', 100))
    return jsonify({'results': [{'path': str(r['path']), 'size': r['size'], 'size_str': r['size_str']} for r in results]})


@app.route('/api/files/duplicates', methods=['POST'])
def api_dupes():
    path = request.get_json().get('path', str(Path.home()))
    groups = find_duplicates([Path(path)])
    flat = [{'group': gi+1, 'path': str(f['path']), 'size': f['size'], 'size_str': f['size_str']}
            for gi, g in enumerate(groups) for f in g]
    return jsonify({'results': flat})


@app.route('/api/files/empty', methods=['POST'])
def api_empty():
    path = request.get_json().get('path', str(Path.home()))
    results = find_empty_folders([Path(path)])
    return jsonify({'results': [{'path': str(p)} for p in results]})


@app.route('/api/files/broken', methods=['POST'])
def api_broken():
    path = request.get_json().get('path', str(Path.home()))
    results = find_broken_shortcuts([Path(path)])
    return jsonify({'results': [{'shortcut': str(r['shortcut']), 'target': r['target']} for r in results]})


@app.route('/api/files/delete', methods=['POST'])
def api_delete_file():
    path = Path(request.get_json().get('path', ''))
    ok, size = safe_delete(path)
    return jsonify({'ok': ok, 'freed': size})


# ── System Manager ────────────────────────────────────────────────────────────

STARTUP_KEYS = [
    (winreg.HKEY_CURRENT_USER,  r'SOFTWARE\Microsoft\Windows\CurrentVersion\Run', 'User'),
    (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\Microsoft\Windows\CurrentVersion\Run', 'System'),
    (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Run', 'System'),
]


@app.route('/api/startup')
def api_startup():
    items = []
    for hive, subkey, scope in STARTUP_KEYS:
        try:
            key = winreg.OpenKey(hive, subkey, 0, winreg.KEY_READ)
            i = 0
            while True:
                try:
                    name, val, _ = winreg.EnumValue(key, i); i += 1
                    items.append({'name': name, 'command': val, 'scope': scope,
                                  '_hive': hive, '_key': subkey})
                except OSError:
                    break
            key.Close()
        except FileNotFoundError:
            pass
    return jsonify({'items': items})


@app.route('/api/startup/delete', methods=['POST'])
def api_startup_delete():
    entries = request.get_json().get('items', [])
    deleted = 0
    for e in entries:
        try:
            k = winreg.OpenKey(e['_hive'], e['_key'], 0, winreg.KEY_ALL_ACCESS)
            winreg.DeleteValue(k, e['name'])
            k.Close(); deleted += 1
        except Exception:
            pass
    return jsonify({'deleted': deleted})


@app.route('/api/tasks')
def api_tasks():
    items = []
    try:
        out = subprocess.check_output(['schtasks', '/query', '/fo', 'CSV', '/v'],
                                      stderr=subprocess.DEVNULL, text=True, timeout=15)
        for line in out.strip().splitlines()[1:]:
            parts = [p.strip('"') for p in line.split('","')]
            if len(parts) >= 7:
                items.append({'name': parts[1], 'status': parts[3], 'next_run': parts[6]})
    except Exception:
        pass
    return jsonify({'items': items})


@app.route('/api/tasks/disable', methods=['POST'])
def api_task_disable():
    name = request.get_json().get('name', '')
    try:
        subprocess.run(['schtasks', '/change', '/tn', name, '/disable'],
                       check=True, capture_output=True)
        return jsonify({'ok': True})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)})


@app.route('/api/services')
def api_services():
    items = []
    try:
        out = subprocess.check_output(['sc', 'query', 'type=', 'all', 'state=', 'all'],
                                      stderr=subprocess.DEVNULL, text=True, timeout=15)
        current = {}
        for line in out.splitlines():
            line = line.strip()
            if line.startswith('SERVICE_NAME:'):
                current = {'name': line.split(':', 1)[1].strip()}
            elif line.startswith('DISPLAY_NAME:') and current:
                current['display'] = line.split(':', 1)[1].strip()
            elif 'STATE' in line and current:
                parts = line.split()
                current['status'] = parts[-1] if parts else ''
            elif not line and current.get('name'):
                items.append(current); current = {}
    except Exception:
        pass
    return jsonify({'items': items})


@app.route('/api/services/stop', methods=['POST'])
def api_service_stop():
    name = request.get_json().get('name', '')
    try:
        subprocess.run(['sc', 'stop', name], check=True, capture_output=True)
        return jsonify({'ok': True})
    except Exception as e:
        return jsonify({'ok': False, 'error': str(e)})


@app.route('/api/apps')
def api_apps():
    items = []
    KEYS = [
        (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall'),
        (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall'),
        (winreg.HKEY_CURRENT_USER,  r'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall'),
    ]
    for hive, base in KEYS:
        try:
            key = winreg.OpenKey(hive, base, 0, winreg.KEY_READ)
            i = 0
            while True:
                try:
                    sub = winreg.EnumKey(key, i); i += 1
                    sk = winreg.OpenKey(hive, f'{base}\\{sub}', 0, winreg.KEY_READ)
                    def qv(n):
                        try: v, _ = winreg.QueryValueEx(sk, n); return str(v)
                        except: return ''
                    name = qv('DisplayName')
                    if name:
                        sz = qv('EstimatedSize')
                        items.append({'name': name, 'version': qv('DisplayVersion'),
                                      'publisher': qv('Publisher'),
                                      'size': f"{int(sz)//1024} MB" if sz.isdigit() else '',
                                      'uninstall': qv('UninstallString')})
                    sk.Close()
                except OSError:
                    break
            key.Close()
        except FileNotFoundError:
            pass
    items.sort(key=lambda x: x['name'].lower())
    return jsonify({'items': items})


@app.route('/api/apps/uninstall', methods=['POST'])
def api_uninstall():
    name = request.get_json().get('name', '')
    # Find uninstall string
    KEYS = [
        (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall'),
        (winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall'),
        (winreg.HKEY_CURRENT_USER,  r'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall'),
    ]
    for hive, base in KEYS:
        try:
            key = winreg.OpenKey(hive, base, 0, winreg.KEY_READ)
            i = 0
            while True:
                try:
                    sub = winreg.EnumKey(key, i); i += 1
                    sk = winreg.OpenKey(hive, f'{base}\\{sub}', 0, winreg.KEY_READ)
                    try:
                        dn, _ = winreg.QueryValueEx(sk, 'DisplayName')
                        if dn == name:
                            us, _ = winreg.QueryValueEx(sk, 'UninstallString')
                            subprocess.Popen(us, shell=True)
                            return jsonify({'ok': True})
                    except FileNotFoundError:
                        pass
                    sk.Close()
                except OSError:
                    break
            key.Close()
        except FileNotFoundError:
            pass
    return jsonify({'ok': False, 'error': 'Not found'})


# ── Helpers ───────────────────────────────────────────────────────────────────

def _serialize(r: CategoryResult) -> dict:
    return {
        'category_id': r.category_id,
        'label': r.label,
        'count': r.count,
        'total_size': r.total_size,
        'total_size_str': r.total_size_str,
        'selected': r.selected,
    }
