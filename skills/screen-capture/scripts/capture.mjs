#!/usr/bin/env node
// Take screenshots and screen recordings for a product demo.
//
//   node capture.mjs login  <url> --profile NAME           a visible browser opens, the person signs in and closes it
//   node capture.mjs run    <plan.json> <project folder>   follow the plan: click, type, scroll, screenshot, record
//   node capture.mjs windows                               list open desktop windows (Windows only)
//   node capture.mjs window <project folder> --title "WhatsApp" [--seconds 20] [--shot] [--name chat]
//
// Recordings go to raw/recordings/NN-name.mp4 with NN-name.events.json beside them (pointer, clicks, captions),
// so polish.py can draw the pointer and move the camera. Screenshots go to raw/screenshots/NN-name.png.
import { spawn, spawnSync, execSync } from 'node:child_process'; import { createRequire } from 'node:module';
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { pathToFileURL, fileURLToPath } from 'node:url';

const [cmd, ...rest] = process.argv.slice(2), opt = (k, d) => { const i = rest.indexOf('--' + k); return i < 0 ? d : rest[i + 1]; };
const die = (m) => { console.error(m); process.exit(2); };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const PROFILES = path.join(os.homedir(), '.product-demo-profiles');     // sign-ins stay here, never in the project

function driver() {
  const roots = [process.cwd(), path.dirname(fileURLToPath(import.meta.url))];
  try { const g = execSync('npm root -g', { encoding: 'utf8' }).trim(); roots.push(g, path.join(g, '@playwright', 'cli', 'node_modules')); } catch {}
  for (const n of ['playwright', 'playwright-core']) for (const r of roots) try { return createRequire(path.join(r, 'x.js'))(n); } catch {}
  die('Playwright not found. Install it:  npm i -g playwright');
}
const chrome = () => [process.env.CHROME_PATH, '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find((p) => p && fs.existsSync(p));
const slug = (s) => String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'screen';
function nextFile(dir, name, ext) {
  fs.mkdirSync(dir, { recursive: true });
  const n = Math.max(0, ...fs.readdirSync(dir).map((f) => parseInt(f, 10) || 0)) + 1;
  return path.join(dir, `${String(n).padStart(2, '0')}-${slug(name)}.${ext}`);
}
function ff(args) { const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', ...args], { encoding: 'utf8' }); if (r.status) die('ffmpeg: ' + r.stderr); }

// ---------- browser ----------
async function open(plan, visible) {
  const [width, height] = plan.viewport || [1280, 720], scale = plan.scale || 2;
  const o = { executablePath: chrome(), headless: !visible, viewport: { width, height }, deviceScaleFactor: scale, args: [`--force-device-scale-factor=${scale}`, '--force-color-profile=srgb', '--hide-scrollbars', '--no-first-run'] };
  const pw = driver().chromium;
  if (plan.profile) return pw.launchPersistentContext(path.join(PROFILES, slug(plan.profile)), o);
  const { executablePath, headless, args, ...page } = o, b = await pw.launch({ executablePath, headless, args }), c = await b.newContext(page);
  const close = c.close.bind(c); c.close = async () => { await close(); await b.close(); }; return c;
}

// Runs inside the page before anything is shown: hides private data, and keeps hiding it as the page changes.
function privacy({ hide = [], names = {}, mask = [] }) {
  const rules = []; if (mask.includes('phone')) rules.push([/\+?\d[\d\s().-]{7,}\d/g, (m) => m.replace(/\d/g, 'x')]);
  if (mask.includes('email')) rules.push([/[\w.+-]+@[\w-]+\.[\w.]+/g, 'name@example.com']);
  if (mask.includes('numbers')) rules.push([/\d/g, 'x']);
  const all = Object.keys(names).sort((a, b) => b.length - a.length);
  const fix = (s) => { let o = s; for (const n of all) o = o.split(n).join(names[n]); for (const [r, w] of rules) o = o.replace(r, w); return o; };
  const walk = (root) => {
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n;
    while ((n = w.nextNode())) { if (/^(SCRIPT|STYLE)$/.test(n.parentNode?.nodeName)) continue; const f = fix(n.nodeValue); if (f !== n.nodeValue) n.nodeValue = f; }
    root.querySelectorAll?.('[title],[aria-label],[placeholder],[alt]').forEach((e) => ['title', 'aria-label', 'placeholder', 'alt'].forEach((a) => { const v = e.getAttribute(a); if (v && fix(v) !== v) e.setAttribute(a, fix(v)); }));
  };
  const go = () => {
    if (hide.length) { const s = document.createElement('style'); s.textContent = hide.map((h) => `${h}{filter:blur(12px)!important}`).join(''); document.documentElement.append(s); }
    if (!all.length && !rules.length) return;
    walk(document.documentElement); new MutationObserver((l) => l.forEach((m) => { if (m.type === 'characterData') { const f = fix(m.target.nodeValue); if (f !== m.target.nodeValue) m.target.nodeValue = f; } else m.addedNodes.forEach((n) => (n.nodeType === 3 ? walk(n.parentNode) : n.nodeType === 1 && walk(n))); })).observe(document.documentElement, { childList: true, subtree: true, characterData: true });
  };
  document.documentElement ? go() : document.addEventListener('readystatechange', go, { once: true });
}

async function run(planFile, project) {
  const plan = JSON.parse(fs.readFileSync(planFile, 'utf8')), here = path.dirname(path.resolve(planFile));
  const url = /^[a-z]+:\/\//i.test(plan.url) ? plan.url : pathToFileURL(path.resolve(here, plan.url)).href;
  const chat = /(^|\.)(whatsapp|telegram|instagram|messenger|facebook|slack)\./i.test(new URL(url).hostname);
  const ctx = await open(plan, plan.visible), page = ctx.pages()[0] || await ctx.newPage();
  await ctx.addInitScript(privacy, { hide: plan.hide, names: plan.names, mask: plan.mask });
  // Look, never change: unless the plan says "allowSaving", requests that could save or send something are stopped.
  const stopped = [];
  if (!plan.allowSaving && !url.startsWith('file:') && !chat) await ctx.route('**/*', (r) => (/^(POST|PUT|PATCH|DELETE)$/.test(r.request().method()) && !(plan.allow || []).some((a) => r.request().url().includes(a)) ? (stopped.push(r.request().method() + ' ' + r.request().url().split('?')[0]), r.abort()) : r.continue()));
  await page.goto(url, { waitUntil: 'load' }); if (plan.ready) await page.locator(plan.ready).first().waitFor({ timeout: 60000 });
  await page.evaluate(() => document.fonts?.ready); await sleep(plan.settle ?? 800);

  const [W, H] = plan.viewport || [1280, 720], recording = plan.record !== false, events = [], frames = [], tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'demo-'));
  let cdp, pos = [W * .5, H * .62], t0;
  const now = () => (Date.now() - t0) / 1000;
  if (recording) {
    cdp = await ctx.newCDPSession(page);
    cdp.on('Page.screencastFrame', (f) => { const p = path.join(tmp, `${String(frames.length).padStart(6, '0')}.jpg`); frames.push([f.metadata.timestamp * 1000, p]); fs.writeFileSync(p, Buffer.from(f.data, 'base64')); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
    await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 95, maxWidth: W * (plan.scale || 2), maxHeight: H * (plan.scale || 2), everyNthFrame: 1 });
    await page.evaluate(() => { const d = document.createElement('i'); d.style.cssText = 'position:fixed;left:0;top:0;width:1px;height:1px;opacity:.01'; document.documentElement.append(d); requestAnimationFrame(() => d.remove()); });
  }
  t0 = Date.now(); await page.mouse.move(...pos); await sleep(700);
  const glide = async (x, y) => {
    const a = pos, dist = Math.hypot(x - a[0], y - a[1]), dur = Math.min(900, 320 + dist * .55), s = Date.now(), from = now();
    for (let k = 0; k < 1;) { k = Math.min(1, (Date.now() - s) / dur); const e = k < .5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2; await page.mouse.move(a[0] + (x - a[0]) * e, a[1] + (y - a[1]) * e); await sleep(8); }
    pos = [x, y]; return { from, to: now(), a, b: [x, y] };
  };
  for (const s of plan.steps) {
    const ev = { do: s.do, say: s.say, zoom: s.zoom, start: now() };
    try {
      if (s.on) {
        const el = page.locator(s.on).first(); await el.waitFor({ timeout: 15000 }); await el.scrollIntoViewIfNeeded(); await sleep(120);
        const b = await el.boundingBox(); ev.box = [b.x, b.y, b.width, b.height];
        const aim = s.do === 'type' ? [b.x + Math.min(40, b.width / 2), b.y + b.height / 2] : [b.x + b.width * .55, b.y + b.height * .58];
        if (s.focus) { const f = await page.locator(s.focus).first().boundingBox(); ev.box = [f.x, f.y, f.width, f.height]; }
        if (['click', 'type', 'point'].includes(s.do)) ev.move = await glide(...aim);
      }
      if (s.do === 'click' || s.do === 'type') {
        if (chat && !plan.allowSending && /send|enviar/i.test(await page.locator(s.on).first().evaluate((e) => `${e.getAttribute('aria-label') || ''} ${e.dataset.icon || ''} ${e.textContent || ''}`).catch(() => ''))) throw new Error('this step would send a message. Only the person can allow that ("allowSending")');
        ev.click = now(); await page.mouse.down(); await sleep(70); await page.mouse.up();
      }
      if (s.do === 'type') { await sleep(180); ev.keys = []; for (const ch of s.text) { if (ch === '\n' && chat && !plan.allowSending) throw new Error('Enter would send a message. Only the person can allow that ("allowSending")'); ev.keys.push(now()); await page.keyboard.type(ch); await sleep(45 + ((ch.charCodeAt(0) * 37) % 55) + (ch === ' ' ? 40 : 0)); } }
      if (s.do === 'key') { if (/enter/i.test(s.key) && chat && !plan.allowSending) throw new Error('Enter would send a message'); await page.keyboard.press(s.key); }
      if (s.do === 'scroll') { const n = 40; for (let i = 0; i < n; i++) { await page.mouse.wheel(0, (s.by * (Math.cos(Math.PI * i / n) - Math.cos(Math.PI * (i + 1) / n))) / 2); await sleep(18); } }
      if (s.do === 'goto') await page.goto(s.url, { waitUntil: 'load' });
      if (s.wait) await page.locator(s.wait).first().waitFor({ timeout: 30000 });
      if (s.do === 'shot') { await sleep(250); const f = nextFile(path.join(project, 'raw', 'screenshots'), s.name || plan.name, 'png'); await page.screenshot({ path: f });
        if (s.parts) {   // where each named piece sits, so the screenshot can be explained later
          const q = plan.scale || 2, parts = [];
          for (const p of s.parts) { const b = await page.locator(p.on).first().boundingBox(); parts.push({ title: p.title, text: p.text || '', box: [b.x, b.y, b.width, b.height].map((v) => Math.round(v * q)) }); }
          fs.writeFileSync(f.replace(/\.png$/, '.parts.json'), JSON.stringify(parts, null, 1));
        } console.log('screenshot', f); }
    } catch (e) { console.error(`STOPPED at step ${plan.steps.indexOf(s) + 1} (${s.do} ${s.on || ''}): ${e.message.split('\n')[0]}`); process.exitCode = 1; break; }
    const read = s.say ? Math.max(1300, s.say.split(/\s+/).length * 330) : 450;
    await sleep(s.hold ?? (s.do === 'shot' ? 0 : read)); ev.end = now(); events.push(ev);
  }
  await sleep(500); const end = Date.now();
  if (recording) {
    await cdp.send('Page.stopScreencast'); const list = [];
    frames.forEach(([t, p], i) => { const from = i ? t : Math.min(t, t0), to = i + 1 < frames.length ? frames[i + 1][0] : end; if (to > t0) list.push(`file '${p.replace(/\\/g, '/')}'\nduration ${Math.max(.001, (to - Math.max(from, t0)) / 1000)}`); });
    if (frames.length) list.push(`file '${frames.at(-1)[1].replace(/\\/g, '/')}'`);
    fs.writeFileSync(path.join(tmp, 'list.txt'), list.join('\n'));
    const out = nextFile(path.join(project, 'raw', 'recordings'), plan.name || 'screen', 'mp4');
    ff(['-f', 'concat', '-safe', '0', '-i', path.join(tmp, 'list.txt'), '-vf', 'fps=60,scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', out]);
    fs.writeFileSync(out.replace(/\.mp4$/, '.events.json'), JSON.stringify({ name: plan.name, viewport: [W, H], length: (end - t0) / 1000, frames: frames.length, events }, null, 1));
    console.log('recording', out, `${((end - t0) / 1000).toFixed(1)} s, ${frames.length} new pictures`);
  }
  if (stopped.length) console.log(`blocked ${stopped.length} requests that could save or send:`, [...new Set(stopped)].slice(0, 6).join('  '));
  await ctx.close(); fs.rmSync(tmp, { recursive: true, force: true });
}

// ---------- desktop windows (Windows) ----------
const PS = `Add-Type @'
using System; using System.Text; using System.Runtime.InteropServices; using System.Collections.Generic;
public class W { public delegate bool P(IntPtr h, IntPtr l);
[DllImport("user32.dll")] public static extern bool EnumWindows(P p, IntPtr l); [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h); [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
[DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n); [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
[DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr h, int a, out R r, int s); [StructLayout(LayoutKind.Sequential)] public struct R { public int L,T,Rt,B; }
public static List<string> All(){ var o=new List<string>(); EnumWindows((h,l)=>{ if(IsWindowVisible(h)&&!IsIconic(h)){ var s=new StringBuilder(300); GetWindowText(h,s,300); R r; DwmGetWindowAttribute(h,9,out r,16); if(s.Length>0&&r.Rt-r.L>200&&r.B-r.T>150) o.Add(h+"|"+r.L+"|"+r.T+"|"+(r.Rt-r.L)+"|"+(r.B-r.T)+"|"+s); } return true; },IntPtr.Zero); return o; } }
'@
[void][W]::SetProcessDPIAware(); [Console]::OutputEncoding=[Text.Encoding]::UTF8; `;
const ps = (s) => { const r = spawnSync('powershell', ['-NoProfile', '-Command', PS + s], { encoding: 'utf8' }); if (r.status) die(r.stderr); return r.stdout; };
function windows() {
  if (process.platform !== 'win32') die('Desktop windows can be recorded on Windows only. Use "run" for web pages.');
  return ps('[W]::All()').trim().split(/\r?\n/).filter(Boolean).map((l) => { const [h, x, y, w, k, ...t] = l.split('|'); return { h, x: +x, y: +y, w: +w, k: +k, title: t.join('|') }; });
}
async function desktop(project) {
  const want = opt('title'); if (!want) die('--title is needed. See the list with: node capture.mjs windows');
  const hit = windows().filter((w) => w.title.toLowerCase().includes(want.toLowerCase()));
  if (hit.length !== 1) die(hit.length ? 'More than one window matches:\n' + hit.map((w) => '  ' + w.title).join('\n') : `No open window has "${want}" in its title. Open it first.`);
  // Films the window itself, not the screen, so nothing that lies on top of it or behind it can ever be recorded.
  if (!spawnSync('ffmpeg', ['-hide_banner', '-filters'], { encoding: 'utf8' }).stdout.includes('gfxcapture')) die('This FFmpeg cannot film a single window. Install FFmpeg 8.1 or newer (full build).');
  const w = hit[0], shot = rest.includes('--shot'), out = nextFile(path.join(project, 'raw', shot ? 'screenshots' : 'recordings'), opt('name', w.title), shot ? 'png' : 'mp4');
  const grab = ['-f', 'lavfi', '-i', `gfxcapture=hwnd=${w.h}:max_framerate=30:width=-2:height=-2:capture_cursor=${shot ? 0 : 1},hwdownload,format=bgra,fps=30`];
  ff(shot ? [...grab, '-vf', 'format=rgb24', '-frames:v', '1', out] : [...grab, '-t', opt('seconds', '15'), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', out]);
  console.log(shot ? 'screenshot' : 'recording', out);
}

if (cmd === 'login') { const c = await open({ profile: opt('profile') || die('--profile NAME is needed'), scale: 1 }, true); const p = c.pages()[0] || await c.newPage(); await p.goto(rest[0]); console.log('Sign in in the window that opened, then close it.'); await new Promise((r) => c.on('close', r)); }
else if (cmd === 'run') { if (!rest[1]) die('usage: capture.mjs run plan.json project-folder'); await run(rest[0], rest[1]); }
else if (cmd === 'windows') windows().forEach((w) => console.log(`${w.w}x${w.k}  ${w.title}`));
else if (cmd === 'window') await desktop(rest[0]);
else die('usage: capture.mjs login|run|windows|window   (see the top of this file)');
