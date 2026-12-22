// Shared by the three tools here.
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'; import { execSync } from 'node:child_process'; import { pathToFileURL } from 'node:url';
export const args = process.argv.slice(2), opt = (n, d) => { const i = args.indexOf('--' + n); return i < 0 ? d : args[i + 1]; }, all = (n) => args.flatMap((a, i) => a === '--' + n ? [args[i + 1]] : []), die = (m) => { console.error(path.basename(process.argv[1], '.mjs') + ': ' + m); process.exit(1); };
export async function open() {
  let C; const given = process.env.PLAYWRIGHT_MODULE; if (given) C = (await import(pathToFileURL(given).href)).chromium;
  else { const g = execSync('npm root -g').toString().trim(); for (const d of [path.join(process.cwd(), 'node_modules/playwright'), path.join(g, 'playwright'), path.join(g, '@playwright/cli/node_modules/playwright')]) if (fs.existsSync(d)) { C = createRequire(path.join(d, 'package.json'))(d).chromium; break; } }
  if (!C) die('playwright is missing. Run: npm i -g playwright'); try { return await C.launch(); } catch { return C.launch({ channel: 'chrome' }); }
}
export const picture = (f) => { if (!f || !fs.existsSync(f)) die('cannot find the picture ' + (f || '')); const t = { '.png': 'png', '.jpg': 'jpeg', '.jpeg': 'jpeg', '.webp': 'webp' }[path.extname(f).toLowerCase()]; if (!t) die('use a png, jpg or webp'); return `data:image/${t};base64,${fs.readFileSync(f).toString('base64')}`; };
// How many picture pixels make one screen point. A guess from the size, so --scale can correct it.
export const guess = (w, h) => w >= h ? (w >= 2000 ? 2 : 1) : w >= 1000 ? 3 : w > 640 ? 2 : 1;
