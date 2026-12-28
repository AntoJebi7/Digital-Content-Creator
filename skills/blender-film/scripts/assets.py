"""Finds free 3D models before anything is built from scratch, and keeps the proof of the licence.

    python assets.py search "wooden barrel" [--most 40000] [--rigged] [--from polyhaven,blenderkit,sketchfab]
    python assets.py get polyhaven:Barrel_01 --to assets [--size 1k]        models, no account
    python assets.py add file.fbx --to assets --source URL --licence CC-BY-4.0 --author "Name"     a file the user downloaded
    python assets.py credits assets                                         the lines to show, and what may not be used
    python assets.py --test

Poly Haven downloads here (CC0). BlenderKit and Sketchfab are searched here, the download needs the user's own account.
Nothing is bought, no login is bypassed, programs and scripts are refused."""
import argparse, datetime, hashlib, json, os, re, shutil, sys, tempfile, urllib.parse, urllib.request, zipfile
UA = {'User-Agent': 'blender-film-skill'}
KIND = {b'glTF': 'glb', b'Kaydara FBX': 'fbx', b'PXR-USDC': 'usdc', b'#usda': 'usda', b'BLENDER': 'blend', b'PK\x03\x04': 'zip', b'\x28\xb5\x2f\xfd': 'blend', b'\x1f\x8b': 'blend'}
OK = {'CC0': 'free, no credit needed', 'CC-BY': 'free with credit', 'ROYALTY-FREE': 'free in a film, the file itself may not be passed on', 'MIXAMO': 'free in a film, the files may not be passed on or used to train AI', 'MIT': 'free, keep the licence text'}
NO = ('NC', 'ND', 'EDITORIAL', 'PERSONAL'); BAD = ('.exe', '.msi', '.bat', '.cmd', '.ps1', '.sh', '.py', '.dll', '.scr', '.js', '.vbs', '.jar', '.lnk')


def ask(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r: return json.load(r)
def licence(t):
    """(may be used in paid work, what to do)"""
    u = re.sub(r'[\s_]+', '-', (t or '').upper()).replace('CREATIVE-COMMONS-ZERO', 'CC0').replace('CREATIVE-COMMONS-ATTRIBUTION', 'CC-BY').replace('CC-ATTRIBUTION', 'CC-BY')
    if not u: return False, 'no licence known: do not use'
    if any(re.search(rf'(^|-){n}', u) for n in NO) or 'NONCOMMERCIAL' in u or 'NODERIV' in u: return False, 'not for paid or changed work'
    if 'SHAREALIKE' in u or re.search(r'(^|-)SA(-|$)', u): return False, 'share alike: ask first'
    for k, v in OK.items():
        if k in u: return True, v
    return False, 'unknown licence: read it first'
def kind(path):
    """The format from the first bytes, not from the name."""
    b = open(path, 'rb').read(400); k = next((v for m, v in KIND.items() if b.startswith(m)), None); t = b.decode('latin1')
    if k == 'zip' and path.lower().endswith('.usdz'): return 'usdz'
    return k or ('gltf' if t.lstrip().startswith('{') and path.lower().endswith('.gltf') else 'obj' if re.search(r'(?m)^(v|o|mtllib|#) ?', t) and path.lower().endswith('.obj') else 'fbx' if '; FBX' in t else None)


# ---------- libraries ----------
def match(q, text, name):
    """Whole words only, a car is not in cardboard. The last word is the thing itself and must be there."""
    W = q.lower().split(); has = lambda w, t: bool(re.search(rf'(?<![a-z]){re.escape(w)}s?(?![a-z])', t.lower().replace('_', ' '))); n = has(W[-1], name); return 0 if not has(W[-1], text) else sum(has(w, text) for w in W) / len(W) * (1 if n else .6) + .3 * n
def polyhaven(q):
    out = []
    for i, a in ask('https://api.polyhaven.com/assets?t=models').items():
        t = ' '.join([i.replace('_', ' '), a['name'], *a.get('tags', []), *a.get('categories', [])]).lower(); hit = match(q, t, a['name'])
        if hit: out.append({'id': f'polyhaven:{i}', 'name': a['name'], 'licence': 'CC0', 'author': ', '.join(a.get('authors', {})), 'faces': a.get('polycount'), 'size_m': [round(x / 1000, 2) for x in a.get('dimensions') or []], 'rigged': False, 'url': f'https://polyhaven.com/a/{i}', 'get': 'here', 'hit': hit})
    return out
def blenderkit(q):
    out = []
    for a in ask('https://www.blenderkit.com/api/v1/search/?' + urllib.parse.urlencode({'query': f'{q} asset_type:model is_free:true', 'page_size': 15})).get('results', []):
        p = a.get('dictParameters') or {x.get('parameterType'): x.get('value') for x in a.get('parameters', []) if isinstance(x, dict)}; n = a.get('displayName') or a.get('name', ''); d = [p.get(f'dimension{c}') for c in 'XYZ']
        out.append({'id': f"blenderkit:{a.get('assetBaseId')}", 'name': n, 'licence': {'cc_zero': 'CC0', 'royalty_free': 'ROYALTY-FREE'}.get(a.get('license'), a.get('license')), 'author': ((a.get('author') or {}).get('fullName') or '').strip(), 'faces': p.get('faceCount'), 'size_m': [round(float(x), 2) for x in d] if all(d) else [], 'rigged': bool(p.get('rig')), 'url': f"https://www.blenderkit.com/asset-gallery-detail/{a.get('assetBaseId')}/", 'get': 'BlenderKit add-on, own account', 'hit': match(q, n, n)})
    return out
def sketchfab(q):
    out = []
    for l in ('cc0', 'by'):
        for a in ask('https://api.sketchfab.com/v3/search?' + urllib.parse.urlencode({'type': 'models', 'q': q, 'downloadable': 'true', 'license': l, 'count': 10})).get('results', []): out.append({'id': f"sketchfab:{a['uid']}", 'name': a['name'], 'licence': 'CC0' if l == 'cc0' else 'CC-BY-4.0', 'author': (a.get('user') or {}).get('displayName', ''), 'faces': a.get('faceCount'), 'size_m': [], 'rigged': bool(a.get('animationCount')), 'url': a['viewerUrl'], 'get': 'on the page, own account', 'hit': match(q, a['name'], a['name'])})
    return out
def search(q, where=('polyhaven', 'blenderkit', 'sketchfab'), most=None, rigged=False):
    L = []
    for w in where:
        try: L += globals()[w](q)
        except Exception as e: print(f'NOTE {w} did not answer: {str(e)[:90]}')
    for a in L: a['ok'], a['must'] = licence(a['licence']); f = a['faces'] or 0; a['score'] = round(a['hit'] + .3 * (a['get'] == 'here') + .1 * (a['licence'] == 'CC0') - (.4 if most and f > most else 0) - (.1 if not f else 0) + (.5 if rigged and a['rigged'] else 0), 2)
    return sorted((a for a in L if a['ok'] and a['hit'] >= .5), key=lambda a: -a['score'])


# ---------- files ----------
def note(folder, **k):
    F = {}
    for r, _, fs in os.walk(folder):
        for f in fs:
            if f != 'asset.json': p = os.path.join(r, f); F[os.path.relpath(p, folder).replace('\\', '/')] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    k |= {'added': datetime.date.today().isoformat(), 'files': F}; json.dump(k, open(os.path.join(folder, 'asset.json'), 'w', encoding='utf8'), indent=1, ensure_ascii=False); return k
def get(i, to, size='1k'):
    lib, n = i.split(':', 1)
    if lib != 'polyhaven': raise SystemExit(f'{lib} needs the user\'s own account. Let them download the file, then: assets.py add FILE')
    assert re.fullmatch(r'[\w-]+', n), 'strange name'; a = ask(f'https://api.polyhaven.com/info/{n}'); g = ask(f'https://api.polyhaven.com/files/{n}')['gltf']; g = g.get(size) or g[min(g)]; g = g['gltf']; d = os.path.join(to, n); os.makedirs(d, exist_ok=True); root = os.path.abspath(d); main = os.path.basename(urllib.parse.urlparse(g['url']).path)
    for rel, f in [(main, g)] + list(g.get('include', {}).items()):
        p = os.path.abspath(os.path.join(d, rel)); assert p.startswith(root + os.sep) and f['url'].startswith('https://dl.polyhaven.org/'), 'path or address outside the library'; os.makedirs(os.path.dirname(p), exist_ok=True)
        with urllib.request.urlopen(urllib.request.Request(f['url'], headers=UA), timeout=120) as r: b = r.read()
        assert hashlib.md5(b).hexdigest() == f['md5'], f'{rel} arrived damaged'; open(p, 'wb').write(b)
    return note(d, name=a['name'], main=main, source=f'https://polyhaven.com/a/{n}', licence='CC0', author=', '.join(a.get('authors', {})), size_m=[round(x / 1000, 3) for x in a.get('dimensions') or []])
def add(path, to, source, lic, author, name=None):
    ok, must = licence(lic)
    if not ok: raise SystemExit(f'{lic}: {must}')
    name = name or re.sub(r'[^\w-]+', '_', os.path.splitext(os.path.basename(path))[0]); d = os.path.join(to, name); os.makedirs(d, exist_ok=True)
    if kind(path) == 'zip':
        with zipfile.ZipFile(path) as z:
            for m in z.infolist():
                p = os.path.abspath(os.path.join(d, m.filename)); bad = m.filename.lower().endswith(BAD)
                if not p.startswith(os.path.abspath(d) + os.sep): raise SystemExit('the archive wants to write outside its folder: refused')
                if bad: print('NOTE left out', m.filename); continue
                z.extract(m, d)
    else:
        if path.lower().endswith(BAD) or not kind(path): raise SystemExit('this is not a 3D file I know: glb, gltf, fbx, obj, usd, blend')
        shutil.copy2(path, d)
    main = next((os.path.relpath(os.path.join(r, f), d).replace('\\', '/') for e in ('.glb', '.gltf', '.fbx', '.usdc', '.usdz', '.usda', '.usd', '.obj', '.blend') for r, _, fs in os.walk(d) for f in fs if f.lower().endswith(e)), None)
    if not main: raise SystemExit('no 3D file inside')
    return note(d, name=name, main=main, source=source, licence=lic, author=author)
def credits(folder):
    L = []
    for r, ds, fs in os.walk(folder):
        if 'asset.json' in fs:
            a = json.load(open(os.path.join(r, 'asset.json'), encoding='utf8')); ok, must = licence(a.get('licence')); L.append((ok, a, must)); ds[:] = []
        elif r != folder and any(kind(os.path.join(r, f)) for f in fs) and not any('asset.json' in x for x in fs): L.append((False, {'name': os.path.basename(r), 'licence': '?', 'author': '?', 'source': '?'}, 'no asset.json: where does it come from?')); ds[:] = []
    for ok, a, m in L: print('ok    ' if ok else 'REPAIR', f"\"{a['name']}\" by {a['author'] or 'unknown'}, {a['licence']}, {a['source']}: {m}")
    return all(o for o, _, _ in L)


def test():
    t = [('CC0', 1), ('CC-BY 4.0', 1), ('Creative Commons Attribution', 1), ('CC-BY-NC-4.0', 0), ('CC-BY-ND', 0), ('CC-BY-SA-4.0', 0), ('', 0), ('Editorial', 0), ('royalty free', 1), ('Mixamo', 1)]; bad = [a for a, b in t if licence(a)[0] != bool(b)]; assert not bad, bad; assert match('old car', 'cardboard box old', 'Box') == 0 and match('old car', 'car, old', 'Cars') > 1; print('ok     licences and words')
    with tempfile.TemporaryDirectory() as d:
        z = os.path.join(d, 'm.zip'); open(os.path.join(d, 'c.obj'), 'w').write('o c\nv 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n')
        with zipfile.ZipFile(z, 'w') as q: q.write(os.path.join(d, 'c.obj'), 'c.obj'); q.writestr('setup.exe', 'x')
        a = add(z, os.path.join(d, 'a'), 'https://example.org', 'CC-BY-4.0', 'Somebody'); assert a['main'] == 'c.obj' and 'setup.exe' not in a['files']
        with zipfile.ZipFile(z, 'w') as q: q.writestr('../../out.obj', 'o x')
        for args in ((z, d + '/b', 'x', 'CC0', 'x'), (os.path.join(d, 'c.obj'), d + '/b', 'x', 'CC-BY-NC', 'x')):
            try: add(*args); raise AssertionError('should be refused')
            except SystemExit: pass
        print('ok     program left out, archive with a wrong path and a licence without paid use refused'); assert credits(os.path.join(d, 'a'))
        L = search('barrel'); print(f"ok     search: {len(L)} free, from {sorted({a['id'].split(':')[0] for a in L})}"); assert L and L[0]['id'].startswith('polyhaven'); a = get('polyhaven:Barrel_01', d); assert kind(os.path.join(d, 'Barrel_01', a['main'])) == 'gltf' and len(a['files']) >= 4; print('ok     one model fetched, sums are right,', a['author'], a['size_m'])


if __name__ == '__main__':
    if '--test' in sys.argv: test(); sys.exit()
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('do', choices=['search', 'get', 'add', 'credits']); A.add_argument('what'); A.add_argument('--to', default='assets'); A.add_argument('--size', default='1k'); A.add_argument('--most', type=int); A.add_argument('--rigged', action='store_true'); A.add_argument('--from', dest='where', default='polyhaven,blenderkit,sketchfab'); A.add_argument('--source'); A.add_argument('--licence'); A.add_argument('--author', default=''); A = A.parse_args()
    if A.do == 'search':
        for a in search(A.what, A.where.split(','), A.most, A.rigged)[:15]: print(f"{a['score']:<5} {a['id']}\n      {a['name']} | {a['licence']}: {a['must']} | {a['faces'] or '?'} faces | {a['size_m'] or 'size unknown'} m{' | moves' if a['rigged'] else ''} | get it: {a['get']}\n      {a['url']}")
    elif A.do == 'get': print(json.dumps(get(A.what, A.to, A.size), indent=1, ensure_ascii=False))
    elif A.do == 'add':
        if not A.source or not A.licence: raise SystemExit('--source and --licence are needed: no origin, no use')
        print(json.dumps(add(A.what, A.to, A.source, A.licence, A.author), indent=1, ensure_ascii=False))
    else: sys.exit(0 if credits(A.what) else 1)
