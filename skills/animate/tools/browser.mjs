// Finds a browser driver and a browser, wherever they are installed. Added by Digital Content Creator.
// Driver: playwright or playwright-core in this project, NODE_PATH, the global npm folder, or inside @playwright/cli.
// Browser: the driver's own Chromium first, then CHROME_PATH, then an installed Chrome, Chromium or Edge.
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

function driver() {
  const roots = [process.cwd(), path.dirname(fileURLToPath(import.meta.url)), ...(process.env.NODE_PATH || '').split(path.delimiter).filter(Boolean)];
  try { const g = execSync('npm root -g', { encoding: 'utf8' }).trim(); roots.push(g, path.join(g, '@playwright', 'cli', 'node_modules')); } catch {}
  for (const name of ['playwright', 'playwright-core']) for (const r of roots) {
    const req = createRequire(path.join(r, 'noop.js'));
    try { return req(name); } catch {}
    try { return req(path.join(r, name)); } catch {}
  }
  console.error('Playwright was not found. Install it: npm i -g playwright && npx playwright install chromium');
  process.exit(3);
}

const local = process.env.LOCALAPPDATA && path.join(process.env.LOCALAPPDATA, 'Google/Chrome/Application/chrome.exe');
const BROWSERS = [process.env.CHROME_PATH, '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', local, 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'];
const real = driver().chromium;

export const chromium = {
  async launch(opts = {}) {
    try { return await real.launch(opts); } catch (e) {
      const exe = BROWSERS.find((p) => p && fs.existsSync(p));
      if (!exe) throw e;
      return real.launch({ ...opts, executablePath: exe, args: ['--no-sandbox', ...(opts.args || [])] });
    }
  },
};
