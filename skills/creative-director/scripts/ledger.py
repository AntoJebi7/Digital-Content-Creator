#!/usr/bin/env python3
"""Keeps account of everything made with a paid or connected service: what, where, cost, rights, file.

  python ledger.py budget 200 --unit credits [--provider Higgsfield]     the user's limit
  python ledger.py ask 45 --provider Higgsfield                          may this be spent? Exit code 1 means ask the user
  python ledger.py add clip.mp4 --provider Higgsfield --model seedance_2_6 --cost 45 --job ID --prompt "..." --refs logo.png --rights "paid plan, checked today" [--shot 03] [--score 4] [--failed]
  python ledger.py show                                                  spent, left, what failed, files that changed
  python ledger.py --test

Writes ledger.jsonl into the current folder. Lines are only added. Never put keys, tokens or e-mail addresses into it."""
import argparse, datetime, hashlib, json, os, pathlib, re, subprocess, sys, tempfile
L = pathlib.Path('ledger.jsonl')


def rows(): return [json.loads(x) for x in L.read_text(encoding='utf8').splitlines() if x.strip()] if L.exists() else []
def write(d):
    if re.search(r'(sk[-_][A-Za-z0-9]{16}|Bearer\s+\S{12}|api[_-]?key\s*[=:]|[\w.+-]+@[\w-]+\.\w{2,})', json.dumps(d), re.I): sys.exit('This looks like a key or an address. Not written.')
    with L.open('a', encoding='utf8') as f: f.write(json.dumps({'time': datetime.datetime.now().isoformat(timespec='seconds'), **d}, ensure_ascii=False) + '\n')
def sha(f): return hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()[:16]
def state(p):
    R = rows(); b = [r for r in R if r['kind'] == 'budget' and r['provider'].lower() == p.lower()]; return (b[-1]['amount'] if b else None), sum(r.get('cost') or 0 for r in R if r['kind'] == 'made' and r['provider'].lower() == p.lower())
def main(v):
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('what', choices=['budget', 'ask', 'add', 'show']); A.add_argument('value', nargs='?')
    for n in ('provider', 'unit', 'model', 'job', 'prompt', 'rights', 'shot'): A.add_argument('--' + n, default='')
    A.add_argument('--cost', type=float); A.add_argument('--score', type=int, choices=range(1, 6)); A.add_argument('--refs', nargs='*', default=[]); A.add_argument('--failed', action='store_true'); A = A.parse_args(v)
    if A.what != 'show' and not A.provider: sys.exit('Which --provider?')
    if A.what == 'budget': write({'kind': 'budget', 'provider': A.provider, 'amount': float(A.value), 'unit': A.unit or 'credits'}); print('noted')
    elif A.what == 'ask':
        b, s = state(A.provider); ok = b is not None and s + float(A.value) <= b; print(f'yes, {b - s - float(A.value):g} left after it' if ok else 'ask the user first: ' + ('no limit was agreed' if b is None else f'{s:g} of {b:g} spent, {float(A.value):g} more')); return 0 if ok else 1
    elif A.what == 'add':
        if not A.failed and not os.path.exists(A.value or ''): sys.exit('The file does not exist. Download it first, links run out.')
        write({'kind': 'made', 'provider': A.provider, 'model': A.model, 'job': A.job, 'shot': A.shot, 'file': None if A.failed else pathlib.Path(A.value).as_posix(), 'sha256': None if A.failed else sha(A.value), 'cost': A.cost, 'prompt': A.prompt, 'refs': A.refs, 'rights': A.rights, 'score': A.score, 'failed': A.failed}); print('noted' + ('' if A.cost is not None else ', cost unknown') + ('' if A.rights or A.failed else ', rights not checked'))
    else:
        R = [r for r in rows() if r['kind'] == 'made']
        for p in sorted({r['provider'] for r in rows()}): b, s = state(p); m = [r for r in R if r['provider'] == p]; print(f"{p}: {len(m)} jobs, {sum(r['failed'] for r in m)} failed, {s:g} spent" + (f', {b - s:g} of {b:g} left' if b is not None else ', no limit agreed') + (f", {sum(r['cost'] is None for r in m)} with unknown cost" if any(r['cost'] is None for r in m) else ''))
        for r in R:
            if r['file'] and not os.path.exists(r['file']): print('missing:', r['file'])
            elif r['file'] and sha(r['file']) != r['sha256']: print('changed since then:', r['file'])
            if not r['failed'] and not r['rights']: print('rights not checked:', r['file'])
    return 0
def test():
    me = str(pathlib.Path(__file__).resolve()); go = lambda *a: subprocess.run([sys.executable, me, *a], capture_output=True, text=True, cwd=d)
    with tempfile.TemporaryDirectory() as d:
        P = ('--provider', 'X'); pathlib.Path(d, 'a.mp4').write_bytes(b'1'); assert go('ask', '5', *P).returncode == 1; go('budget', '50', *P); assert go('ask', '45', *P).returncode == 0; go('add', 'a.mp4', *P, '--cost', '30', '--rights', 'ok'); assert go('ask', '45', *P).returncode == 1; assert go('add', 'a.mp4', *P, '--prompt', 'api_key=abc').returncode; pathlib.Path(d, 'a.mp4').write_bytes(b'2'); s = go('show').stdout; assert '20 of 50 left' in s and 'changed since' in s, s; print('ok    asks without a limit and over it, refuses keys, sees a changed file')
if __name__ == '__main__': test() if '--test' in sys.argv else sys.exit(main(sys.argv[1:]))
