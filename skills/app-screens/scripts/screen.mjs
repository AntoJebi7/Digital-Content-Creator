#!/usr/bin/env node
// Draws a phone app screen in motion from a small job file.
//   node screen.mjs JOB.json [--format 16:9] [--stills 1,3] [--out DIR] [--fps 30] [--dark] [--bare]
// --bare gives only the screen, 393 by 852 in shape, to place in another film. Any ratio or exact pixels up to 4 to 1.
// Needs Node, FFmpeg, Chrome and playwright (npm i -g playwright).
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { checkWhatsApp } from './whatsapp-limits.mjs';
const here = path.dirname(fileURLToPath(import.meta.url)), kit = path.join(here, '../../video-studio/kit'), own = path.join(here, '../kit'), white = path.join(here, '../../promo-video/white');
const DESK = ['browser', 'slack-desktop'];
const args = process.argv.slice(2), opt = (n, d) => { const i = args.indexOf('--' + n); return i < 0 ? d : args[i + 1]; }, die = (m) => { console.error('screen: ' + m); process.exit(1); };
const chat = ['name', 'messages'], NEED = { whatsapp: chat, telegram: chat, 'instagram-dm': chat, messenger: chat, instagram: ['user', 'caption'], gmail: ['name', 'subject', 'text', 'replies'], chatgpt: ['question', 'answer'], 'google-maps': ['place'], uber: ['rides'], spotify: ['title', 'about', 'songs'], linkedin: ['name', 'role', 'text'], x: ['name', 'handle', 'text'], slack: ['channel', 'messages'], tiktok: ['user', 'caption'], youtube: ['title', 'channel'], 'microsoft-teams': ['chats', 'arrives'], airbnb: ['places'], 'google-calendar': ['event'], threads: ['user', 'text', 'poll'], browser: ['address'], 'slack-desktop': ['workspace', 'channel', 'messages'] };
const file = args[0]; if (!file || file.startsWith('--')) die('give a job file. Apps: ' + Object.keys(NEED).join(', ')); if (!fs.existsSync(file)) die('cannot find ' + file);
const job = JSON.parse(fs.readFileSync(file, 'utf8')), root = path.dirname(path.resolve(file)); if (!NEED[job.app]) die(`no app called ${job.app}. Use: ${Object.keys(NEED).join(', ')}`); for (const k of NEED[job.app]) if (!job.content?.[k] || job.content[k].length === 0) die(`${job.app} needs "${k}" in content`);
if (job.app === 'whatsapp') { const bad = checkWhatsApp(job.content.messages); if (bad.length) die('WhatsApp would not allow this message:\n  ' + bad.join('\n  ')); }
if (args.includes('--dark')) job.dark = true; if (args.includes('--bare')) job.bare = true; if (args.includes('--camera')) job.camera ??= 'auto'; const fmt = opt('format', job.bare ? (DESK.includes(job.app) ? '2560x1600' : '786x1704') : '16:9');
function size(f) { let m = /^(\d+)x(\d+)$/i.exec(f), w, h; if (m) [w, h] = [+m[1], +m[2]]; else { m = /^([\d.]+):([\d.]+)$/.exec(f) || die('format looks like 16:9 or 1200x628'); const r = m[1] / m[2]; [w, h] = r >= 1 ? [1080 * r, 1080] : [1080, 1080 / r]; if (w > 2560) [w, h] = [2560, 2560 / r]; } if (w / h > 4 || h / w > 4) die('up to 4 to 1 either way'); return [Math.round(w / 2) * 2, Math.round(h / 2) * 2]; }
const TYPES = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml' }, uri = (f, t) => `data:${t || TYPES[path.extname(f).toLowerCase()] || die('cannot use ' + f)};base64,${fs.readFileSync(f).toString('base64')}`;
job.brand = { name: 'Your product', ink: '#16171D', soft: '#666A78', accent: '#2457E6', ...job.brand }; if (job.brand.logo) job.brand.logo = uri(path.resolve(root, job.brand.logo)); for (const [k, f] of Object.entries(job.content.photos || {})) job.content.photos[k] = uri(path.resolve(root, f)); job.size = size(fmt);
const social = path.join(here, '../../social-design/fonts'), inter = path.join(kit, 'fonts/inter'), faces = [['Studio', 'Hanken_Grotesk-500.woff2', '100 500', social], ['Studio', 'Hanken_Grotesk-600.woff2', '501 900', social], ['Mark', 'Rethink_Sans-800.woff2', '100 900', social], ...[400, 500, 600, 700].flatMap((w) => [['Phone', `inter-latin-${w}-normal.woff2`, w, inter]])];
const css = faces.map(([n, f, w, d]) => `@font-face{font-family:${n};font-weight:${w};src:url(${uri(path.join(d, f), 'font/woff2')})}`).join(''), js = (f) => fs.readFileSync(f, 'utf8');
const html = `<!doctype html><meta charset="utf-8"><style>${css}*{margin:0}html,body{background:#fff}i{font-style:normal}#stage{position:absolute;left:0;top:0;width:${job.size[0]}px;height:${job.size[1]}px;overflow:hidden;background:${job.brand.ground || '#FFFFFF'};font-family:Studio,sans-serif;-webkit-font-smoothing:antialiased}</style><div id="stage"></div><script>${js(path.join(kit, 'sound.js'))}</script><script>(async()=>{const JOB=${JSON.stringify(job).replace(/</g, '\\u003c')};await Promise.all(['500 20px Studio','600 20px Studio','600 20px Mark','400 20px Phone','500 20px Phone','600 20px Phone','700 20px Phone'].map(f=>document.fonts.load(f)));
${js(path.join(white, 'engine.js'))}
${['icons.js', 'base.js', 'camera.js', 'chats.js', 'apps.js', 'more.js', 'business-chat.js'].map((f) => js(path.join(own, f))).join('\n')}
const f0=film(APPS[JOB.app]());await Promise.all([...document.images].map(i=>i.decode()));window.CANVAS_SIZE={w:W,h:H};window.DURATION=f0.len;window.seek=async t=>f0.draw(t);
window.scoreSound=k=>{if(JOB.music)k.music('pulse',0,f0.len-.3,{bpm:104,gain:.5});cues.sort((a,b)=>a[0]-b[0]).forEach(([t,n,o])=>k.play(n,Math.max(0,t),o));};f0.draw(0);window.READY=true;})();</script>`;
const out = path.resolve(opt('out', path.join(root, 'exports'))); fs.mkdirSync(out, { recursive: true }); const name = `${path.basename(file, '.json')}-${fmt.replace(':', 'x')}${job.dark ? '-dark' : ''}`, page = path.join(out, name + '.html'), mp4 = path.join(out, name + '.mp4'); fs.writeFileSync(page, html);
const run = (c, a) => { const r = spawnSync(c, a, { stdio: 'inherit' }); if (r.status) die('stopped at ' + path.basename(a[0] || c)); }, render = path.join(kit, 'render.mjs');
if (opt('stills')) run(process.execPath, [render, page, '--stills', opt('stills'), '--outdir', path.join(out, name + '-stills')]);
else { run(process.execPath, [render, page, mp4, '--fps', opt('fps', '30')]); const tmp = mp4 + '.tmp.mp4'; run('ffmpeg', ['-y', '-v', 'error', '-i', mp4, '-c:v', 'copy', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp]); fs.renameSync(tmp, mp4); fs.rmSync(mp4.replace('.mp4', '.wav'), { force: true }); console.log(mp4); }
