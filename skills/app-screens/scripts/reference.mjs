#!/usr/bin/env node
/* Collects what an app looks like today, before anyone draws it.

  node reference.mjs "WhatsApp" [--country us] [--out DIR]      the app's current version, date and official store screenshots
  node reference.mjs --id 310633997                             the exact app, by its App Store number
  node reference.mjs --list                                     every app that also has a written design guide

Saves info.json, shot-1.jpg ... and guide.md (when there is one) in DIR (default work/app-reference/<app>).
The pictures belong to the app's owner: look at them, never publish them. Needs Node 18 or newer.
*/
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)), argv = process.argv.slice(2);
const opt = (n, d) => { const i = argv.indexOf('--' + n); return i < 0 ? d : argv[i + 1]; };
const die = m => { console.error('reference: ' + m); process.exit(1); };
const guides = JSON.parse(fs.readFileSync(path.join(here, '../references/apps.json'), 'utf8'));
const slug = s => s.toLowerCase().replace(/&/g, 'and').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
if (argv.includes('--list')) { for (const [k, v] of Object.entries(guides.apps)) console.log(k.padEnd(14), v.join(', ')); process.exit(); }
const name = argv.find((a, i) => !a.startsWith('--') && !(argv[i - 1] || '').startsWith('--')), id = opt('id'), country = opt('country', 'us');
if (!name && !id) die('say which app, for example: node reference.mjs "WhatsApp"');
const get = async (u, kind = 'json') => { const r = await fetch(u, { signal: AbortSignal.timeout(20000) }); if (!r.ok) throw new Error(`${r.status} ${u}`); return kind === 'json' ? r.json() : kind === 'text' ? r.text() : Buffer.from(await r.arrayBuffer()); };
const found = (await get(id ? `https://itunes.apple.com/lookup?id=${id}&country=${country}` : `https://itunes.apple.com/search?term=${encodeURIComponent(name)}&entity=software&limit=6&country=${country}`)).results;
if (!found?.length) die('the App Store does not list this app. Ask the user for screenshots, or open its website with the screen-capture skill.');
const want = slug(name || ''), a = found.find(x => slug(x.trackName) === want) || found.find(x => slug(x.trackName).startsWith(want)) || found[0];
const key = slug(name || a.trackName), out = path.resolve(opt('out', path.join('work/app-reference', key))); fs.mkdirSync(out, { recursive: true });
const shots = (a.screenshotUrls?.length ? a.screenshotUrls : a.ipadScreenshotUrls || []).slice(0, 10).map(u => u.replace(/\/\d+x\d+bb\.\w+$/, '/1290x2796bb.jpg'));
await Promise.all(shots.map(async (u, i) => fs.writeFileSync(path.join(out, `shot-${i + 1}.jpg`), await get(u, 'file'))));
let guide = null; const gkey = { x: 'x-twitter', twitter: 'x-twitter' }[key] || key, cat = Object.keys(guides.apps).find(k => guides.apps[k].includes(gkey));
for (let i = 0; cat && !guide && i < 3; i++) try { const u = `${guides.raw}/${cat}/${gkey}/DESIGN.md`; fs.writeFileSync(path.join(out, 'guide.md'), await get(u, 'text')); guide = u; } catch (e) { if (i === 2) console.error('reference: the written guide could not be read: ' + e.message); }
const info = { app: a.trackName, maker: a.sellerName, version: a.version, updated: a.currentVersionReleaseDate.slice(0, 10), store: a.trackViewUrl.split('?')[0], website: a.sellerUrl || null, read: new Date().toISOString().slice(0, 10), screenshots: shots.length, guide };
fs.writeFileSync(path.join(out, 'info.json'), JSON.stringify(info, null, 1)); console.log(JSON.stringify(info)); console.log(out);
if (found[0] !== a || slug(a.trackName) !== want) console.log('Check this is the right app. Others found: ' + found.filter(x => x !== a).map(x => `${x.trackName} (${x.trackId})`).slice(0, 4).join(', '));
