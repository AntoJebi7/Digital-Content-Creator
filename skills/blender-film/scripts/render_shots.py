#!/usr/bin/env python3
"""Render queue. One shot after the other, goes on after a stop, repairs bad pictures and joins the film.

    python render_shots.py film.json                # finished pictures are kept, so just run it again after a crash
    python render_shots.py film.json --test         # first, middle and last picture of each shot at a third of the size
    python render_shots.py film.json --status

film.json: { "blender": "C:/.../blender.exe", "out": "render", "fps": 24, "sound": "mix.wav",
             "shots": [ { "name": "01-street", "file": "street.blend", "from": 1, "to": 72, "scene": "Scene" } ] }
A shot may use "script": "street.py" instead of "file". Times and progress are in out/progress.json. Needs opencv-python, numpy and FFmpeg."""
import argparse, json, os, pathlib, shutil, subprocess, sys, time
import cv2
import numpy as np
A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('plan'); A.add_argument('--test', action='store_true'); A.add_argument('--status', action='store_true'); A.add_argument('--tries', type=int, default=3); A = A.parse_args()
plan = pathlib.Path(A.plan).resolve(); P = json.loads(plan.read_text(encoding='utf8')); here = plan.parent; out = here / P.get('out', 'render') / ('test' if A.test else 'full'); out.mkdir(parents=True, exist_ok=True)
exe = P.get('blender') or shutil.which('blender') or sys.exit('Say where Blender is: "blender" in the plan'); names = [s['name'] for s in P['shots']]
if len(names) != len(set(names)): sys.exit('two shots have the same name')


def light(f):
    try: i = cv2.imdecode(np.fromfile(str(f), np.uint8), cv2.IMREAD_COLOR)
    except (OSError, cv2.error): return None
    return None if i is None else float(i.mean())


def frames(s): return sorted({s['from'], (s['from'] + s['to']) // 2, s['to']}) if A.test else list(range(s['from'], s['to'] + 1))
def file(s, f): return out / s['name'] / f'f{f:04d}.png'
def missing(s):
    """Missing, broken or suddenly black. A shot that is dark on purpose needs "dark": true."""
    v = {f: light(file(s, f)) for f in frames(s)}; bad = [f for f, x in v.items() if x is None]; ok = [x for x in v.values() if x]
    if ok and not s.get('dark') and np.median(ok) > 4: bad += [f for f, x in v.items() if x is not None and x < .6]
    return sorted(bad)


INNER = r'''
import bpy, sys, json
a = json.loads(sys.argv[-1]); s = bpy.data.scenes.get(a["scene"] or "") or bpy.context.scene; bpy.context.window.scene = s
s.render.image_settings.media_type = "IMAGE"; s.render.image_settings.file_format = "PNG"; s.render.use_persistent_data = a["keep"]
s.render.resolution_percentage = 34 if a["test"] else 100
if a["fps"]: s.render.fps = a["fps"]
if s.rigidbody_world or any(m.type in ("CLOTH", "SOFT_BODY") for o in s.objects for m in o.modifiers):
    for f in range(s.frame_start, max(a["frames"]) + 1): s.frame_set(f)          # physics must run in order once
for f in a["frames"]:
    s.frame_set(f); s.render.filepath = a["dir"] + "/tmp.png"; bpy.ops.render.render(write_still=True, scene=s.name)
    import os; os.replace(a["dir"] + "/tmp.png", a["dir"] + "/f%04d.png" % f); print("DONE", f, flush=True)
'''
state = out / 'progress.json'; log = json.loads(state.read_text(encoding='utf8')) if state.exists() else {}
if A.status:
    for s in P['shots']: m = missing(s); print(f"{s['name']}: {len(frames(s)) - len(m)} of {len(frames(s))}", '' if m else 'finished')
    sys.exit()
def inspect(s):
    """The strict gate. Nobody has to ask for it: every shot is checked before it is rendered. What is left must be repaired, or accepted with a reason:
    "accept": {"70": "the post stands in the ground"} in the shot."""
    q = {**P.get('qa', {}), **s.get('qa', {})}; ok = {str(k): v for k, v in {**P.get('accept', {}), **s.get('accept', {})}.items()}; src = here / (s.get('file') or s['script']); key = f"{src.stat().st_mtime_ns} {s['from']} {s['to']} {q}"; old = log.get('qa ' + s['name'], {}); j = out / f"qa-{s['name']}.json"
    if old.get('key') != key or not j.exists():
        j.unlink(missing_ok=True); cmd = [exe, '-b', *([str(src)] if 'file' in s else ['--factory-startup', '-P', str(src)]), '-P', str(pathlib.Path(__file__).parent / 'qa.py'), '--', '--frames', f"{s['from']}-{s['to']}", '--json', str(j), *[x for k, v in q.items() for x in (f'--{k}', str(v))]]
        try: r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf8', errors='replace', timeout=P.get('qa_minutes', 10) * 60, cwd=here); (out / f"qa-{s['name']}.txt").write_text(r.stdout + r.stderr, encoding='utf8')
        except subprocess.TimeoutExpired: pass
        if not j.exists(): print(f"{s['name']}: the check did not finish, so this shot is NOT checked. Read {out / ('qa-' + s['name'] + '.txt')}"); return False
        log['qa ' + s['name']] = {'key': key}; state.write_text(json.dumps(log, indent=1), encoding='utf8')
    R = [r for r in json.loads(j.read_text(encoding='utf8'))['left'] if r['level'] == 'REPAIR' and str(r['n']) not in ok]
    for r in R[:12]: print(f"{s['name']}: REPAIR {r['n']} {r['where']}: {r['what']}. Do: {r['fix']}")
    return not R


def look(s):
    """The pictures themselves, straight after the render."""
    ok = {str(k) for k in {**P.get('accept', {}), **s.get('accept', {})}}; r = subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / 'qa_frames.py'), str(out / s['name']), '--from', str(s['from']), '--to', str(s['to']), '--fps', str(P.get('fps', 24))], capture_output=True, text=True, encoding='utf8', errors='replace'); (out / f"look-{s['name']}.txt").write_text(r.stdout + r.stderr, encoding='utf8'); L = [l for l in r.stdout.splitlines() if l.startswith('REPAIR') and l.split()[1].strip(':') not in ok]
    return L or ([] if r.returncode in (0, 1) and 'Traceback' not in r.stderr else ['the picture check did not run: ' + r.stderr.strip()[-160:]])


lock = out / 'running.lock'
def alive(pid):
    """Is that program still running? A render that was stopped leaves its lock behind and must not block the next one."""
    if os.name == 'nt':
        import ctypes
        k = ctypes.windll.kernel32; k.OpenProcess.restype = ctypes.c_void_p; h = k.OpenProcess(0x1000, False, pid)
        if not h: return k.GetLastError() == 5                                     # 5: it runs and belongs to somebody else
        c = ctypes.c_ulong(); k.GetExitCodeProcess(ctypes.c_void_p(h), ctypes.byref(c)); k.CloseHandle(ctypes.c_void_p(h)); return c.value == 259
    try: os.kill(pid, 0); return True
    except ProcessLookupError: return False
    except PermissionError: return True


try: fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, str(os.getpid()).encode())
except FileExistsError:
    old = lock.read_text().strip(); busy = alive(int(old)) if old.isdigit() else True
    if busy and time.time() - lock.stat().st_mtime < 900: sys.exit(f'Another render is running here. Two at once give black pictures. If not, delete {lock}')
    fd = None; lock.write_text(str(os.getpid()))
failed = []
try:
    inner = out / 'inner.py'; inner.write_text(INNER, encoding='utf8')
    for s in P['shots']:
        (out / s['name']).mkdir(exist_ok=True); good = inspect(s); os.utime(lock)
        if not good and not A.test: failed.append(s['name']); print(f"{s['name']}: NOT rendered. Repair the lines above, `qa.py --fix` does the safe ones, or accept one with a reason"); continue
        todo = missing(s); t0, n = time.time(), len(todo)
        for go in range(A.tries):
            if not todo: break
            job = {'scene': s.get('scene'), 'frames': todo, 'dir': (out / s['name']).as_posix(), 'test': A.test, 'fps': P.get('fps'), 'keep': go == 0}   # later tries free the memory after each picture
            cmd = [exe, '-b', *([str(here / s['file'])] if 'file' in s else ['--factory-startup', '--python-exit-code', '3', '-P', str(here / s['script'])]), '--python-exit-code', '3', '-P', str(inner), '--', json.dumps(job)]
            with open(out / s['name'] / f'log{go + 1}.txt', 'w', encoding='utf8') as lf:
                p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf8', errors='replace', cwd=here)
                for line in p.stdout:
                    lf.write(line)
                    if line.startswith('DONE'): os.utime(lock)
                p.wait()
            todo = missing(s)
            if todo: print(f"{s['name']}: try {go + 1} left {len(todo)} pictures, exit code {p.returncode}", flush=True)
        sec = time.time() - t0; log[s['name']] = {'pictures': len(frames(s)), 'missing': todo, 'seconds_each': round(sec / n, 2) if n else log.get(s['name'], {}).get('seconds_each')}; state.write_text(json.dumps(log, indent=1), encoding='utf8')
        if todo: failed.append(s['name']); print(f"{s['name']}: NOT finished, pictures {todo[:8]}. Read {out / s['name'] / 'log1.txt'}")
        elif not A.test and (w := look(s)): failed.append(s['name']); print(f"{s['name']}: rendered, but the pictures have faults\n  " + '\n  '.join(w))
        else: print(f"{s['name']}: finished, {n} new pictures" + (f', {sec / n:.1f} s each' if n else ''), flush=True)
        if A.test and n and not todo: k = s['to'] - s['from'] + 1; print(f"    full size about {sec / n * 8.6 * k / 60:.0f} min or less for {k} pictures")
finally:
    if fd is not None: os.close(fd)
    lock.unlink(missing_ok=True)
if failed: sys.exit(1)
if not A.test:
    lst = out / 'list.txt'; fps = P.get('fps', 24); lst.write_text(''.join(f"file '{file(s, f).as_posix()}'\nduration {1 / fps:.8f}\n" for s in P['shots'] for f in frames(s)), encoding='utf8'); film = out.parent / 'film.mp4'; n = sum(len(frames(s)) for s in P['shots'])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, *(['-i', here / P['sound']] if P.get('sound') else []), '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709', '-r', str(fps), '-frames:v', str(n), '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', *(['-c:a', 'aac', '-b:a', '192k', '-shortest'] if P.get('sound') else []), '-movflags', '+faststart', film], check=True); print(film)
