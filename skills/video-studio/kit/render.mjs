#!/usr/bin/env node
// Render an assembled explainer HTML to MP4 (frames from headless Chrome + the SOUND score rendered offline).
//
//   node render.mjs explainer.html out.mp4 [--fps 30] [--start 0] [--end DURATION] [--no-audio]
//       Frames are rendered in 5 second parts kept in OUT.parts/. Run the same command again after a stop
//       and finished parts are reused. A changed page or frame rate starts clean. --part 5 sets the part length.
//       Uses the graphics card and draws up to 3 parts at the same time. --workers 1 is gentler on a small PC, --no-gpu uses the processor only.
//   node render.mjs explainer.html --stills 1.2,4.5,9.8 [--outdir stills]      # full-size key frames to check first
//   node render.mjs explainer.html --fit                                      # only look for cut-off or overlapping text
//       Stills and videos run the same check at the end. --no-fit skips it.
//       They are also searched for empty pictures, one flat colour with nothing on it. A video is searched frame by frame,
//       --fit looks ten times a second. --no-blank skips it when an empty moment is wanted.
//       Tall videos are also checked against the parts that Reels, Stories, Shorts and TikTok cover with buttons.
//       --for reels|stories|shorts|tiktok picks one app, --for none turns this part off.
//   node render.mjs explainer.html --motion tracks.json [--fps 60]           # write how every element moves, for film-craft/scripts/check_motion.py
//   node render.mjs storyboard.html --page storyboard.png                      # full-page screenshot of any page
//
// Needs Node, ffmpeg, Chrome/Chromium and playwright (or puppeteer). Fonts come embedded in the HTML,
// so nothing is fetched from the network.
import { spawn, spawnSync, execSync } from 'node:child_process';
import { createRequire } from 'node:module';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import crypto from 'node:crypto';
import { pathToFileURL, fileURLToPath } from 'node:url';

const argv = process.argv.slice(2);
const flag = (n, d) => { const i = argv.indexOf('--' + n); return i < 0 ? d : argv[i + 1]; };
const has = (n) => argv.includes('--' + n);
const VALUED = ['--fps', '--start', '--end', '--stills', '--outdir', '--page', '--part', '--for', '--workers', '--motion'];
const pos = argv.filter((a, i) => !a.startsWith('--') && !(i > 0 && VALUED.includes(argv[i - 1])));
const [htmlPath, outPath] = pos;
if (!htmlPath) { console.error('usage: node render.mjs file.html out.mp4 | --stills t1,t2'); process.exit(2); }
const FPS = +flag('fps', 30);

function loadDriver() {
  const roots = [process.cwd(), path.dirname(fileURLToPath(import.meta.url))];
  try { const g = execSync('npm root -g', { encoding: 'utf8' }).trim(); roots.push(g, path.join(g, '@playwright', 'cli', 'node_modules')); } catch {}
  if (process.env.NODE_PATH) roots.push(...process.env.NODE_PATH.split(path.delimiter));
  for (const name of ['playwright', 'playwright-core', 'puppeteer', 'puppeteer-core']) {
    for (const r of roots) {
      try { const req = createRequire(path.join(r, 'noop.js')); return { name, mod: req(name) }; } catch {}
    }
  }
  console.error('No browser driver found. Install one:  npm i -g playwright   (or puppeteer)');
  process.exit(3);
}
function findChrome() {
  const c = [process.env.CHROME_PATH, '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium',
    '/usr/bin/chromium-browser', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
    process.env.LOCALAPPDATA && path.join(process.env.LOCALAPPDATA, 'Google/Chrome/Application/chrome.exe'),
    'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'];
  return c.find((p) => p && fs.existsSync(p));
}

async function openPage(asPage = false) {
  const { name, mod } = loadDriver();
  const exe = findChrome();
  const args = ['--no-sandbox', '--autoplay-policy=no-user-gesture-required', '--force-color-profile=srgb', '--hide-scrollbars'];
  let browser, page;
  if (name.startsWith('playwright')) {
    browser = await mod.chromium.launch({ executablePath: exe, args: [...args, ...GPU], ignoreDefaultArgs: GPU.length ? ['--disable-gpu', '--enable-unsafe-swiftshader'] : [] });
    page = await browser.newPage({ viewport: asPage ? { width: 1440, height: 900 } : { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  } else {
    browser = await mod.launch({ executablePath: exe, args, headless: 'new' });
    page = await browser.newPage(); await page.setViewport(asPage ? { width: 1440, height: 900 } : { width: 1280, height: 720, deviceScaleFactor: 1 });
  }
  page.on('pageerror', (e) => console.error('[page error]', e.message));
  page.on('console', (m) => { if (m.type() === 'error') console.error('[console]', m.text()); });
  const url = pathToFileURL(path.resolve(htmlPath)).href + (asPage ? '' : '?render=1');
  await page.goto(url);
  await page.waitForFunction(asPage ? 'window.READY === true' : 'window.READY === true && typeof window.seek === "function"', null, { timeout: 120000 });
  if (!asPage) {
    SIZE = await page.evaluate(() => window.CANVAS_SIZE || { w: 1280, h: 720 });
    if (SIZE.w !== 1280 || SIZE.h !== 720) {
      if (name.startsWith('playwright')) await page.setViewportSize({ width: SIZE.w, height: SIZE.h });
      else await page.setViewport({ width: SIZE.w, height: SIZE.h, deviceScaleFactor: 1 });
    }
  }
  return { browser, page };
}

let SIZE = { w: 1280, h: 720 };   // the page's frame size (window.CANVAS_SIZE), read after load
// The graphics card draws large, soft or 3D pages many times faster than the processor. Chrome goes back to the processor when there is none.
const GPU = has('no-gpu') ? [] : { win32: ['--use-angle=d3d11', '--force_high_performance_gpu'], darwin: ['--use-angle=metal'] }[process.platform]?.concat('--enable-gpu', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--force-gpu-mem-available-mb=1600') || [];
const shot = (page) => page.screenshot({ type: 'jpeg', quality: 92, clip: { x: 0, y: 0, width: SIZE.w, height: SIZE.h } });

async function stills() {
  const times = flag('stills').split(',').map(Number);
  const outdir = flag('outdir', 'stills');
  fs.mkdirSync(outdir, { recursive: true });
  const { browser, page } = await openPage(), flat = [];
  for (const t of times) {
    await page.evaluate((tt) => window.seek(tt), t);
    const f = path.join(outdir, `frame_${t.toFixed(2).padStart(6, '0')}.jpg`);
    fs.writeFileSync(f, await shot(page)); console.log(f);
    if (!has('no-blank')) flat.push(flats(['-i', f])[0]);
  }
  if (!has('no-fit')) await fit(page, times);
  if (!has('no-blank')) flat.some(Boolean) ? times.forEach((t, i) => flat[i] && blank([true], () => t)) : blank([]);
  await browser.close();
}

// Looks at a moment twice, a blink apart, and keeps only what stands still. Things on their way in or out are not mistakes.
async function fit(page, times) {
  const tall = SIZE.w / SIZE.h < .6, where = flag('for', tall ? 'all' : 'none'); if (!['none', 'reels', 'stories', 'shorts', 'tiktok', 'feeds', 'all'].includes(where)) { console.error('--for is reels, stories, shorts, tiktok, feeds, all or none'); process.exit(2); }
  await page.addScriptTag({ path: path.join(path.dirname(fileURLToPath(import.meta.url)), 'fit.js') });
  const found = await page.evaluate(([times, s, where]) => { const all = new Map(), ink = window.INK(s.w, s.h, { where }), at = (t) => { ink.start(); window.seek(t); return [...ink.end(), ...window.FIT(s.w, s.h, { where })]; }, key = (q) => q.kind + '|' + q.what; for (const t of times) { const b = new Map(at(t + .12).map((q) => [key(q), q])); for (const q of at(t)) { const p = b.get(key(q)); if (p && Math.abs(p.x - q.x) < 2 && Math.abs(p.y - q.y) < 2) { const k = q.kind + '|' + q.what.slice(0, 12); if (all.has(k)) all.get(k).n++; else all.set(k, { ...q, t, n: 1 }); } } } return [...all.values()]; }, [times, SIZE, where]);
  if (!found.length) console.log(`fit ok: nothing cut off, nothing overlapping${where === 'none' ? '' : `, clear of the app buttons (${where})`}`); else { console.log(`FIT: ${found.length} to fix. Mark a wanted one with data-fit="off"`); found.slice(0, 25).forEach((q) => console.log(`  ${q.t.toFixed(1)} s  ${q.kind}: "${q.what}" at ${q.x},${q.y}`)); }
  return found.length;
}
// Finds empty pictures: one flat colour from edge to edge. The fit check cannot see them, because nothing on screen means nothing to report.
const FLAT = 12, STATS = `scale=320:-2:flags=area,format=yuv444p,signalstats,metadata=mode=print:file=-`;
function flats(input, stdin) {
  const r = spawnSync('ffmpeg', ['-v', 'error', ...input, '-an', '-vf', STATS, '-f', 'null', '-'], { input: stdin, encoding: 'utf8', maxBuffer: 1 << 30 });
  if (r.status !== 0) throw new Error('empty picture check: ' + (r.stderr || r.error));
  return r.stdout.split(/^frame:/m).slice(1).map((f) => { const v = (k) => +new RegExp(`signalstats\\.${k}=([\\d.]+)`).exec(f)[1]; return ['Y', 'U', 'V'].every((c) => v(c + 'MAX') - v(c + 'MIN') <= FLAT); });
}
function blank(flat, time, step) {
  const runs = []; flat.forEach((f, i) => { if (!f) return; const l = runs.at(-1); if (l && l[1] === i - 1) l[1] = i; else runs.push([i, i]); });
  if (!runs.length) console.log('blank ok: no empty picture'); else { console.log(`BLANK: ${runs.length} empty moment${runs.length > 1 ? 's' : ''}. Let the next thing arrive before the last one has left. --no-blank if it is wanted`); runs.slice(0, 25).forEach(([a, b]) => console.log(`  ${time(a).toFixed(2)} s${step ? `  for ${((b - a + 1) * step).toFixed(2)} s` : ''}`)); }
  return runs.length;
}
const moments = (D, step = .5) => Array.from({ length: Math.max(1, Math.floor((D - .2) / step)) }, (_, i) => +(i * step + .3).toFixed(2)).filter((t) => t < D - .12).filter((_, i, a) => a.length < 160 || i % Math.ceil(a.length / 160) === 0);

function wav16(int16, sr) {
  const data = Buffer.from(int16.buffer, int16.byteOffset, int16.byteLength), h = Buffer.alloc(44);
  h.write('RIFF', 0); h.writeUInt32LE(36 + data.length, 4); h.write('WAVE', 8); h.write('fmt ', 12);
  h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(2, 22); h.writeUInt32LE(sr, 24);
  h.writeUInt32LE(sr * 4, 28); h.writeUInt16LE(4, 32); h.writeUInt16LE(16, 34); h.write('data', 36); h.writeUInt32LE(data.length, 40);
  return Buffer.concat([h, data]);
}

const sound = (page, D) => page.evaluate(async (DD) => {
    const r = await SOUND.renderOffline(window.scoreSound, DD, 48000, { voiceover: false });
    const g = r.peak > 0.98 ? 0.98 / r.peak : 1, out = new Int16Array(r.inter.length);
    for (let i = 0; i < out.length; i++) out[i] = Math.max(-1, Math.min(1, r.inter[i] * g)) * 32767;
    const u8 = new Uint8Array(out.buffer); let s = '';
    for (let i = 0; i < u8.length; i += 0x8000) s += String.fromCharCode.apply(null, u8.subarray(i, i + 0x8000));
    return { b64: btoa(s), sr: r.sr, peak: r.peak };
  }, D);

async function video() {
  if (!outPath) { console.error('need an output .mp4 path'); process.exit(2); }
  const { browser, page } = await openPage();
  const D = await page.evaluate(() => window.DURATION);
  const start = +flag('start', 0), end = Math.min(D, +flag('end', D));
  const n = Math.round((end - start) * FPS);
  const tmpV = outPath.replace(/\.mp4$/i, '') + '.video.part.mp4';
  const PART = Math.max(1, Math.round(+flag('part', 5) * FPS));
  const partDir = outPath.replace(/\.mp4$/i, '') + '.parts';
  const media = path.join(path.dirname(path.resolve(htmlPath)), 'media');
  const hash = crypto.createHash('sha1').update(fs.readFileSync(htmlPath)).update(`${FPS}|${start}|${end}|${PART}`);
  if (fs.existsSync(media)) for (const f of fs.readdirSync(media).sort()) { const st = fs.statSync(path.join(media, f)); hash.update(`${f}|${st.size}|${st.mtimeMs}`); }
  const key = hash.digest('hex'), keyFile = path.join(partDir, 'key.txt');
  if (fs.existsSync(partDir) && (!fs.existsSync(keyFile) || fs.readFileSync(keyFile, 'utf8') !== key)) fs.rmSync(partDir, { recursive: true });
  fs.mkdirSync(partDir, { recursive: true }); fs.writeFileSync(keyFile, key);
  const jobs = []; for (let from = 0, k = 0; from < n; from += PART, k++) jobs.push([from, k]);
  const audio = has('no-audio') ? null : await sound(page, D);   // first, because it takes seconds and a wrong sound name stops here
  const t0 = Date.now(), parts = []; let made = 0, next = 0;
  // Several pages draw different parts at the same time. Each one needs memory, so 2 to 4 is plenty.
  const free = Math.floor(os.freemem() / 1.5e9), W = Math.max(1, Math.min(jobs.length, +flag('workers', Math.min(3, free, Math.floor(os.cpus().length / 4)))));
  const work = async (page) => { while (next < jobs.length) {
    const [from, k] = jobs[next++];
    const to = Math.min(n, from + PART), file = path.join(partDir, `part_${String(k).padStart(4, '0')}.mp4`);
    parts[k] = file;
    if (fs.existsSync(file)) continue;
    const tmp = file.replace('.mp4', '.tmp.mp4');
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
      // Without the exact rounding white comes out faintly green and brand colours drift.
      '-vf', 'scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int+full_chroma_inp+bicubic,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
      '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
    const done = new Promise((res) => ff.on('close', res));
    for (let i = from; i < to; i++) {
      await page.evaluate((tt) => window.seek(tt), start + i / FPS);
      const buf = await shot(page); made++;
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
      if (made % 60 === 0) process.stdout.write(`\rframe ${made}/${n}`);
    }
    ff.stdin.end();
    if ((await done) !== 0) { console.error('ffmpeg failed'); process.exit(1); }
    fs.renameSync(tmp, file);
  } };
  await Promise.all([work(page), ...Array.from({ length: W - 1 }, async () => { const o = await openPage(); await work(o.page); await o.browser.close(); })]);
  const list = path.join(partDir, 'list.txt');
  fs.writeFileSync(list, parts.map((f) => `file '${path.basename(f)}'`).join('\n'));
  execSync(`ffmpeg -y -loglevel error -f concat -safe 0 -i "${list}" -c copy -movflags +faststart "${tmpV}"`);
  console.log(`\r${n} frames, ${made} rendered now, ${n - made} reused, ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  if (!has('no-blank')) blank(flats(['-i', tmpV]), (i) => start + i / FPS, 1 / FPS);

  if (has('no-audio')) { if (!has('no-fit')) await fit(page, moments(D)); fs.renameSync(tmpV, outPath); fs.rmSync(partDir, { recursive: true }); await browser.close(); console.log('wrote', outPath); return; }
  const a = audio;
  if (!has('no-fit')) await fit(page, moments(D));
  await browser.close();
  const raw = Buffer.from(a.b64, 'base64');
  const wavPath = outPath.replace(/\.mp4$/i, '') + '.wav';
  fs.writeFileSync(wavPath, wav16(new Int16Array(raw.buffer, raw.byteOffset, raw.byteLength / 2), a.sr));
  console.log(`audio peak ${a.peak.toFixed(3)}${a.peak > 0.98 ? ' (scaled to 0.98)' : ''}`);
  const tmpF = outPath.replace(/\.mp4$/i, '') + '.part.mp4';
  execSync(`ffmpeg -y -loglevel error -i "${tmpV}" -ss ${start} -t ${end - start} -i "${wavPath}" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest "${tmpF}"`);
  fs.renameSync(tmpF, outPath); fs.unlinkSync(tmpV); fs.rmSync(partDir, { recursive: true });
  console.log('wrote', outPath);
}

async function fullPage() {
  const { browser, page } = await openPage(true);
  await page.screenshot({ path: flag('page'), fullPage: true });
  await browser.close(); console.log('wrote', flag('page'));
}

async function onlyFit() {
  const { browser, page } = await openPage(), D = await page.evaluate(() => window.DURATION || 1); let n = await fit(page, moments(D));
  if (!has('no-blank')) { const step = Math.max(.1, D / 400), pics = []; for (let t = 0; t < D; t += step) { await page.evaluate((tt) => window.seek(tt), t); pics.push(await shot(page)); } n += blank(flats(['-f', 'image2pipe', '-c:v', 'mjpeg', '-i', '-'], Buffer.concat(pics)), (i) => i * step, step); }
  await browser.close(); if (n) process.exitCode = 1;
}

async function lines() { const { browser, page } = await openPage(); console.log(JSON.stringify(await page.evaluate(() => window.LINES || []), null, 1)); await browser.close(); }

// How every element moves by itself, without what its parent does. A canvas film can answer window.MOTION(t) = { name: [x, y, size] } instead.
async function motion() {
  const { browser, page } = await openPage(), D = await page.evaluate(() => window.DURATION || 1), n = Math.min(36000, Math.round(D * FPS)), shots = await page.evaluate(() => window.SHOTS || []), tracks = new Map();
  for (let a = 0; a < n; a += 300) {
    const part = await page.evaluate(([a, b, fps]) => { const out = {}, name = (e) => e.dataset.track || e.id || (e.children.length ? '' : e.textContent.trim().slice(0, 24)) || e.className?.toString?.().split(' ')[0] || e.tagName.toLowerCase();
      if (!window.TRACKED) window.TRACKED = [...document.querySelectorAll('body *')].filter((e) => !/^(SCRIPT|STYLE|BR|DEFS|CANVAS)$/.test(e.tagName) && (e instanceof HTMLElement || e.tagName === 'svg')).slice(0, 1500);
      for (let i = a; i < b; i++) { window.seek(i / fps);
        if (window.MOTION) { for (const [k, v] of Object.entries(window.MOTION(i / fps))) (out[k] ||= { id: k, at: [] }).at.push([i, ...v]); continue; }
        window.TRACKED.forEach((e, k) => { if (!e.isConnected || !e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return; const c = getComputedStyle(e), m = new DOMMatrix(c.transform === 'none' ? '' : c.transform), w = e.offsetWidth ?? 0, h = e.offsetHeight ?? 0, s = Math.hypot(m.a, m.b);
          (out[k] ||= { id: name(e), text: !!e.textContent.trim() && !e.querySelector('*'), at: [] }).at.push([i, (e.offsetLeft ?? 0) + w / 2 + m.e, (e.offsetTop ?? 0) + h / 2 + m.f, Math.max(w, h) * s, Math.min(w, h) * s].map((v) => Math.round(v * 100) / 100)); }); }
      return out; }, [a, Math.min(n, a + 300), FPS]);
    for (const [k, v] of Object.entries(part)) { const o = tracks.get(k); if (o) o.at.push(...v.at); else tracks.set(k, v); }
  }
  const moved = [...tracks.values()].filter((t) => t.at.some((p) => Math.hypot(p[1] - t.at[0][1], p[2] - t.at[0][2]) > .5 || Math.abs(p[3] - t.at[0][3]) > .5));
  fs.writeFileSync(flag('motion'), JSON.stringify({ fps: FPS, w: SIZE.w, h: SIZE.h, frames: n, shots, tracks: moved })); console.log(`wrote ${flag('motion')}: ${moved.length} of ${tracks.size} elements move`); await browser.close();
}
(has('motion') ? motion() : has('lines') ? lines() : has('fit') ? onlyFit() : has('page') ? fullPage() : has('stills') ? stills() : video()).catch((e) => { console.error(e); process.exit(1); });
