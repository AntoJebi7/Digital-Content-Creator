#!/usr/bin/env node
// Build a brand pack from a public web address. Needs no account and no paid service.
//   node brand_pull.mjs https://example.com PROJECT_FOLDER [--pages 3]
// Writes  brand/brand.json (colours, font, logo)   brand/pack.json (words, links, where each thing came from)
//         brand/logo.* , brand/candidates/*  brand/sheet.png (one page to approve)   references/site-*.png
import { execSync } from 'node:child_process'; import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const [start, project, ...rest] = process.argv.slice(2);
if (!project || !/^https?:\/\//i.test(start)) { console.error('usage: node brand_pull.mjs https://site PROJECT_FOLDER [--pages 3]'); process.exit(2); }
const pages = +(rest[rest.indexOf('--pages') + 1] || 3) || 3;
function driver() { const roots = [process.cwd(), path.dirname(fileURLToPath(import.meta.url))]; try { const g = execSync('npm root -g', { encoding: 'utf8' }).trim(); roots.push(g, path.join(g, '@playwright', 'cli', 'node_modules')); } catch {} for (const n of ['playwright', 'playwright-core']) for (const r of roots) try { return createRequire(path.join(r, 'x.js'))(n); } catch {} console.error('Playwright not found. Install it:  npm i -g playwright'); process.exit(2); }
const exe = [process.env.CHROME_PATH, '/usr/bin/google-chrome', '/usr/bin/chromium', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', 'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find((p) => p && fs.existsSync(p));

function read() {   // runs in the page
  const hex = (c) => { const m = c.match(/[\d.]+/g); if (!m || (m.length > 3 && +m[3] < .5)) return null; return '#' + m.slice(0, 3).map((v) => Math.round(+v).toString(16).padStart(2, '0')).join('').toUpperCase(); };
  const seen = (e) => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 3 && r.height > 3 && s.visibility !== 'hidden' && s.opacity !== '0' ? r : null; };
  const add = (o, k, w) => { if (k) o[k] = (o[k] || 0) + w; }, back = {}, act = {}, text = {}, heads = {}, body = {};
  for (const e of document.querySelectorAll('body, body *')) {
    const r = seen(e); if (!r || r.top > 6000 || r.bottom <= 0 || r.right <= 0) continue; const s = getComputedStyle(e), bg = hex(s.backgroundColor) || hex((s.backgroundImage.match(/rgba?\([^)]+\)/) || [''])[0]); add(back, bg, r.width * Math.min(r.height, 1200));
    if (e.matches('button, a, [role=button], input[type=submit]') && !/play|close|share|social/i.test(`${e.className} ${e.getAttribute('aria-label') || ''}`) && bg && r.width < 520 && r.height < 110 && r.height > 22) add(act, bg, r.top < 1000 && r.width * r.height > 3000 ? 4 : 1);
    if ([...e.childNodes].some((n) => n.nodeType === 3 && n.nodeValue.trim())) { const n = Math.min(400, e.textContent.trim().length), f = s.fontFamily.split(',')[0].replace(/["']/g, '').trim(); if (/^H[1-3]$/.test(e.tagName)) { add(text, hex(s.color), n * 4); add(heads, f, n); } else { add(text, hex(s.color), n); add(body, f, n); } }
  }
  const logos = [], abs = (u) => { try { return new URL(u, location.href).href; } catch { return null; } }, push = (o) => o && logos.push(o);
  for (const e of document.querySelectorAll('header img, header svg, nav img, nav svg, [class*=logo i] img, [class*=logo i] svg, img[class*=logo i], img[alt*=logo i], img[src*=logo i], a[href="/"] img, a[href="/"] svg')) {
    const r = seen(e); if (!r || r.top > 260 || r.width > 700) continue; const tag = [e, e.parentElement, e.parentElement?.parentElement].map((x) => `${x?.className?.baseVal ?? x?.className ?? ''} ${x?.id || ''} ${x?.getAttribute?.('aria-label') || ''} ${x?.getAttribute?.('alt') || ''}`).join(' ');
    let score = (/logo|brand/i.test(tag) ? 50 : 0) + (e.closest('a')?.pathname === '/' ? 30 : 0) + (r.left < innerWidth / 2 ? 10 : 0) + (r.width >= 40 ? 10 : -20) + (/search|menu|cart|icon-|arrow|close/i.test(tag) ? -60 : 0); if (score < 20) continue;
    if (e.tagName === 'IMG') push({ url: abs(e.currentSrc || e.src), from: 'picture in the page header', score });
    else { const k = e.cloneNode(true), w = [e, ...e.querySelectorAll('*')], v = [k, ...k.querySelectorAll('*')]; w.forEach((n, i) => { const s = getComputedStyle(n); for (const a of ['fill', 'stroke']) if (n.tagName !== 'g' && (n === e ? 0 : 1) && !(n.getAttribute(a) || '').startsWith('url')) v[i].setAttribute(a, s[a]); }); const use = k.querySelector('use'); k.setAttribute('xmlns', 'http://www.w3.org/2000/svg'); if (!k.getAttribute('viewBox')) k.setAttribute('viewBox', `0 0 ${r.width} ${r.height}`); if (!use) push({ svg: k.outerHTML, from: 'drawing in the page header', score: score + 5 }); }
  }
  const ld = [...document.querySelectorAll('script[type="application/ld+json"]')].flatMap((s) => { try { const j = JSON.parse(s.textContent); return j['@graph'] || (Array.isArray(j) ? j : [j]); } catch { return []; } });
  const org = ld.find((o) => /Organization|LocalBusiness|Hotel|Restaurant|Store|Corporation/i.test(String(o?.['@type'])) && o.name) || {}; const lg = org.logo?.url || (typeof org.logo === 'string' ? org.logo : null); if (lg) push({ url: abs(lg), from: 'logo named in the site data', score: 70 });
  const meta = (n) => document.querySelector(`meta[property="${n}"],meta[name="${n}"]`)?.content?.trim() || null;
  for (const l of document.querySelectorAll('link[rel~=icon],link[rel=apple-touch-icon],link[rel=mask-icon]')) push({ url: abs(l.getAttribute('href')), from: 'site icon', score: l.rel.includes('apple') ? 12 : 8 });
  const clean = (s) => s.replace(/\s+/g, ' ').trim(), list = (q, n, lo, hi) => [...new Set([...document.querySelectorAll(q)].filter(seen).map((e) => clean(e.innerText || '')).filter((t) => t.length >= lo && t.length <= hi))].slice(0, n), links = [...document.querySelectorAll('a[href]')].map((a) => a.href);
  return { url: location.href, name: org.name || meta('og:site_name'), title: clean(document.title), description: meta('description') || meta('og:description'), theme: meta('theme-color'), share: abs(meta('og:image') || ''), back, act, text, heads, body, pageBack: hex(getComputedStyle(document.body).backgroundColor) || hex(getComputedStyle(document.documentElement).backgroundColor) || '#FFFFFF', logos,
    headlines: list('h1,h2,h3', 24, 4, 140), copy: list('main p, section p, article p', 20, 30, 320), buttons: list('button, a[class*=btn i], a[class*=button i]', 12, 2, 40),
    pictures: [...new Set([...document.images].filter((i) => i.naturalWidth >= 600 && i.naturalHeight >= 350).map((i) => i.currentSrc))].slice(0, 20), social: [...new Set(links.filter((l) => /(instagram|facebook|linkedin|youtube|tiktok|x|twitter|github)\.com\/[^/?#]+/i.test(l)))].slice(0, 10), contact: [...new Set(links.filter((l) => /^(mailto|tel):/i.test(l)))].slice(0, 6),
    more: [...new Set(links.filter((l) => l.startsWith(location.origin + '/') && !/[#?]|\.(pdf|zip|png|jpe?g)$/i.test(l)))] };
}
const rgb = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255), lum = (h) => { const [r, g, b] = rgb(h).map((v) => (v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4)); return .2126 * r + .7152 * g + .0722 * b; };
const contrast = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + .05) / (y + .05); }, sat = (h) => { const c = rgb(h); return Math.max(...c) - Math.min(...c); };
const merge = (all, k) => Object.entries(all.reduce((o, p) => { for (const [a, b] of Object.entries(p[k])) o[a] = (o[a] || 0) + b; return o; }, {})).sort((a, b) => b[1] - a[1]).map(([v]) => v);

const b = await driver().chromium.launch({ executablePath: exe }), ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 }), page = await ctx.newPage();
const dir = (d) => { const p = path.join(project, d); fs.mkdirSync(p, { recursive: true }); return p; }, brandDir = dir('brand'), refs = dir('references'), cand = dir('brand/candidates');
const shotPage = async (name) => { await page.addStyleTag({ content: '[class*=cookie i],[id*=cookie i],[class*=consent i],[id*=consent i],#onetrust-banner-sdk{display:none!important}' }).catch(() => {}); await page.screenshot({ path: path.join(refs, name) }); };
const go = async (u) => { const r = await page.goto(u, { waitUntil: 'domcontentloaded', timeout: 30000 }); await page.waitForLoadState('networkidle', { timeout: 6000 }).catch(() => {}); if (r && r.status() >= 400) throw new Error(`the site answered ${r.status()}`); return page.evaluate(read); };
const found = [];
try { found.push(await go(start)); } catch (e) { console.error(`Could not read ${start}: ${e.message.split('\n')[0]}\nAsk the person for the logo, colours and words, or use another route in SKILL.md.`); await b.close(); process.exit(1); }
await shotPage('site-01-home.png'); const want = /about|product|feature|service|menu|room|pricing|collection|shop|contact/i;
for (const u of found[0].more.filter((l) => l !== found[0].url && want.test(l)).sort((p, q) => p.length - q.length).slice(0, pages - 1)) try { found.push(await go(u)); await shotPage(`site-${String(found.length).padStart(2, '0')}-${new URL(u).pathname.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '').slice(0, 30)}.png`); } catch {}
// logo files, best first
const got = [], seen = new Set();
for (const l of found[0].logos.concat(found[0].share ? [{ url: found[0].share, from: 'share picture', score: 2 }] : []).sort((x, y) => y.score - x.score)) {
  if (got.length >= 8 || (l.url && seen.has(l.url))) continue; seen.add(l.url); let data, ext = 'svg';
  if (l.svg) data = Buffer.from(l.svg); else if (l.url) try { const r = await ctx.request.get(l.url, { timeout: 15000 }); const t = r.headers()['content-type'] || ''; if (!r.ok() || !/image|svg/i.test(t)) continue; data = await r.body(); ext = /svg/i.test(t) ? 'svg' : /png/i.test(t) ? 'png' : /webp/i.test(t) ? 'webp' : /icon/i.test(t) ? 'ico' : 'jpg'; } catch { continue; } else continue;
  const f = `${String(got.length + 1).padStart(2, '0')}-${l.from.replace(/\W+/g, '-')}.${ext}`; fs.writeFileSync(path.join(cand, f), data); got.push({ file: `brand/candidates/${f}`, from: l.from, url: l.url || start, score: l.score });
}
let logo = ''; const top = got.find((g) => g.score >= 30);
if (top) {   // the best one, on a clear background, large enough for video
  const raw = fs.readFileSync(path.join(project, top.file)), type = { svg: 'image/svg+xml', ico: 'image/x-icon', jpg: 'image/jpeg' }[top.file.split('.').pop()] || 'image/' + top.file.split('.').pop();
  fs.copyFileSync(path.join(project, top.file), path.join(brandDir, 'logo-original.' + top.file.split('.').pop())); const p2 = await ctx.newPage(); await p2.setContent(`<body style="margin:0;background:transparent"><img id="i" style="height:300px;max-width:1300px;object-fit:contain" src="data:${type};base64,${raw.toString('base64')}">`); await p2.waitForTimeout(300);
  const box = await p2.locator('#i').boundingBox(); if (box && box.width > 20) { await p2.locator('#i').screenshot({ path: path.join(brandDir, 'logo.png'), omitBackground: true }); logo = 'logo.png'; }
}
await page.setViewportSize({ width: 390, height: 844 }); await go(start).then(() => shotPage('site-phone.png')).catch(() => {}); const h = found[0];
// the page colour people actually see: the site's own answer, unless the picture of the page says otherwise
const probe = await ctx.newPage(); const seenGround = await probe.evaluate(async ([src, said]) => {
  const im = new Image(); im.src = src; await im.decode(); const c = document.createElement('canvas'); c.width = 240; c.height = 150; const g = c.getContext('2d'); g.imageSmoothingEnabled = false; g.drawImage(im, 0, 0, 240, 150); const d = g.getImageData(0, 0, 240, 150).data, n = {}, want = [1, 3, 5].map((i) => parseInt(said.slice(i, i + 2), 16)); let same = 0;
  for (let i = 0; i < d.length; i += 4) { if (Math.max(...want.map((v, k) => Math.abs(v - d[i + k]))) < 10) same++; const k = '#' + [d[i], d[i + 1], d[i + 2]].map((v) => v.toString(16).padStart(2, '0')).join('').toUpperCase(); n[k] = (n[k] || 0) + 1; }
  return same / (d.length / 4) > .12 ? said : Object.entries(n).sort((a, b) => b[1] - a[1])[0][0];
}, ['data:image/png;base64,' + fs.readFileSync(path.join(refs, 'site-01-home.png')).toString('base64'), h.pageBack]);
const back = merge(found, 'back'), act = merge(found, 'act'), text = merge(found, 'text'), colourful = [...merge([h], 'act'), ...act, ...(h.theme && /^#[0-9a-f]{6}$/i.test(h.theme) ? [h.theme.toUpperCase()] : []), ...back, ...text].filter((c) => sat(c) > .25);
const accent = colourful[0] || act.find((c) => c !== h.pageBack) || text[0] || '#1A1A1A', ground = seenGround, ink = text.find((c) => contrast(c, ground) >= 11) || text.find((c) => contrast(c, ground) >= 7) || (lum(ground) > .3 ? '#141414' : '#FFFFFF');
const host = new URL(h.url).hostname.replace(/^www\./, ''), name = h.name || h.title.split(/\s[|\u2013\u2014:-]\s/).sort((p, q) => p.length - q.length)[0] || host, system = /^(-apple-system|system-ui|BlinkMacSystemFont|ui-sans-serif|sans-serif|serif|inherit)$/i;
const fonts = { headings: merge(found, 'heads').find((f) => !system.test(f)) || null, body: merge(found, 'body').find((f) => !system.test(f)) || null };
fs.writeFileSync(path.join(brandDir, 'brand.json'), JSON.stringify({ name, ground, ink, accent, font: '', font_on_site: fonts, logo, headline: '', ending: name, link: host }, null, 1));
fs.writeFileSync(path.join(brandDir, 'pack.json'), JSON.stringify({ read_on: new Date().toISOString().slice(0, 10), pages: found.map((p) => p.url), name, title: h.title, description: h.description, headlines: [...new Set(found.flatMap((p) => p.headlines))], copy: [...new Set(found.flatMap((p) => p.copy))], buttons: h.buttons, colours: { page: ground, buttons: act.slice(0, 6), backgrounds: back.slice(0, 8), text: text.slice(0, 5) }, logos: got, pictures: [...new Set(found.flatMap((p) => p.pictures))], social: h.social, contact: h.contact }, null, 1));
// one page to look at and approve before anything is made
const esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => `&#${c.charCodeAt(0)};`), pic = (f) => fs.existsSync(f) ? `data:image/png;base64,${fs.readFileSync(f).toString('base64')}` : '', sheet = await ctx.newPage(); await sheet.setViewportSize({ width: 1600, height: 1000 });
const swatch = (c, n) => `<div style="background:${c};color:${lum(c) > .4 ? '#111' : '#fff'};flex:1;padding:18px 20px;display:flex;flex-direction:column;justify-content:flex-end;font-weight:600">${n}<br>${c}</div>`;
await sheet.setContent(`<body style="margin:0;font:22px/1.4 Arial,sans-serif;color:#151515;background:#fff;display:grid;grid-template-columns:760px 1fr;height:1000px"><div style="padding:48px;display:flex;flex-direction:column;gap:26px"><div style="display:flex;gap:16px">${[['#FFFFFF', '#ddd'], ['#141414', '#141414']].map(([g, l]) => `<div style="flex:1;height:200px;background:${g};border:1px solid ${l};display:grid;place-items:center">${logo ? `<img src="${pic(path.join(brandDir, logo))}" style="max-width:250px;max-height:130px">` : '<span style="color:#c00">No logo found</span>'}</div>`).join('')}</div><div style="display:flex;height:170px;border:1px solid #ddd">${swatch(ground, 'Ground')}${swatch(ink, 'Text')}${swatch(accent, 'Accent')}</div><div><b style="font-size:40px;line-height:1.1">${esc(name)}</b><br>${esc((h.description || '').slice(0, 220))}</div><div><b>Fonts on the site</b><br>Headings: ${esc(fonts.headings || 'system font')}<br>Text: ${esc(fonts.body || 'system font')}</div><div><b>Words they use</b><br>${h.headlines.slice(0, 5).map(esc).join('<br>')}</div></div><img src="${pic(path.join(refs, 'site-01-home.png'))}" style="width:100%;height:1000px;object-fit:cover;object-position:0 0"></body>`);
await sheet.screenshot({ path: path.join(brandDir, 'sheet.png') }); await b.close();
console.log(`${name}: ${found.length} pages read\n  colours  ground ${ground}  ink ${ink}  accent ${accent}  (contrast ${contrast(ink, ground).toFixed(1)})\n  logo     ${logo ? `brand/${logo} (${top.from})` : 'NOT FOUND. Ask the person for it'}\n  check    open brand/sheet.png and compare it with the site before you use anything`);
