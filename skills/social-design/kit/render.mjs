#!/usr/bin/env node
// Turn a brief into finished pictures.
//   node render.mjs brief.json out/ [--only thumb,post,poster,carousel]
import { execSync } from 'node:child_process'; import { createRequire } from 'node:module';
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL, fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), [brief, out] = process.argv.slice(2);
if (!brief || !out) { console.error('usage: node render.mjs brief.json out/ [--only thumb,post,poster,carousel]'); process.exit(2); }
const oi = process.argv.indexOf('--only'), only = oi > 0 ? process.argv[oi + 1].split(',') : ['thumb', 'post', 'poster', 'carousel'];
const roots = [process.cwd(), here]; try { const g = execSync('npm root -g', { encoding: 'utf8' }).trim(); roots.push(g, path.join(g, '@playwright', 'cli', 'node_modules')); } catch {}
let pw; for (const n of ['playwright', 'playwright-core']) for (const r of roots) if (!pw) try { pw = createRequire(path.join(r, 'x.js'))(n); } catch {}
if (!pw) { console.error('Playwright not found. Install it:  npm i -g playwright'); process.exit(3); }
const exe = [process.env.CHROME_PATH, '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', 'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find((p) => p && fs.existsSync(p));
const list = [JSON.parse(fs.readFileSync(brief, 'utf8'))].flat(), fonts = path.join(here, '..', 'fonts');
const face = fs.readdirSync(fonts).filter((f) => f.endsWith('.woff2')).map((f) => { const [, fam, w] = f.match(/^(.+)-(\d+)\.woff2$/); return `@font-face{font-family:"${fam.replace(/_/g, ' ')}";font-weight:${w};src:url(${pathToFileURL(path.join(fonts, f))})}`; }).join('');
const br = await pw.chromium.launch({ executablePath: exe, args: ['--no-sandbox', '--force-color-profile=srgb', '--allow-file-access-from-files'] }), pg = await br.newPage();
pg.on('pageerror', (e) => { console.error('[page]', e.message); process.exitCode = 1; });
const shell = path.join(here, 'shell.html'); await pg.goto(pathToFileURL(shell).href);
await pg.addScriptTag({ path: path.join(here, '..', '..', 'video-studio', 'kit', 'fit.js') });
await pg.addStyleTag({ content: face + 'body{margin:0}' });
for (const b of list) {
  if (b.photo) b.photo = pathToFileURL(path.resolve(path.dirname(brief), b.photo)).href;
  const dir = list.length > 1 ? path.join(out, b.id) : out; fs.mkdirSync(dir, { recursive: true });
  for (const k of only) {
    const [w, h] = await pg.evaluate((k) => SIZE[k], k); await pg.setViewportSize({ width: w, height: h });
    const warn = await pg.evaluate(([b, k]) => draw(b, k), [b, k]);
    warn.forEach((x) => console.log(`${b.id || b.name}: ${x}`));
    const bad = await pg.evaluate(([w, h, seams, corner]) => window.FIT(w, h, { seams, corner }), [w, h, k === 'carousel' ? [1080, 2160, 3240] : [], k === 'thumb']); bad.forEach((q) => { process.exitCode = 1; console.log(`FIT ${b.id || b.name} ${k}: ${q.kind}: "${q.what}" at ${q.x},${q.y}`); });
    if (k === 'carousel') for (let i = 0; i < 4; i++) await pg.screenshot({ path: path.join(dir, `carousel-${i + 1}.png`), clip: { x: i * 1080, y: 0, width: 1080, height: 1350 } });
    await pg.screenshot({ path: path.join(dir, k === 'carousel' ? 'carousel-wide.png' : `${k}.png`) });
  }
  console.log('done', b.id || b.name);
}
await br.close();
