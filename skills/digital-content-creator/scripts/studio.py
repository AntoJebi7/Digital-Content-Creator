#!/usr/bin/env python3
"""What can this computer make right now? Looks for programs, Python parts and the graphics card, then goes through registry.json.

    python studio.py [--json] [--for "3d film"]
    python studio.py --check        every ability must point to files that exist, and its state must be earned

Connected services such as Higgsfield or ElevenLabs are not visible from here: Claude looks at the tools of the session. Needs Python 3.10, nothing else."""
import argparse, ctypes, glob, importlib.util, json, os, pathlib, re, shutil, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent.parent; ROOT = HERE.parent.parent; STATES = ('documented', 'implemented', 'tested', 'proven')
MODULES = {'opencv': 'cv2', 'numpy': 'numpy', 'pillow': 'PIL', 'rembg': 'rembg'}


def out(*c):
    try: return subprocess.run(c, capture_output=True, text=True, errors='replace', timeout=20).stdout.strip()
    except (OSError, subprocess.TimeoutExpired): return ''


def blender():
    """The BLENDER variable, the PATH, then the usual places. The newest wins."""
    e = os.environ.get('BLENDER')
    if e and os.path.exists(e): return e
    if shutil.which('blender'): return shutil.which('blender')
    h = str(pathlib.Path.home()); p = [r'C:\Program Files\Blender Foundation\*\blender.exe', h + r'\Tools\blender*\blender.exe', h + r'\Downloads\blender*\blender.exe', '/Applications/Blender*.app/Contents/MacOS/Blender', h + '/Applications/Blender*.app/Contents/MacOS/Blender', '/snap/bin/blender', '/opt/blender*/blender', h + '/blender*/blender']
    f = [x for q in p for x in glob.glob(q)]; return max(f, key=lambda x: [int(n) for n in re.findall(r'\d+', x)] or [0], default=None)


def chrome():
    for n in ('google-chrome', 'chromium', 'chromium-browser', 'chrome', 'msedge'):
        if shutil.which(n): return shutil.which(n)
    h = pathlib.Path.home(); p = [r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'] + glob.glob(str(h / 'AppData/Local/ms-playwright/chromium-*/*/chrome.exe')) + glob.glob(str(h / '.cache/ms-playwright/chromium-*/*/chrome')) + glob.glob(str(h / 'Library/Caches/ms-playwright/chromium-*'))
    return next((x for x in p if os.path.exists(x)), None)


def ram():
    if os.name == 'nt':
        class M(ctypes.Structure): _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ('total', 'free', 'a', 'b', 'c', 'd', 'e')]
        m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return round(m.total / 2 ** 30, 1)
    try: return round(os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 2 ** 30, 1)
    except (ValueError, OSError): return None


def computer():
    npm = out('npm.cmd' if os.name == 'nt' else 'npm', 'root', '-g') if shutil.which('npm') else ''; b = blender(); have = {'python': sys.version.split()[0], 'ffmpeg': shutil.which('ffmpeg'), 'node': shutil.which('node'), 'chrome': chrome(), 'blender': b, 'playwright': npm and os.path.isdir(os.path.join(npm, 'playwright')) or None}
    for k, m in MODULES.items(): have[k] = bool(importlib.util.find_spec(m))
    g = out('nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader') if shutil.which('nvidia-smi') else ''
    v = re.search(r'Blender (\S+)', out(b, '--version')) if b else None; return {'have': have, 'blender_version': v and v[1], 'graphics': g.splitlines(), 'threads': os.cpu_count(), 'ram_gb': ram()}


def registry(): return json.loads((HERE / 'registry.json').read_text(encoding='utf8'))


def check(R):
    bad = []; names = set()
    for a in R['abilities']:
        n = a['name']; bad += [f'{n}: twice'] if n in names else []; names.add(n)
        if a['state'] not in STATES: bad.append(f"{n}: unknown state {a['state']}")
        for f in a['files'] + a.get('proof', []):
            if not (ROOT / f).exists(): bad.append(f'{n}: {f} is not there')
        for k in a['needs']:
            if k not in R['needs']: bad.append(f'{n}: nobody explains how to get {k}')
        s = STATES.index(a['state'])
        if s >= 1 and not any(re.search(r'\.(py|mjs|js)$', f) for f in a['files']): bad.append(f'{n}: {a["state"]} needs a script')
        if s >= 2 and not a.get('test'): bad.append(f'{n}: {a["state"]} needs a test')
        if s >= 3 and not a.get('proof'): bad.append(f'{n}: proven needs a finished piece')
        for f in re.findall(r'skills/\S+\.(?:py|mjs)', a.get('test', '')):
            if not (ROOT / f).exists(): bad.append(f'{n}: its test {f} is not there')
    for d in (ROOT / 'skills').iterdir():
        if (d / 'SKILL.md').exists() and d.name != HERE.name and not any(f.startswith(f'skills/{d.name}/') for a in R['abilities'] for f in a['files']): bad.append(f'the skill {d.name} has no ability in the registry')
    return bad


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('--json', action='store_true'); p.add_argument('--check', action='store_true'); p.add_argument('--for', dest='want', default=''); A = p.parse_args(); R = registry()
    if A.check: b = check(R); print('\n'.join(b) or f"registry ok: {len(R['abilities'])} abilities, " + ', '.join(f"{sum(a['state'] == s for a in R['abilities'])} {s}" for s in STATES)); sys.exit(bool(b))
    c = computer(); W = A.want.lower().split(); L = []
    for a in R['abilities']:
        if W and not any(w in (a['name'] + ' ' + a['for']).lower() for w in W): continue
        miss = [k for k in a['needs'] if not c['have'].get(k)]; L.append({**a, 'ready': not miss, 'missing': miss})
    if A.json: print(json.dumps({'computer': c, 'abilities': L}, indent=1)); return
    print(f"Computer: {', '.join(c['graphics']) or 'no NVIDIA card found'}, {c['threads']} threads, {c['ram_gb']} GB RAM, Blender {c['blender_version'] or 'not found'}")
    for a in L: print(f"{'ready  ' if a['ready'] else 'missing'} {a['state']:11} {a['name']}: {a['for']}" + ('' if a['ready'] else f". Needs {', '.join(a['missing'])}. Instead: {a['instead']}"))
    for k in sorted({k for a in L for k in a['missing']}): print(f"To get {k}: {R['needs'][k]}")
    print('Connected services: look at the tools of this session, see skills/creative-director/references/connected.md')


if __name__ == '__main__': main()
