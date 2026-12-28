"""Finds the fastest render settings for this scene on this computer that still look the same.

    blender film.blend -b -P tune.py -- --look                          only: computer, scene, warnings
    blender film.blend -b -P tune.py -- [--frames 1,60,120] [--minutes 30] [--out tuned]
    blender film.blend -b -P tune.py -- --preview                       quick settings for work, no comparison
    blender -b --factory-startup -P tune.py -- --test [eevee|cycles]

Order: look at the computer, look at the scene, render test pictures, try one change at a time, keep it only when it is
faster AND looks the same, compare again at full size, write tuned/tuned.blend and tuned/report.json. The original file is never changed.
Resolution and textures in the final are never made smaller without asking: that is only offered, with its measured loss.
"The same" is measured, not promised. Look at tuned/compare.png yourself."""
import bpy, argparse, ctypes, json, math, os, platform, shutil, subprocess, sys, time
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
S = lambda: bpy.context.scene
ORDER = ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI')


# ---------- the computer ----------
def memory():
    """Total and free RAM in GB."""
    try:
        if os.name == 'nt':
            class M(ctypes.Structure): _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in ('total', 'free', 'a', 'b', 'c', 'd', 'e')]
            m = M(); m.l = ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.total / 2 ** 30, m.free / 2 ** 30
        if os.path.exists('/proc/meminfo'): d = {l.split(':')[0]: int(l.split()[1]) for l in open('/proc/meminfo')}; return d['MemTotal'] / 2 ** 20, d['MemAvailable'] / 2 ** 20
        t = int(subprocess.run(['sysctl', '-n', 'hw.memsize'], capture_output=True, text=True).stdout) / 2 ** 30; return t, None
    except Exception: return None, None
def vram():
    x = shutil.which('nvidia-smi')
    if not x: return []
    r = subprocess.run([x, '--query-gpu=name,memory.total,memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout; return [{'name': a, 'total_gb': round(float(b) / 1024, 1), 'free_gb': round(float(c) / 1024, 1)} for a, b, c in (l.split(', ') for l in r.strip().splitlines() if l.count(',') == 2)]
def computer():
    t, f = memory(); p = bpy.context.preferences.addons['cycles'].preferences if 'cycles' in bpy.context.preferences.addons else None; kinds = {}
    if p:
        have = [x[0] for x in p.get_device_types(bpy.context)]
        for k in ORDER:
            if k in have:
                try: n = [d.name for d in p.get_devices_for_type(k) if d.type == k]
                except Exception: n = []
                if n: kinds[k] = n
    return {'blender': bpy.app.version_string, 'system': platform.platform(), 'processor': platform.processor() or platform.machine(), 'threads': os.cpu_count(), 'ram_gb': t and round(t, 1), 'ram_free_gb': f and round(f, 1), 'cycles_devices': kinds, 'graphics_memory': vram()}
def use_device(kind):
    p = bpy.context.preferences.addons['cycles'].preferences
    if kind == 'CPU': S().cycles.device = 'CPU'; return
    p.compute_device_type = kind; p.refresh_devices()
    for d in p.devices: d.use = d.type == kind
    S().cycles.device = 'GPU'


# ---------- the scene ----------
def complexity(frame):
    s = S(); s.frame_set(frame); dg = bpy.context.evaluated_depsgraph_get(); cam = s.camera; W, H = s.render.resolution_x, s.render.resolution_y; tri = own = inst = 0; heavy = []; seen = {}
    for i in dg.object_instances:
        o = i.object
        if o.type != 'MESH': continue
        k = o.data.name_full
        if k not in seen: o.data.calc_loop_triangles(); seen[k] = len(o.data.loop_triangles); own += seen[k]
        tri += seen[k]; inst += i.is_instance
        if not i.is_instance and seen[k] > 5000 and cam:
            q = [world_to_camera_view(s, cam, i.matrix_world @ Vector(c)) for c in o.bound_box]
            if all(p.z > 0 for p in q): a = max(1, (min(1, max(p.x for p in q)) - max(0, min(p.x for p in q))) * W) * max(1, (min(1, max(p.y for p in q)) - max(0, min(p.y for p in q))) * H); heavy.append((round(seen[k] / a, 2), o.original.name, seen[k]))
    img = [i for i in bpy.data.images if i.users and i.size[0] and i.source in ('FILE', 'GENERATED', 'TILED') and i.name not in ('Render Result', 'Viewer Node')]; tex = sum(i.size[0] * i.size[1] * 4 * (4 if i.is_float else 1) for i in img) / 2 ** 30; vol = [m.name for m in bpy.data.materials if m.node_tree and any(l.to_socket.name == 'Volume' and l.to_node.type == 'OUTPUT_MATERIAL' for l in m.node_tree.links)] + (['world'] if s.world and s.world.node_tree and any(l.to_socket.name == 'Volume' for l in s.world.node_tree.links) else [])
    loose = [o.name for o in s.objects for m in o.modifiers if m.type in ('CLOTH', 'SOFT_BODY') and not m.point_cache.is_baked or m.type == 'FLUID' and m.fluid_type == 'DOMAIN' and not m.domain_settings.has_cache_baked_any]
    if s.rigidbody_world and not s.rigidbody_world.point_cache.is_baked: loose.append('rigid bodies')
    return {'triangles_seen': tri, 'triangles_stored': own, 'copies': inst, 'lights': sum(o.type == 'LIGHT' and not o.hide_render for o in s.objects), 'pictures': len(img), 'texture_gb': round(tex, 2), 'largest_picture': max((max(i.size) for i in img), default=0), 'volumes': vol, 'materials_with_many_nodes': [m.name for m in bpy.data.materials if m.node_tree and len(m.node_tree.nodes) > 60], 'too_dense': sorted(heavy, reverse=True)[:8], 'not_baked': loose, 'needs_about_gb': round(.6 + tex + own * (200 if s.render.engine == 'CYCLES' else 120) / 2 ** 30 + W * H * 16 * 12 / 2 ** 30, 2)}


# ---------- pictures ----------
def shot(frame, path):
    s = S(); s.frame_set(frame); s.render.filepath = path; s.render.image_settings.media_type = 'IMAGE'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGB'; t = time.perf_counter(); bpy.ops.render.render(write_still=True); t = time.perf_counter() - t
    i = bpy.data.images.load(path, check_existing=False); w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)[::-1, :, :3], t
def soft(a):
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)), 'edge'); return sum(p[1 + y:p.shape[0] - 1 + y, 1 + x:p.shape[1] - 1 + x] for y in (-1, 0, 1) for x in (-1, 0, 1)) / 9
def blocks(d, n=16): h, w = d.shape[0] // n * n, d.shape[1] // n * n; return d[:h, :w].reshape(h // n, n, w // n, n, -1).mean((1, 3, 4))
def differ(a, b):
    """Average and worst place, in steps of 255. Fine noise is taken out first, lost detail is measured on its own."""
    d = np.abs(soft(a) - soft(b)) * 255; e = lambda x: blocks(np.abs(x - soft(x)) * 255, 32); x, y = e(a), e(b); return {'mean': round(float(d.mean()), 2), 'worst': round(float(blocks(d).max()), 2), 'detail': round(float(np.percentile(y / np.maximum(x, .15), 5)), 2)}
def flicker(a, b): """Change between two neighbouring pictures that the original does not have."""; return round(float(np.abs((soft(b[1]) - soft(b[0])) - (soft(a[1]) - soft(a[0]))).mean() * 255), 2)
class Load:
    """Watches the graphics card while something is rendered, and the memory Blender holds afterwards."""
    def __enter__(self):
        x = shutil.which('nvidia-smi'); self.p = subprocess.Popen([x, '--query-gpu=memory.used,utilization.gpu', '--format=csv,noheader,nounits', '-lms', '200'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) if x else None; self.cpu = time.process_time(), time.perf_counter(); return self
    def __exit__(self, *_):
        c, t = time.process_time() - self.cpu[0], time.perf_counter() - self.cpu[1]; self.use = {'processor_percent': round(100 * c / max(t, 1e-6) / (os.cpu_count() or 1))}
        if self.p: self.p.terminate(); v = [[float(q) for q in l.split(',')] for l in self.p.communicate()[0].splitlines() if l.count(',') == 1 and 'N/A' not in l]; self.use |= {'card_memory_peak_gb': round(max(x[0] for x in v) / 1024, 2), 'card_percent': round(sum(x[1] for x in v) / len(v))} if v else {}
        if os.name == 'nt':
            class P(ctypes.Structure): _fields_ = [('cb', ctypes.c_ulong), ('faults', ctypes.c_ulong)] + [(n, ctypes.c_size_t) for n in ('peak', 'now', 'a', 'b', 'c', 'd', 'e', 'f')]
            m = P(); m.cb = ctypes.sizeof(P); k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p
            if k.K32GetProcessMemoryInfo(ctypes.c_void_p(k.GetCurrentProcess()), ctypes.byref(m), m.cb): self.use['ram_gb'] = round(m.now / 2 ** 30, 2)
def parts(a, b):
    """Where a difference sits: shadows, highlights and reflections, whole light, fine detail. Steps of 255."""
    g = soft(a).mean(2); d = np.abs(soft(a) - soft(b)).mean(2) * 255; return {'shadows': round(float(d[g <= np.percentile(g, 20)].mean()), 2), 'highlights_and_reflections': round(float(d[g >= np.percentile(g, 97)].mean()), 2), 'whole_light': round(abs(float((a - b).mean())) * 255, 2), 'texture_detail_kept': min(1.0, differ(a, b)['detail'])}
def render(frames, d, tag): R = [shot(f, os.path.join(d, f'{tag}-{f:04d}.png')) for f in frames]; return [r[0] for r in R], sum(r[1] for r in R) / len(R)


# ---------- the changes: name, only if, do. Each returns a function that undoes it ----------
def put(o, **kw):
    old = {k: getattr(o, k) for k in kw if hasattr(o, k)}
    for k in old: setattr(o, k, kw[k])
    return lambda: [setattr(o, k, v) for k, v in old.items()]
def lighter(dense):
    M = []
    for r, n, t in dense:
        o = bpy.data.objects.get(n)
        if r < 4 or not o or o.data.users > 1 or o.data.shape_keys or any(m.type in ('ARMATURE', 'CLOTH', 'SOFT_BODY', 'FLUID') for m in o.modifiers): continue
        m = o.modifiers.new('tune', 'DECIMATE'); m.ratio = max(.05, 2 / r); M.append((o, m))
    return (lambda: [o.modifiers.remove(m) for o, m in M]) if M else None
def changes(c, x):
    s = S(); r = s.render; y = s.cycles; v = s.eevee; big = x['needs_about_gb'] > .7 * min([g['total_gb'] for g in c['graphics_memory']] or [99]); L = [('keep loaded data between pictures', lambda: put(r, use_persistent_data=True) if not big and not r.use_persistent_data else None), ('fewer points on far objects', lambda: lighter(x['too_dense']))]
    if r.engine == 'CYCLES':
        n = y.samples; gpu = next((k for k in ORDER if k in c['cycles_devices']), None); den = ('OPENIMAGEDENOISE' if gpu != 'OPTIX' else 'OPENIMAGEDENOISE')
        def dev(k):
            p = bpy.context.preferences.addons['cycles'].preferences; o = (y.device, p.compute_device_type); use_device(k); return lambda: (setattr(p, 'compute_device_type', o[1]), setattr(y, 'device', o[0]))
        L = [(f'graphics card with {k}', lambda k=k: dev(k)) for k in c['cycles_devices']] + L
        if not y.use_adaptive_sampling: L.append(('adaptive samples, noise .01', lambda: put(y, use_adaptive_sampling=True, adaptive_threshold=.01)))
        L += [('light tree', lambda: put(y, use_light_tree=True) if not y.use_light_tree and x['lights'] > 3 else None), ('at most 8 bounces', lambda: put(y, max_bounces=8, diffuse_bounces=min(4, y.diffuse_bounces), glossy_bounces=min(4, y.glossy_bounces)) if y.max_bounces > 8 else None), ('larger steps in fog', lambda: put(y, volume_step_rate=y.volume_step_rate * 2) if x['volumes'] and hasattr(y, 'volume_step_rate') else None)]
        for k in (2, 4, 8): L.append((f'denoise and 1/{k} of the samples', lambda k=k: put(y, use_denoising=True, denoiser=den, denoising_input_passes='RGB_ALBEDO_NORMAL', denoising_prefilter='ACCURATE', samples=max(16, n // k)) if n // k >= 16 else None))
    else:
        n = v.taa_render_samples; q = v.volumetric_samples
        for k in (2, 4): L.append((f'1/{k} of the samples', lambda k=k: put(v, taa_render_samples=max(8, n // k)) if n // k >= 8 else None))
        L += [('one shadow ray', lambda: put(v, shadow_ray_count=1) if getattr(v, 'shadow_ray_count', 1) > 1 else None), ('fewer shadow steps', lambda: put(v, shadow_step_count=max(2, v.shadow_step_count // 2)) if getattr(v, 'shadow_step_count', 0) > 5 else None), ('half the steps in fog', lambda: put(v, volumetric_samples=max(32, q // 2)) if x['volumes'] and q >= 64 else None), ('reflections at half size', lambda: put(v.ray_tracing_options, resolution_scale='2') if v.use_raytracing and v.ray_tracing_options.resolution_scale == '1' else None)]
    return L
def ok(d, floor, fl, flo): return d['mean'] <= max(.8, floor['mean'] * 1.25) and d['worst'] <= max(4, floor['worst'] * 1.3) and d['detail'] >= min(.8, floor['detail'] * .85) and fl <= max(.5, flo * 1.25)


def tune(frames, out, minutes=None, extra=None, at=50):
    os.makedirs(out, exist_ok=True); s = S(); r = s.render; c = computer(); x = complexity(frames[len(frames) // 2]); full = r.resolution_percentage; keep = r.filepath, r.image_settings.media_type, r.image_settings.file_format; pair = sorted({f for q in frames for f in (q, min(q + 1, max(s.frame_end, q)))}); P = [(pair.index(q), pair.index(min(q + 1, max(s.frame_end, q)))) for q in frames]; report = {'computer': c, 'scene': x, 'tried': []}; done = []
    try:
        # the original settings at full size: without this no gain may be claimed
        shot(frames[0], os.path.join(out, 'warm-0.png'))
        with Load() as l0: O, T0 = render(frames, out, 'original')
        print(f'BENCH original settings, full size, pictures {frames}: {T0:.2f} s each', flush=True)
        r.resolution_percentage = max(10, full * at // 100); render(pair[:1], out, 'warm'); A, t0 = render(pair, out, 'a'); floor, flo = {'mean': 0, 'worst': 0, 'detail': 1}, 0
        if r.engine == 'CYCLES':
            sd = s.cycles.seed; s.cycles.seed = sd + 1; N, _ = render(pair, out, 'n'); s.cycles.seed = sd; D = [differ(a, b) for a, b in zip(A, N)]; floor = {'mean': max(d['mean'] for d in D), 'worst': max(d['worst'] for d in D), 'detail': min(d['detail'] for d in D)}; flo = max(flicker([A[i], A[j]], [N[i], N[j]]) for i, j in P)
        now = t0; print(f'TUNE start: {t0:.2f} s a picture at {at}% size, own noise {floor["mean"]}', flush=True); report['own_noise'] = floor
        for name, do, *force in changes(c, x) + (extra or []):
            undo = do()
            if undo is None: continue
            try: render(pair[:1], out, 'warm'); B, t = render(pair, out, 'b')
            except RuntimeError as e: undo(); report['tried'].append({'change': name, 'kept': False, 'why': str(e)[:120]}); print(f'TUNE no   {name}: failed', flush=True); continue
            D = [differ(a, b) for a, b in zip(A, B)]; d = {'mean': max(q['mean'] for q in D), 'worst': max(q['worst'] for q in D), 'detail': min(q['detail'] for q in D)}; fl = max(flicker([A[i], A[j]], [B[i], B[j]]) for i, j in P); same = ok(d, floor, fl, flo); fast = t < now * .97; good = same and fast or bool(force)
            report['tried'].append({'change': name, 'kept': good, 'seconds': round(t, 2), 'before': round(now, 2), 'difference': d, 'flicker': fl, 'why': '' if good else 'looks different' if not same else 'not faster'}); print(f"TUNE {'keep' if good else 'no  '} {name}: {now:.2f} to {t:.2f} s, difference {d['mean']} / worst {d['worst']} / detail {d['detail']} / flicker {fl}" + ('' if good else ', ' + report['tried'][-1]['why']), flush=True)
            if good: now = t; done.append((name, undo))
            else: undo()
        # proof at full size, on the middle picture
        r.resolution_percentage = full; m = frames[len(frames) // 2]; report['taken_back'] = []; wide = floor
        while True:
            shot(frames[0], os.path.join(out, 'warm-0.png'))
            with Load() as l1: N, t1 = render(frames, out, 'optimized')
            D = [differ(a, b) for a, b in zip(O, N)]; d = {'mean': max(q['mean'] for q in D), 'worst': max(q['worst'] for q in D), 'detail': min(q['detail'] for q in D)}; same = ok(d, wide, 0, 0)
            if not done or same and t1 < T0 * .97: break
            name, undo = done.pop(); undo(); report['taken_back'].append({'change': name, 'why': 'looks different at full size' if not same else 'not faster at full size', 'difference': d}); print(f"BENCH take back {name}: {report['taken_back'][-1]['why']}, {d}", flush=True)
            next(q for q in report['tried'] if q['change'] == name and q['kept'])['kept'] = False
        won = [q for q in report['tried'] if q['kept']]; t1 = t1 if won else T0; Q = [parts(a, b) for a, b in zip(O, N)] if won else []
        report['benchmark'] = {'pictures': frames, 'size': f'{r.resolution_x * full // 100}x{r.resolution_y * full // 100}', 'original_seconds': round(T0, 2), 'optimized_seconds': round(t1, 2), 'saved_seconds': round(T0 - t1, 2), 'less_time_percent': round(100 * (1 - t1 / T0), 1), 'difference': d if won else None, 'by_part': {k: (min if 'kept' in k else max)(q[k] for q in Q) for k in Q[0]} if Q else None, 'load_original': l0.use, 'load_optimized': l1.use if won else l0.use}
        report |= {'seconds_each_full': round(t1, 2), 'pictures': s.frame_end - s.frame_start + 1, 'faster': round(T0 / t1, 2)}; report['minutes'] = round(t1 * report['pictures'] / 60, 1)
        bpy.data.scenes.update() if hasattr(bpy.data.scenes, 'update') else None
        r.filepath, r.image_settings.media_type, r.image_settings.file_format = keep; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(out, 'tuned.blend')), copy=True) if won else None
        r.resolution_percentage = max(10, full * at // 100); B, _ = render(pair, out, 'b'); D = [np.abs(soft(a) - soft(b)) for a, b in zip(A, B)]; w = max(range(len(D)), key=lambda i: blocks(D[i]).max()); board = np.concatenate([A[w], B[w], np.clip(D[w] * 12, 0, 1)], 1)[::-1]; i = bpy.data.images.new('cmp', board.shape[1], board.shape[0]); i.pixels.foreach_set(np.concatenate([board, np.ones((*board.shape[:2], 1), np.float32)], 2).astype(np.float32).ravel()); i.filepath_raw = os.path.abspath(os.path.join(out, 'compare.png')); i.file_format = 'PNG'; i.save()
        if minutes and report['minutes'] > minutes:
            small, t2 = None, None; r.resolution_percentage = full * 75 // 100; _, t2 = shot(m, os.path.join(out, 'small.png')); report['offer'] = f"{report['minutes']} minutes, wanted {minutes}. At 75% size about {t2 * report['pictures'] / 60:.1f} minutes, but softer. Ask before doing this. Other ways: fewer or shorter shots, a night for the render"
    finally:
        r.resolution_percentage = full; r.filepath, r.image_settings.media_type, r.image_settings.file_format = keep
        for f in os.listdir(out):
            if f.startswith(('warm-', 'n-')): os.remove(os.path.join(out, f))
    json.dump(report, open(os.path.join(out, 'report.json'), 'w', encoding='utf8'), indent=1); written(report, out); print(f"TUNE {report['faster']} times as fast. Full size {report['seconds_each_full']} s a picture, about {report['minutes']} minutes for {report['pictures']} pictures. {report.get('offer', '')}"); return report
def written(R, out):
    b = R['benchmark']; T = lambda s: f'{s * R["pictures"] / 60:.1f} min'; c = R['computer']; row = lambda n, x, y: f'| {n} | {x} | {y} |'; U = {'card_memory_peak_gb': 'Memory of the card, highest, GB', 'card_percent': 'Work of the card, %', 'processor_percent': 'Work of the processor, %', 'ram_gb': 'RAM held by Blender, GB'}
    t = ['# Render benchmark', '', f"Same pictures {b['pictures']} at {b['size']}, before and after. Blender {c['blender']}, {', '.join(g['name'] for g in c['graphics_memory']) or c['processor']}.", '', '| | Original | Optimized |', '|---|---|---|', row('Seconds for each picture', b['original_seconds'], b['optimized_seconds']), row(f"Whole film, {R['pictures']} pictures, estimated", T(b['original_seconds']), T(b['optimized_seconds']))] + [row(n, b['load_original'].get(k, 'not read'), b['load_optimized'].get(k, 'not read')) for k, n in U.items()]
    t += ['', f"**{b['less_time_percent']}% less render time.**" if b['less_time_percent'] >= 3 else '**No gain. The original settings stay.**', '']
    if b['by_part']: t += ['Largest difference, in steps of 255 (below 1 cannot be seen): ' + ', '.join(f"{k.replace('_', ' ')} {v}" for k, v in b['by_part'].items() if 'kept' not in k) + f". Fine detail kept: {b['by_part']['texture_detail_kept']:.0%}.", '']
    t += ['| Change | Result |', '|---|---|'] + [f"| {q['change']} | {'kept' if q['kept'] else 'taken back: ' + next((w['why'] for w in R['taken_back'] if w['change'] == q['change']), q.get('why', ''))} |" for q in R['tried']] + ['', 'The memory and work of the card include other programs that are open. Pictures: `original-*.png`, `optimized-*.png`, `compare.png`.']; open(os.path.join(out, 'report.md'), 'w', encoding='utf8').write('\n'.join(t) + '\n')
def preview():
    s = S(); s.render.resolution_percentage = 50; s.render.use_simplify = True; s.render.simplify_subdivision_render = 1; s.cycles.samples = min(s.cycles.samples, 32); s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.eevee.taa_render_samples = min(s.eevee.taa_render_samples, 16); k = next(iter(computer()['cycles_devices']), None)
    if k: use_device(k)
def warn(c, x):
    W = []; g = [q['total_gb'] for q in c['graphics_memory']]
    if x['not_baked']: W.append('bake first: ' + ', '.join(x['not_baked']))
    if g and x['needs_about_gb'] > .7 * min(g): W.append(f"about {x['needs_about_gb']} GB needed, the card has {min(g)} GB. Make far textures smaller, use copies, render layers apart")
    if not c['cycles_devices']: W.append('Cycles found no graphics card, it will use the processor. EEVEE needs a working graphics driver')
    if c['ram_free_gb'] and c['ram_free_gb'] < 4: W.append(f"only {c['ram_free_gb']} GB of RAM free: close other programs")
    if x['materials_with_many_nodes']: W.append('bake these materials to pictures: ' + ', '.join(x['materials_with_many_nodes'][:5]))
    if x['lights'] > 24: W.append(f"{x['lights']} lights: small far lamps can do without shadow")
    W += [f'{n}: {t:,} triangles, {r} for each pixel it covers' for r, n, t in x['too_dense'] if r > 4]; return W


def test(out, only):
    def scene(engine):
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.preferences.addon_enable(module='cycles'); s = S(); s.world = bpy.data.worlds.new('w'); s.render.engine = engine; s.render.resolution_x, s.render.resolution_y = 640, 360; s.frame_end = 48; bpy.ops.mesh.primitive_plane_add(size=20)
        n = 500; u, v = np.meshgrid(np.linspace(0, math.tau, n), np.linspace(0, math.pi, n)); far = bpy.data.meshes.new('far'); i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel(); far.from_pydata((.12 * np.stack([np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), np.cos(v)], -1)).reshape(-1, 3).tolist(), [], np.stack([i, i + n, i + n + 1, i + 1], 1).tolist()); far.update(); s.collection.objects.link(q := bpy.data.objects.new('far ball', far)); q.location = (1.4, 3, .12)
        bpy.ops.mesh.primitive_monkey_add(location=(0, 0, 1)); o = bpy.context.object; m = bpy.data.materials.new('m'); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.7, .2, .1, 1); b.inputs['Roughness'].default_value = .3; o.data.materials.append(m)
        for f, z in ((1, 0), (48, 1)): o.rotation_euler.z = z; o.keyframe_insert('rotation_euler', frame=f)
        for p, e in (((-3, -3, 4), 300), ((4, -2, 3), 80)): bpy.ops.object.light_add(type='AREA', location=p); l = bpy.context.object; l.data.energy = e; l.data.size = 1.5; l.rotation_euler = (Vector((0, 0, 1)) - l.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.ops.object.camera_add(location=(0, -6, 2)); c = bpy.context.object; c.rotation_euler = (Vector((0, 0, 1)) - c.location).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
        if engine == 'CYCLES': s.cycles.samples = 256; s.cycles.use_adaptive_sampling = False; s.cycles.use_denoising = False; s.cycles.device = 'CPU'
        else: s.eevee.taa_render_samples = 128
    def bad(): u = [put(l, use_shadow=False) for l in bpy.data.lights]; return lambda: [q() for q in u]
    def late():
        def h(*_): [setattr(l, 'use_shadow', S().render.resolution_percentage < 100) for l in bpy.data.lights]
        bpy.app.handlers.render_pre.append(h); return lambda: (bpy.app.handlers.render_pre.remove(h), [setattr(l, 'use_shadow', True) for l in bpy.data.lights])
    for e in [k for k in ('BLENDER_EEVEE', 'CYCLES') if only == 'all' or only.upper() in k]:
        t9 = time.time(); scene(e); print(f'TEST scene for {e} ready in {time.time() - t9:.1f} s', flush=True); r = tune([10, 40], os.path.join(out, e.lower()), extra=[('TEST no shadows, must be refused', bad), ('TEST harms only at full size, must be taken back', late, True)]); t = {q['change']: q for q in r['tried']}; h = t['TEST no shadows, must be refused']; assert not h['kept'] and h['difference']['worst'] > 4, h; assert all(l.use_shadow for l in bpy.data.lights); assert r['faster'] > 1.3, r['faster']; assert any('full size' in q['change'] for q in r['taken_back']), r['taken_back']; g = r['benchmark']; assert g['less_time_percent'] == round(100 * (1 - g['optimized_seconds'] / g['original_seconds']), 1) or abs(g['less_time_percent'] - 100 * (1 - 1 / r['faster'])) < 2; assert os.path.exists(os.path.join(out, e.lower(), 'tuned.blend')); print(f"TEST ok {e}: {r['faster']} times as fast, harmful change refused and undone", flush=True)


if __name__ == '__main__':
    A = argparse.ArgumentParser(); A.add_argument('--look', action='store_true'); A.add_argument('--preview', action='store_true'); A.add_argument('--test', nargs='?', const='all', choices=['all', 'eevee', 'cycles']); A.add_argument('--frames'); A.add_argument('--minutes', type=float); A.add_argument('--out', default='tuned'); A.add_argument('--at', type=int, default=50); A = A.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []); s = S()
    if A.test: test(A.out, A.test)
    elif A.preview: preview(); os.makedirs(A.out, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(A.out, 'preview.blend')), copy=True)
    else:
        F = [int(x) for x in A.frames.split(',')] if A.frames else sorted({s.frame_start, (s.frame_start + s.frame_end) // 2, s.frame_end}); c = computer(); x = complexity(F[len(F) // 2]); print('COMPUTER', json.dumps(c)); print('SCENE', json.dumps(x))
        for w in warn(c, x): print('NOTE', w)
        if x['not_baked'] and not A.look: sys.exit('Bake the simulation first, otherwise the test pictures are wrong.')
        if not A.look: tune(F, A.out, A.minutes, at=A.at)
