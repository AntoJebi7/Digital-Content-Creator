#!/usr/bin/env node
// node check.mjs page.html ... [--stills 0,2,4]
// Loads every page twice and prints: errors, whether both runs are equal, what still moves at the end and how many hits there are.
// Writes <page>.hits.json for hits.py. --stills also saves pictures beside the page.
import { createRequire } from 'node:module'; import { execSync } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const argv = process.argv.slice(2), si = argv.indexOf('--stills'), times = si < 0 ? [] : argv[si + 1].split(','), pages = argv.filter((a, i) => !(si >= 0 && (i === si || i === si + 1)));
const g = execSync('npm root -g', { encoding: 'utf8' }).trim(), need = () => { for (const [d, n] of [['x.js', 'playwright'], ['x.js', 'playwright-core'], ['@playwright/cli/node_modules/x.js', 'playwright-core']]) try { return createRequire(path.join(g, d))(n); } catch {} throw new Error('Run: npm i -g playwright'); }, { chromium } = need();
const exe = [process.env.CHROME_PATH, 'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium'].find((x) => x && fs.existsSync(x)), angle = { win32: ['--use-angle=d3d11', '--force_high_performance_gpu'], darwin: ['--use-angle=metal'] }[process.platform] || [];
const b = await chromium.launch({ executablePath: exe, args: [...angle, '--enable-gpu', '--ignore-gpu-blocklist', '--force-color-profile=srgb'], ignoreDefaultArgs: ['--disable-gpu', '--enable-unsafe-swiftshader'] }); let failed = 0;
for (const f of pages) {
  const sums = []; let info, bad = null, load = 0, frame = 0;
  for (let run = 0; run < 2 && !bad; run++) {
    const p = await b.newPage(); p.on('pageerror', (e) => (bad ||= e.message)); p.on('console', (m) => { if (m.type() === 'error') bad ||= m.text().slice(0, 600); });
    const t0 = Date.now(); await p.goto(pathToFileURL(path.resolve(f)).href); while (!bad && !(await p.evaluate(() => window.READY === true))) { if (Date.now() - t0 > 60000) bad = 'not ready after 60 s'; await p.waitForTimeout(100); }
    if (!bad) { info = await p.evaluate(() => ({ ...window.CHECK, list: window.HITS, size: window.CANVAS_SIZE, seconds: window.DURATION })); sums.push(info.sum); load = Date.now() - t0;
      if (!run) { fs.writeFileSync(f.replace(/\.html$/, '') + '.hits.json', JSON.stringify({ seconds: info.seconds, hits: info.list })); if (times.length) { await p.setViewportSize({ width: info.size.w, height: info.size.h }); const t1 = Date.now(); for (const t of times) { await p.evaluate((x) => window.seek(+x), t); await p.screenshot({ path: `${f.replace(/\.html$/, '')}-${t}.png` }); } frame = Math.round((Date.now() - t1) / times.length); } } }
    await p.close();
  }
  const why = bad ? 'ERROR ' + bad : sums[0] !== sums[1] ? 'two runs differ: something uses Math.random() or the clock' : ''; if (why) failed = 1;
  console.log(`${path.basename(f)}: ${why || 'ok'}${bad ? '' : `${info.last ? ` last thing at ${info.last}` : ''}, run ${sums.join(' = ')}, ${info.hits} hits, fastest thing at the end ${info.rest} m/s${info.rest > .05 ? ' (not at rest: record longer)' : ''}, ready in ${load} ms${frame ? `, ${frame} ms a picture` : ''}`}`);
}
await b.close(); process.exit(failed);
