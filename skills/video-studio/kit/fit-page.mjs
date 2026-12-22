#!/usr/bin/env node
// Checks any finished design page (poster, post, carousel, advert, thumbnail) for cut-off, overlapping or hidden content.
//   node fit-page.mjs design.html 1080x1350                      one picture
//   node fit-page.mjs carousel.html 4320x1350 --slides 4         a carousel laid out side by side
//   node fit-page.mjs story.html 1080x1920 --for stories         reels, stories, shorts, tiktok or all
//   node fit-page.mjs thumb.html 1280x720 --thumb                keeps the bottom right corner free for the time label
// Exit code 1 when something needs fixing. A flat PNG cannot be measured: check the page it came from, then look at the picture.
import { execSync } from 'node:child_process'; import { createRequire } from 'node:module';
import path from 'node:path'; import { pathToFileURL, fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), a = process.argv.slice(2), opt = (n) => { const i = a.indexOf('--' + n); return i < 0 ? null : a[i + 1]; }, m = /^(\d+)x(\d+)$/.exec(a[1] || '');
const where = opt('for') || ''; if (!a[0] || !m || (where && !['reels', 'stories', 'shorts', 'tiktok', 'feeds', 'all'].includes(where))) { console.error('usage: node fit-page.mjs design.html 1080x1350 [--slides 4] [--for reels|stories|shorts|tiktok|all] [--thumb]'); process.exit(2); }
const roots = [process.cwd(), here]; try { const g = execSync('npm root -g', { encoding: 'utf8' }).trim(); roots.push(g, path.join(g, '@playwright', 'cli', 'node_modules')); } catch {}
let pw; for (const n of ['playwright', 'playwright-core']) for (const r of roots) if (!pw) try { pw = createRequire(path.join(r, 'x.js'))(n); } catch {}
if (!pw) { console.error('Playwright not found. Install it:  npm i -g playwright'); process.exit(3); }
const W = +m[1], H = +m[2], n = +(opt('slides') || 1), seams = Array.from({ length: n - 1 }, (_, i) => W / n * (i + 1));
let br; try { br = await pw.chromium.launch({ args: ['--allow-file-access-from-files'] }); } catch { br = await pw.chromium.launch({ channel: 'chrome', args: ['--allow-file-access-from-files'] }); }
const pg = await br.newPage({ viewport: { width: W, height: H } }); await pg.goto(/^https?:/.test(a[0]) ? a[0] : pathToFileURL(path.resolve(a[0])).href, { waitUntil: 'load' }); await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(400);
await pg.addScriptTag({ path: path.join(here, 'fit.js') }); const bad = await pg.evaluate(([w, h, o]) => window.FIT(w, h, o), [W, H, { seams, where, corner: a.includes('--thumb') }]); await br.close();
bad.forEach((q) => console.log(`FIX  ${q.kind}: "${q.what}" at ${q.x},${q.y}`)); console.log(bad.length ? `${bad.length} to fix. Mark a wanted one with data-fit="off"` : 'fit ok'); process.exitCode = bad.length ? 1 : 0;
