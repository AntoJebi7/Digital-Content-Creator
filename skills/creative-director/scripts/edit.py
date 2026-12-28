#!/usr/bin/env python3
"""Editing moves of the big programs, made with FFmpeg, OpenCV and numpy. The original file is never changed.

  python edit.py --test all                          every move on small made clips, with a measurement, about a minute
  python edit.py scenes in.mp4                       where the shots change
  python edit.py highlights in.mp4 --seconds 20      best parts by movement and sound, as a list to choose from
  python edit.py reframe in.mp4 out.mp4 --size 1080x1920      follow the face or the moving subject, no jumps
  python edit.py steady in.mp4 out.mp4               take the shake out
  python edit.py ramp in.mp4 out.mp4 --at 1.2-1.8 --speed 0.25      slow part inside a normal clip, smooth in and out
  python edit.py smooth in.mp4 out.mp4 --fps 60      new pictures between the old ones (optical flow)
  python edit.py key person.mp4 back.mp4 out.mp4     green screen, with the green spill removed
  python edit.py remove in.mp4 out.mp4 --box 40,30,120,40    fill a small still thing, such as a mark on the wall
  python edit.py grade in.mp4 out.mp4 --lut look.cube
  python edit.py match in.mp4 like.mp4 out.mp4       colours of one shot closer to another
  python edit.py duck voice.wav music.mp3 out.wav    music goes down under the voice
  python edit.py voice in.wav out.wav                less noise, clear, even, -16 LUFS
  python edit.py silence in.mp4                      gaps in the speech
  python edit.py fade a.wav b.wav out.wav --seconds 1
  python edit.py master in.mp4 out.mp4 --for web|edit|alpha|small     H.264, DNxHR, ProRes 4444, small H.264
  python edit.py timeline cuts.json out.edl|out.fcpxml       opens in other editors

cuts.json: {"fps": 25, "size": [1920,1080], "clips": [{"file": "a.mp4", "in": 1.0, "out": 3.2}]}
Needs Python 3.10, FFmpeg, opencv-python and numpy. No account."""
import argparse, json, math, pathlib, re, subprocess, sys, tempfile, time
import cv2
import numpy as np
try: cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
except AttributeError: pass


def ff(*a, read=False):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-y', *map(str, a)], capture_output=True, text=True, errors='replace')
    if r.returncode: raise RuntimeError(r.stderr[-700:])
    return r.stderr
def info(f):
    d = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(f)], capture_output=True, text=True, check=True).stdout); v = next((s for s in d['streams'] if s['codec_type'] == 'video'), None); a = any(s['codec_type'] == 'audio' for s in d['streams']); out = {'seconds': float(d['format']['duration']), 'sound': a}
    if v: n, m = map(int, v['r_frame_rate'].split('/')); out |= {'w': v['width'], 'h': v['height'], 'fps': n / m, 'rate': v['r_frame_rate'], 'codec': v['codec_name'], 'pix': v['pix_fmt']}
    return out
def frames(f):
    c = cv2.VideoCapture(str(f))
    while True:
        ok, i = c.read()
        if not ok: break
        yield i
    c.release()
def writer(out, w, h, rate, src=None):
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(rate), '-i', '-']
    if src and info(src)['sound']: cmd += ['-i', str(src), '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k']
    return subprocess.Popen(cmd + ['-vf', 'scale=flags=accurate_rnd+full_chroma_int+full_chroma_inp', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out)], stdin=subprocess.PIPE)
def end(p):
    p.stdin.close()
    if p.wait(): raise RuntimeError('FFmpeg could not write the film')
def sound(f, sr=16000):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True); return np.frombuffer(r.stdout, np.float32)


# ---------- finding ----------
def scenes(f, strong=.32):
    """A cut changes the colours and the picture at the same time. A flash comes back and is not a cut."""
    H, G = [], []
    for i in frames(f):
        s = cv2.resize(i, (96, 54), interpolation=cv2.INTER_AREA); h = cv2.calcHist([cv2.cvtColor(s, cv2.COLOR_BGR2HSV)], [0, 1, 2], None, [12, 6, 6], [0, 180, 0, 256, 0, 256]).ravel(); H.append(np.sqrt(h / h.sum())); G.append(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY).astype(np.float32))
    gap = lambda a, b: .5 * math.sqrt(max(0, 1 - float(H[a] @ H[b]))) + .5 * min(1, float(np.abs(G[a] - G[b]).mean()) / 50); d = [gap(i, i + 1) for i in range(len(G) - 1)]; fps = info(f)['fps']; out = []
    for i, x in enumerate(d):
        near = np.median((d[max(0, i - 8):i] + d[i + 1:i + 9]) or [0])
        if x > strong and x > near * 2.5 and all(gap(i, min(i + k, len(G) - 1)) > strong * .7 for k in (2, 3, 4)) and all(gap(max(i - k, 0), i + 1) > strong * .7 for k in (1, 2, 3)) and (not out or i + 1 - out[-1] > 4): out.append(i + 1)
    return [round(i / fps, 3) for i in out]
def highlights(f, seconds=20):
    """Not taste, only a first sort: movement and loudness for each shot. Choose by watching."""
    I = info(f); g = [cv2.cvtColor(cv2.resize(i, (64, 36)), cv2.COLOR_BGR2GRAY).astype(np.float32) for i in frames(f)]; m = np.r_[0, [np.abs(a - b).mean() for a, b in zip(g, g[1:])]]; a = sound(f) if I['sound'] else np.zeros(1); cut = [0, *scenes(f), I['seconds']]; S = []
    for s, e in zip(cut, cut[1:]):
        x = m[int(s * I['fps']) + 1:int(e * I['fps'])]; y = a[int(s * 16000):int(e * 16000)]; S.append([s, e, float(np.clip(x, 0, 30).mean()) if len(x) else 0, float(np.sqrt((y ** 2).mean())) if len(y) else 0])
    q = lambda k: max(x[k] for x in S) or 1; mx, ax = q(2), q(3); R = sorted(({'from': round(s, 2), 'to': round(e, 2), 'score': round(.5 * a / mx + .5 * b / ax, 2)} for s, e, a, b in S), key=lambda x: -x['score']); keep, t = [], 0
    for r in R:
        if t < seconds: keep.append(r); t += r['to'] - r['from']
    return sorted(keep, key=lambda r: r['from'])
def silence(f, level=-38, least=.45):
    t = ff('-i', f, '-af', f'silencedetect=n={level}dB:d={least}', '-vn', '-f', 'null', '-'); a = [float(x) for x in re.findall(r'silence_start: ([\d.-]+)', t)]; b = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', t)]; return [(round(max(0, s), 2), round(e, 2)) for s, e in zip(a, b + [info(f)['seconds']])]


# ---------- picture ----------
def faces(img):
    m = pathlib.Path(__file__).parent / 'face_detection_yunet.onnx'
    if not m.exists() or not hasattr(cv2, 'FaceDetectorYN'): return []
    h, w = img.shape[:2]; k = 480 / max(h, w); s = cv2.resize(img, None, fx=k, fy=k); d = cv2.FaceDetectorYN.create(str(m), '', (s.shape[1], s.shape[0]), .7); r = d.detect(s)[1]; return [] if r is None else [tuple(x[:4] / k) for x in r]
def reframe(f, out, size='1080x1920'):
    """Looks for a face, else for what moves. One smooth path for each shot, a jump only on a cut."""
    I = info(f); W, H = map(int, size.split('x')); cut = [0, *[round(x * I['fps']) for x in scenes(f)], 10 ** 9]; C, last = [], None
    for n, i in enumerate(frames(f)):
        s = cv2.GaussianBlur(cv2.cvtColor(cv2.resize(i, (160, 90)), cv2.COLOR_BGR2GRAY), (5, 5), 0).astype(np.float32); p = None
        if n % 5 == 0 and (q := faces(i)): x = max(q, key=lambda r: r[2] * r[3]); p = ((x[0] + x[2] / 2) / I['w'], (x[1] + x[3] / 2) / I['h'], 3.)
        elif last is not None and n not in cut:
            d = np.abs(s - last); d[d < 8] = 0
            if d.sum() > 60: y, x = np.mgrid[0:90, 0:160]; p = ((d * x).sum() / d.sum() / 160, (d * y).sum() / d.sum() / 90, 1.)
        C.append(p); last = s
    path = np.full((len(C), 2), .5)
    for a, b in zip(cut, cut[1:]):
        b = min(b, len(C)); k = [i for i in range(a, b) if C[i]]
        if not k: continue
        for j in (0, 1): v = np.interp(range(a, b), k, [C[i][j] for i in k]); r = max(3, int(I['fps'] * .8)); v = np.pad(v, r, 'edge'); w = np.hanning(2 * r + 1); path[a:b, j] = np.convolve(v, w / w.sum(), 'valid')
    k = max(W / I['w'], H / I['h']); cw, ch = W / k, H / k; p = writer(out, W, H, I['rate'], f)
    for n, i in enumerate(frames(f)):
        cx, cy = path[min(n, len(path) - 1)]; x = np.clip(cx * I['w'], cw / 2, I['w'] - cw / 2); y = np.clip(cy * I['h'], ch / 2, I['h'] - ch / 2); p.stdin.write(cv2.resize(cv2.getRectSubPix(i, (round(cw), round(ch)), (float(x), float(y))), (W, H), interpolation=cv2.INTER_CUBIC).tobytes())
    end(p); return path
def steady(f, out):
    with tempfile.TemporaryDirectory() as t: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(pathlib.Path(f).resolve()), '-vf', 'vidstabdetect=shakiness=8:accuracy=15:result=t.trf', '-f', 'null', '-'], cwd=t, check=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(pathlib.Path(f).resolve()), '-vf', 'vidstabtransform=input=t.trf:smoothing=20:optzoom=1:interpol=bicubic,unsharp=3:3:.4', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'copy', str(pathlib.Path(out).resolve())], cwd=t, check=True)
def ramp(f, out, at, speed=.25, ease=.3):
    """Time is a curve. Between two pictures the movement is measured, so slow parts do not stutter. The sound is left out: put a new one."""
    I = info(f); a, b = map(float, at.split('-')); fps = I['fps']; F = list(frames(f)); t, T = 0., []
    while t < I['seconds'] - 1.01 / fps: T.append(t); q = np.clip(min((t - a) / ease + 1, (b - t) / ease + 1), 0, 1); q = q * q * (3 - 2 * q); t += (1 + (speed - 1) * q) / fps
    p = writer(out, I['w'], I['h'], I['rate']); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); C = {}
    for t in T: n = min(t * fps, len(F) - 1); i, k = int(n), n - int(n); p.stdin.write((F[i] if k < .02 or i + 1 >= len(F) else between(F[i], F[i + 1], k, D, C, i)).tobytes())
    end(p); return T
def between(a, b, k, D, C=None, key=None):
    k = float(k)
    if C is None or key not in C:
        g, h = (cv2.cvtColor(x, cv2.COLOR_BGR2GRAY) for x in (a, b)); v = D.calc(g, h, None), D.calc(h, g, None)
        if C is not None: C.clear(); C[key] = v
    else: v = C[key]
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32); p = cv2.remap(a, x - k * v[0][..., 0], y - k * v[0][..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); q = cv2.remap(b, x - (1 - k) * v[1][..., 0], y - (1 - k) * v[1][..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); return cv2.addWeighted(p, 1 - k, q, k, 0)
def smooth(f, out, fps=60):
    I = info(f); cut = {round(x * I['fps']) for x in scenes(f)}; F = list(frames(f)); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); p = writer(out, I['w'], I['h'], fps, f); C = {}
    for n in range(int(len(F) / I['fps'] * fps)): t = n / fps * I['fps']; i = min(int(t), len(F) - 1); k = t - i; p.stdin.write((F[i] if k < .02 or i + 1 >= len(F) or i + 1 in cut else between(F[i], F[i + 1], k, D, C, i)).tobytes())
    end(p)
def key(f, back, out):
    I = info(f); ff('-i', f, '-stream_loop', '-1', '-i', back, '-filter_complex', f"[0:v]chromakey=0x00FF00:0.17:0.06,despill=green:mix=.6[p];[1:v]scale={I['w']}:{I['h']}:force_original_aspect_ratio=increase,crop={I['w']}:{I['h']},fps={I['rate']}[b];[b][p]overlay=shortest=1,format=yuv420p", '-map', '0:a?', '-c:a', 'copy', '-crf', 16, '-t', I['seconds'], out)
def remove(f, out, box):
    x, y, w, h = map(int, box.split(',')); I = info(f); p = writer(out, I['w'], I['h'], I['rate'], f); m = np.zeros((I['h'], I['w']), np.uint8); m[y:y + h, x:x + w] = 255
    for i in frames(f): p.stdin.write(cv2.inpaint(i, m, 5, cv2.INPAINT_TELEA).tobytes())
    end(p)
def grade(f, out, lut):
    with tempfile.TemporaryDirectory() as t: pathlib.Path(t, 'l.cube').write_bytes(pathlib.Path(lut).read_bytes()); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(pathlib.Path(f).resolve()), '-vf', 'lut3d=l.cube:interp=tetrahedral', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'copy', str(pathlib.Path(out).resolve())], cwd=t, check=True)
def match(f, like, out, much=.8):
    def st(v): x = np.concatenate([cv2.cvtColor(cv2.resize(i, (96, 54)), cv2.COLOR_BGR2LAB).reshape(-1, 3) for n, i in enumerate(frames(v)) if n % 6 == 0]).astype(np.float32); return x.mean(0), x.std(0) + 1e-3
    (m, s), (n, r) = st(f), st(like); k = np.clip(r / s, .6, 1.6); I = info(f); p = writer(out, I['w'], I['h'], I['rate'], f)
    for i in frames(f): a = cv2.cvtColor(i, cv2.COLOR_BGR2LAB).astype(np.float32); b = (a - m) * k + n; p.stdin.write(cv2.cvtColor(np.clip(a + (b - a) * much, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).tobytes())
    end(p)


# ---------- sound ----------
def loud(f): t = ff('-i', f, '-af', 'ebur128=peak=true', '-vn', '-f', 'null', '-'); return float(re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', t)[-1]), float(re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', t)[-1])
def level(f, out, lufs=-14, pre=''):
    """Two passes: measure, then one even change. So the music does not pump."""
    t = ff('-i', f, '-af', f'{pre}loudnorm=I={lufs}:TP=-1.5:LRA=11:print_format=json', '-vn', '-f', 'null', '-'); j = json.loads(t[t.rindex('{'):t.rindex('}') + 1]); ff('-i', f, '-vn', '-af', f"{pre}loudnorm=I={lufs}:TP=-1.5:LRA=11:linear=true:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}", '-ar', 48000, out)
def voice(f, out):
    """The noise is measured in the quietest tenth of the recording. More than 16 dB less noise sounds like under water."""
    x = sound(f); x = x[:len(x) // 800 * 800].reshape(-1, 800); n = 20 * math.log10(np.percentile(np.sqrt((x ** 2).mean(1)), 10) + 1e-6); level(f, out, -16, f'highpass=f=75,afftdn=nr=16:nf={np.clip(n + 6, -80, -20):.0f},equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=2.5,deesser=i=.3,acompressor=threshold=-20dB:ratio=3:attack=8:release=140:makeup=2,')
def duck(v, m, out, down=2): ff('-i', v, '-stream_loop', '-1', '-i', m, '-filter_complex', f"[0:a]aresample=48000,asplit[v][k];[1:a]aresample=48000,volume=-6dB[m];[m][k]sidechaincompress=threshold=.03:ratio={down}:attack=60:release=450[d];[v][d]amix=2:duration=first:normalize=0,alimiter=limit=.84", '-ar', 48000, out)
def fade(a, b, out, seconds=1): ff('-i', a, '-i', b, '-filter_complex', f'acrossfade=d={seconds}:c1=qsin:c2=qsin', '-ar', 48000, out)


# ---------- files for others ----------
KIND = {'web': ('.mp4', ['-vf', 'setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart']), 'small': ('.mp4', ['-c:v', 'libx264', '-preset', 'slow', '-crf', '25', '-maxrate', '4M', '-bufsize', '8M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart']), 'edit': ('.mov', ['-c:v', 'dnxhd', '-profile:v', 'dnxhr_hq', '-pix_fmt', 'yuv422p', '-c:a', 'pcm_s16le']), 'alpha': ('.mov', ['-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-alpha_bits', '16', '-c:a', 'pcm_s16le'])}
def master(f, out, kind='web'):
    ext, a = KIND[kind]
    if pathlib.Path(out).suffix != ext: raise SystemExit(f'{kind} needs a {ext} file')
    if pathlib.Path(out).resolve() == pathlib.Path(f).resolve(): raise SystemExit('the original is never overwritten')
    ff('-i', f, *a, out)
def timeline(plan, out):
    p = json.loads(pathlib.Path(plan).read_text(encoding='utf8')); fps = p['fps']; W, H = p.get('size', [1920, 1080]); fr = lambda s: round(s * fps); tc = lambda n: f'{n // (fps * 3600):02d}:{n // (fps * 60) % 60:02d}:{n // fps % 60:02d}:{n % fps:02d}'; at = 0; out = pathlib.Path(out)
    if fps != int(fps): raise SystemExit('only whole frame rates here, 23.976 and 29.97 need drop frame care')
    if out.suffix == '.edl':
        L = ['TITLE: ' + out.stem[:60], 'FCM: NON-DROP FRAME', '']
        for n, c in enumerate(p['clips'], 1): d = fr(c['out']) - fr(c['in']); L += [f"{n:03d}  AX       V     C        {tc(fr(c['in']))} {tc(fr(c['out']))} {tc(3600 * fps + at)} {tc(3600 * fps + at + d)}", f"* FROM CLIP NAME: {pathlib.Path(c['file']).name}", '']; at += d
        out.write_text('\n'.join(L), encoding='ascii', errors='replace', newline='\r\n')
    else:
        from xml.sax.saxutils import quoteattr as q
        here = pathlib.Path(plan).resolve().parent; A, S, ids = [], [], {}
        for c in p['clips']:
            f = (here / c['file']).resolve(); I = info(f)
            if f not in ids: ids[f] = f'r{len(ids) + 2}'; A.append(f'<asset id="{ids[f]}" name={q(f.stem)} start="0s" duration="{fr(I["seconds"])}/{fps}s" hasVideo="1" hasAudio="{int(I["sound"])}" format="r1"><media-rep kind="original-media" src={q(f.as_uri())}/></asset>')
            d = fr(c['out']) - fr(c['in']); S.append(f'<asset-clip ref="{ids[f]}" name={q(f.stem)} offset="{at}/{fps}s" start="{fr(c["in"])}/{fps}s" duration="{d}/{fps}s"/>'); at += d
        out.write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n<fcpxml version="1.9"><resources><format id="r1" frameDuration="1/{fps}s" width="{W}" height="{H}"/>{"".join(A)}</resources><library><event name="import"><project name={q(out.stem)}><sequence format="r1" duration="{at}/{fps}s"><spine>{"".join(S)}</spine></sequence></project></event></library></fcpxml>\n', encoding='utf8')
    return at


# ================= tests on made clips =================
T = {}
def test(f): T[f.__name__[2:]] = f; return f
def made(p, n, draw, w=320, h=180, fps=25):
    o = writer(p, w, h, fps)
    for i in range(n): o.stdin.write(draw(i).astype(np.uint8).tobytes())
    end(o); return p
R = np.random.default_rng(4); BG = cv2.resize(R.integers(40, 200, (24, 42, 3)).astype(np.uint8), (420, 240), interpolation=cv2.INTER_CUBIC)
def ball(i, x, y=90, r=16, bg=None, c=(240, 240, 240)): a = (BG[30:210, 50:370] if bg is None else bg).copy(); cv2.circle(a, (round(x * 16), round(y * 16)), r * 16, c, -1, cv2.LINE_AA, 4); return a
def spot(f):
    out = []
    for i in frames(f): m = i.min(2) > 225; y, x = np.nonzero(m); out.append(x.mean() if len(x) > 20 else np.nan)
    return np.array(out)
def tone(p, parts, sr=48000):
    import wave
    x = np.concatenate([np.sin(2 * np.pi * hz * np.arange(int(s * sr)) / sr) * a for hz, s, a in parts]); w = wave.open(str(p), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((x * 32000).astype(np.int16).tobytes()); w.close(); return p
def band(x, hz, sr=16000): f = np.abs(np.fft.rfft(x * np.hanning(len(x)))) / len(x); k = np.fft.rfftfreq(len(x), 1 / sr); return 20 * math.log10(f[(k > hz - 15) & (k < hz + 15)].max() + 1e-9)
@test
def t_scenes(d):
    f = made(d / 's.mp4', 100, lambda i: np.full((180, 320, 3), 255) if i == 45 else ball(i, 60 + i * 2, bg=[BG[30:210, 50:370], BG[:180, :320][::-1] // 2, 255 - BG[60:240, 100:420]][0 if i < 30 else 1 if i < 70 else 2])); r = scenes(f); assert r == [1.2, 2.8], r; return f'cuts at 1.2 and 2.8 s found, a white flash at 1.8 s ignored'
@test
def t_highlights(d):
    v = made(d / 'h0.mp4', 150, lambda i: ball(i, 160 if i // 50 != 1 else 60 + (i % 10) * 20, bg=[BG[30:210, 50:370], 255 - BG[30:210, 50:370], BG[:180, :320] // 3][i // 50])); a = tone(d / 'h.wav', [(200, 2, .05), (200, 2, .8), (200, 2, .05)]); f = d / 'h.mp4'; ff('-i', v, '-i', a, '-c:v', 'copy', f); r = highlights(f, 2); assert len(r) == 1 and abs(r[0]['from'] - 2) < .1, r; return 'the loud part with movement comes first'
@test
def t_reframe(d):
    f = made(d / 'r.mp4', 75, lambda i: ball(i, 40 + i * 3.2)); reframe(f, d / 'r2.mp4', '360x640'); I = info(d / 'r2.mp4'); x = spot(d / 'r2.mp4') / 360; seen = np.mean(~np.isnan(x)); step = np.nanmax(np.abs(np.diff(x))); assert (I['w'], I['h']) == (360, 640) and seen > .97 and step < .08, (seen, step); return f'subject visible in {seen:.0%} of the pictures, largest step {step:.1%} of the width'
@test
def t_steady(d):
    s = np.cumsum(R.normal(0, 1.6, (75, 2)), 0) * .3 + R.normal(0, 2.5, (75, 2)); big = cv2.resize(R.integers(0, 255, (60, 90, 3)).astype(np.uint8), (720, 480), interpolation=cv2.INTER_CUBIC); f = made(d / 'j.mp4', 75, lambda i: cv2.getRectSubPix(big, (320, 180), (360 + s[i, 0], 240 + s[i, 1]))); steady(f, d / 'j2.mp4')
    def sh(p): g = [cv2.cvtColor(i, cv2.COLOR_BGR2GRAY).astype(np.float32) for i in frames(p)]; return np.mean([np.hypot(*cv2.phaseCorrelate(a, b)[0]) for a, b in zip(g, g[1:])])
    a, b = sh(f), sh(d / 'j2.mp4'); assert b < a * .4, (a, b); return f'shake from {a:.1f} to {b:.1f} pixels a picture'
@test
def t_ramp(d):
    f = made(d / 'p.mp4', 75, lambda i: ball(i, 40 + i * 3)); t = ramp(f, d / 'p2.mp4', '1.2-1.8'); x = np.convolve(np.diff(spot(d / 'p2.mp4')), np.ones(3) / 3, 'valid'); s, m = np.nanmin(x), np.nanmax(x); assert .55 < s < .95 and 2.6 < m < 3.4 and np.nanmax(np.abs(np.diff(x))) < 1.2, (s, m); return f'speed goes from {m:.1f} to {s:.2f} pixels a picture and back without a jump'
@test
def t_smooth(d):
    f = made(d / 'm.mp4', 50, lambda i: ball(i, 40 + i * 4)); smooth(f, d / 'm2.mp4', 50); x = np.diff(spot(d / 'm2.mp4')); x = x[2:-3]; assert abs(info(d / 'm2.mp4')['fps'] - 50) < .1 and np.all(np.abs(x - 2) < .7), x; return f'twice as many pictures, each step {x.mean():.2f} of 2.00 pixels'
@test
def t_key(d):
    g = np.zeros((180, 320, 3)) + (0, 255, 0); f = made(d / 'k.mp4', 10, lambda i: ball(i, 160, bg=g, r=40, c=(60, 80, 200))); b = made(d / 'b.mp4', 10, lambda i: np.zeros((180, 320, 3)) + (200, 60, 40)); key(f, b, d / 'k2.mp4'); i = list(frames(d / 'k2.mp4'))[5].astype(int); c, m = i[20, 20], i[90, 160]; assert abs(c - (200, 60, 40)).max() < 14 and abs(m - (60, 80, 200)).max() < 26, (c, m); return f'background replaced, subject colour off by {abs(m - (60, 80, 200)).max()} of 255'
@test
def t_remove(d):
    def dr(i): a = np.zeros((180, 320, 3)) + 120 + np.linspace(0, 40, 320)[None, :, None]; a[40:60, 100:130] = 255; return a
    f = made(d / 'o.mp4', 6, dr); remove(f, d / 'o2.mp4', '97,37,36,26'); i = list(frames(d / 'o2.mp4'))[3][50, 115].mean(); assert abs(i - 134) < 6, i; return f'white mark gone, wall brightness {i:.0f} where 134 is right. Only for plain still walls'
@test
def t_grade(d):
    n = 9; v = np.linspace(0, 1, n); L = [f'LUT_3D_SIZE {n}'] + [f'{min(1, r * 1.1):.5f} {g:.5f} {b * .8:.5f}' for b in v for g in v for r in v]; (d / 'l.cube').write_text('\n'.join(L)); f = made(d / 'g.mp4', 5, lambda i: np.zeros((180, 320, 3)) + 128); grade(f, d / 'g2.mp4', d / 'l.cube'); b, g, r = list(frames(d / 'g2.mp4'))[2][90, 160].astype(int); B, G, Q = list(frames(f))[2][90, 160].astype(int); assert abs(r - Q * 1.1) < 5 and abs(b - B * .8) < 5, (r, g, b); return f'grey {G} becomes {r}, {g}, {b}, planned {Q * 1.1:.0f}, {G}, {B * .8:.0f}'
@test
def t_match(d):
    a = made(d / 'c.mp4', 8, lambda i: BG[30:210, 50:370] * .5); b = made(d / 'e.mp4', 8, lambda i: np.clip(BG[30:210, 50:370] * (1, .9, .75) + 20, 0, 255)); match(a, b, d / 'c2.mp4', 1); m = lambda p: list(frames(p))[4].reshape(-1, 3).mean(0); x, y = np.abs(m(a) - m(b)).mean(), np.abs(m(d / 'c2.mp4') - m(b)).mean(); assert y < x * .2, (x, y); return f'colour difference from {x:.0f} to {y:.1f}'
@test
def t_duck(d):
    v = tone(d / 'v.wav', [(300, 2, 0), (300, 2, .5), (300, 2, 0)]); m = tone(d / 'mu.wav', [(1000, 6, .4)]); duck(v, m, d / 'd.wav'); x = sound(d / 'd.wav'); a, b, c = (band(x[int(s * 16000):int((s + .8) * 16000)], 1000) for s in (.8, 2.9, 5)); assert 8 < a - b < 16 and abs(a - c) < 1.5, (a, b, c); return f'music {a - b:.0f} dB lower under the voice, back after it'
@test
def t_voice(d):
    sr = 48000; t = np.arange(sr * 6) / sr; s = sum(np.sin(2 * np.pi * 140 * k * t) / k for k in range(1, 20)) * .12 * (np.sin(2 * np.pi * .5 * t) > 0); n = R.normal(0, .012, len(t)); import wave; w = wave.open(str(d / 'n.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(s + n, -1, 1) * 32000).astype(np.int16).tobytes()); w.close(); voice(d / 'n.wav', d / 'n2.wav')
    def snr(p): x = sound(p); r = lambda a: 20 * math.log10(np.sqrt((x[int(a * 16000):int((a + .6) * 16000)] ** 2).mean()) + 1e-9); return r(2.2) - r(3.2)
    a, b = snr(d / 'n.wav'), snr(d / 'n2.wav'); l, p = loud(d / 'n2.wav'); assert b > a + 5 and abs(l + 16) < 1.5 and p < -1, (a, b, l, p); return f'voice above noise from {a:.0f} to {b:.0f} dB, {l:.1f} LUFS, peak {p:.1f} dB. A made voice, not a recording'
@test
def t_silence(d):
    f = tone(d / 'q.wav', [(300, 1, .5), (300, 1, 0), (300, 1, .5)]); r = silence(f); assert len(r) == 1 and abs(r[0][0] - 1) < .05 and abs(r[0][1] - 2) < .05, r; return f'gap found from {r[0][0]} to {r[0][1]} s'
@test
def t_fade(d):
    a, b = tone(d / 'x.wav', [(300, 2, .4)]), tone(d / 'y.wav', [(900, 2, .4)]); fade(a, b, d / 'f.wav', 1); x = sound(d / 'f.wav'); r = [np.sqrt((x[int(s * 16000):int(s * 16000) + 1600] ** 2).mean()) for s in (.4, 1.45, 2.4)]; e = 20 * math.log10(max(r) / min(r)); assert abs(len(x) / 16000 - 3) < .05 and e < 1.5, (len(x), e); return f'level changes only {e:.1f} dB over the join'
@test
def t_master(d):
    f = made(d / 'w.mp4', 10, lambda i: ball(i, 100)); o = []
    for k, (e, _) in KIND.items(): master(f, d / f'out-{k}{e}', k); I = info(d / f'out-{k}{e}'); o.append(f"{k} {I['codec']} {I['pix']}")
    try: master(f, f); raise AssertionError('original overwritten')
    except SystemExit: pass
    ff('-f', 'lavfi', '-i', 'color=red@0.5:s=64x64:d=0.2,format=rgba', *KIND['alpha'][1][:-2], d / 'al.mov'); r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(d / 'al.mov'), '-frames:v', '1', '-pix_fmt', 'rgba', '-f', 'rawvideo', '-'], capture_output=True).stdout; assert abs(r[3] - 128) < 4, r[3]; return ', '.join(o) + f', half clear stays {r[3]} of 255'
@test
def t_timeline(d):
    made(d / 'one.mp4', 50, lambda i: ball(i, 100)); (d / 'cuts.json').write_text(json.dumps({'fps': 25, 'clips': [{'file': 'one.mp4', 'in': 0, 'out': 1.2}, {'file': 'one.mp4', 'in': 1, 'out': 2}]})); n = timeline(d / 'cuts.json', d / 'o.edl'); timeline(d / 'cuts.json', d / 'o.fcpxml'); e = (d / 'o.edl').read_text(); import xml.dom.minidom as M; x = M.parse(str(d / 'o.fcpxml')); assert n == 55 and '01:00:01:05 01:00:02:05' in e and len(x.getElementsByTagName('asset-clip')) == 2; return 'EDL times right, FCPXML is valid XML. Not opened in Premiere, Resolve or Final Cut'


if __name__ == '__main__':
    if '--test' in sys.argv:
        want = sys.argv[sys.argv.index('--test') + 1]; bad = 0
        for n in (T if want == 'all' else want.split(',')):
            t = time.time()
            with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
                try: r = 'ok    ' + T[n](pathlib.Path(d))
                except Exception as e: bad += 1; r = f'FAILED {type(e).__name__}: {str(e)[-300:]}'
            print(f'{n:10s} {r}  [{time.time() - t:.1f} s]', flush=True)
        sys.exit(bool(bad))
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('what', choices=['scenes', 'highlights', 'silence', 'reframe', 'steady', 'ramp', 'smooth', 'key', 'remove', 'grade', 'match', 'duck', 'voice', 'fade', 'master', 'timeline']); A.add_argument('files', nargs='+')
    for n, k in (('seconds', float), ('speed', float), ('fps', int)): A.add_argument('--' + n, type=k)
    for n in ('size', 'at', 'box', 'lut'): A.add_argument('--' + n)
    A.add_argument('--for', dest='kind', choices=list(KIND)); A = A.parse_args(); kw = {k: v for k, v in vars(A).items() if v is not None and k not in ('what', 'files')}; r = globals()[A.what](*A.files, **kw)
    if A.what in ('scenes', 'highlights', 'silence'): print(json.dumps(r))
    elif A.files[1:]: print(A.files[-1])
