#!/usr/bin/env node
// White promo films made from screenshots and words. No After Effects and no video editor needed.
//   node white.mjs JOB.json --style keynote [--format 16:9] [--stills 1,4,8] [--out DIR] [--fps 30]
//   Tall films stay clear of the buttons of Reels, Stories and Shorts. --for tiktok, reels, stories, shorts or all picks another area, --for none uses the whole frame.
// Styles: keynote, bento, board, chat, flow, laptop. Any ratio or exact pixels up to 4 to 1.
// Needs Node, FFmpeg, Chrome and playwright (npm i -g playwright). Uses the renderer in ../../video-studio/kit.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), kit = path.join(here, '../../video-studio/kit'), white = path.join(here, '../white');
const args = process.argv.slice(2), opt = (n, d) => { const i = args.indexOf('--' + n); return i < 0 ? d : args[i + 1]; }, die = (m) => { console.error('white: ' + m); process.exit(1); };
const NEED = { keynote: ['parts', 'screens'], bento: ['parts', 'screens', 'number', 'note'], board: ['board', 'note'], chat: ['chat', 'note'], flow: ['prompt'], laptop: ['parts', 'screens'] };
const file = args[0]; if (!file || file.startsWith('--')) die('give a job file'); if (!fs.existsSync(file)) die('cannot find ' + file);
const style = opt('style', 'keynote'), fmt = opt('format', '16:9'), fps = opt('fps', '30'); if (!NEED[style]) die(`no style called ${style}. Use: ${Object.keys(NEED).join(', ')}`);
function size(f) { const few = /^(\d{1,2})x(\d{1,2})$/i.exec(f); if (few) f = few[1] + ':' + few[2]; let m = /^(\d+)x(\d+)$/i.exec(f); let w, h; if (m) [w, h] = [+m[1], +m[2]]; else { m = /^([\d.]+):([\d.]+)$/.exec(f) || die('format looks like 16:9 or 1200x628'); const r = m[1] / m[2]; [w, h] = r >= 1 ? [1080 * r, 1080] : [1080, 1080 / r]; if (w > 2560) [w, h] = [2560, 2560 / r]; } if (w / h > 4 || h / w > 4) die('up to 4 to 1 either way'); return [Math.round(w / 2) * 2, Math.round(h / 2) * 2]; }
const job = JSON.parse(fs.readFileSync(file, 'utf8')), root = path.dirname(path.resolve(file)); for (const k of ['headline', ...NEED[style]]) if (!job[k] || job[k].length === 0) die(`${style} needs "${k}" in the job file`);
const TYPES = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml' }, uri = (f, t) => `data:${t || TYPES[path.extname(f).toLowerCase()] || die('cannot use ' + f)};base64,${fs.readFileSync(f).toString('base64')}`;
function dims(f) { const r = spawnSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f], { encoding: 'utf8' }); if (r.status) die('cannot read ' + f); return r.stdout.trim().split(',').map(Number); }
job.screens = (NEED[style].includes('screens') ? job.screens : []).map((s) => { const f = path.resolve(root, s), [w, h] = dims(f); return { src: uri(f), w, h }; });
job.brand = { name: 'Your product', ink: '#16171D', soft: '#666A78', accent: '#2457E6', ...job.brand }; if (job.brand.logo) job.brand.logo = uri(path.resolve(root, job.brand.logo)); job.size = size(fmt); job.style = style;
// The free part of a tall video: left, top, right, bottom, as shares of the frame. Numbers are in ../../video-studio/references/safe-areas.md.
const FREE = { feeds: [.143, .15, .857, .65], reels: [.065, .14, .935, .65], stories: [.065, .14, .935, .8], shorts: [.143, .15, .857, .65], tiktok: [.111, .125, .722, .656], all: [.111, .15, .722, .65] }, app = opt('for', job.size[0] / job.size[1] < .6 ? 'feeds' : 'none'); if (app !== 'none' && !FREE[app]) die('--for is ' + Object.keys(FREE).join(', ') + ' or none');
if (app !== 'none') { const [l, t, r, b] = FREE[app], [w, h] = job.size; job.box = [l * w, t * h, (r - l) * w, (b - t) * h].map(Math.round); }
const fonts = job.brand.font ? [[path.resolve(root, job.brand.font), '100 900']] : [['Hanken_Grotesk-500.woff2', '100 500'], ['Hanken_Grotesk-600.woff2', '501 900']].map(([f, w]) => [path.join(here, '../../social-design/fonts', f), w]);
const css = fonts.map(([f, w]) => `@font-face{font-family:Studio;font-weight:${w};src:url(${uri(f, 'font/woff2')})}`).join('');
const html = `<!doctype html><meta charset="utf-8"><style>${css}*{margin:0}html,body{background:#fff}#stage{position:absolute;left:0;top:0;width:${job.size[0]}px;height:${job.size[1]}px;overflow:hidden;background:${job.brand.ground || '#FFFFFF'};font-family:Studio,sans-serif;font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}</style><div id="stage"></div><script>${fs.readFileSync(path.join(kit, 'sound.js'), 'utf8')}</script><script>(async()=>{const JOB=${JSON.stringify(job).replace(/</g, '\\u003c')};await Promise.all(['500 20px Studio','600 20px Studio','700 20px Studio'].map(f=>document.fonts.load(f)));
${fs.readFileSync(path.join(white, 'engine.js'), 'utf8')}
${fs.readFileSync(path.join(white, 'films.js'), 'utf8')}
await Promise.all([...document.images].map(i=>i.decode()));window.CANVAS_SIZE={w:JOB.size[0],h:JOB.size[1]};window.DURATION=film.len;window.seek=async t=>film.draw(t);
window.scoreSound=k=>{if(JOB.music!==false)k.music('pulse',0,film.len-.3,{bpm:JOB.bpm||112,gain:.8,chords:[['D4','F#4','A4','C#5'],['B3','D4','F#4','A4'],['G3','B3','D4','F#4'],['A3','C#4','E4','B4']]});cues.sort((a,b)=>a[0]-b[0]).forEach(([t,n,o])=>k.play(n,t,o));};film.draw(0);window.READY=true;})();</script>`;
const out = path.resolve(opt('out', path.join(root, 'exports'))); fs.mkdirSync(out, { recursive: true }); const name = `${style}-${fmt.replace(':', 'x')}`, page = path.join(out, name + '.html'), mp4 = path.join(out, name + '.mp4'); fs.writeFileSync(page, html);
const run = (c, a) => { const r = spawnSync(c, a, { stdio: 'inherit' }); if (r.status) die('stopped at ' + path.basename(a[0] || c)); }, render = path.join(kit, 'render.mjs');
if (opt('stills')) run(process.execPath, [render, page, '--stills', opt('stills'), '--outdir', path.join(out, name + '-stills'), '--for', app]);
else { run(process.execPath, [render, page, mp4, '--fps', fps, '--for', app]); const tmp = mp4 + '.tmp.mp4'; run('ffmpeg', ['-y', '-v', 'error', '-i', mp4, '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp]); fs.renameSync(tmp, mp4); fs.rmSync(mp4.replace('.mp4', '.wav'), { force: true }); console.log(mp4); }
