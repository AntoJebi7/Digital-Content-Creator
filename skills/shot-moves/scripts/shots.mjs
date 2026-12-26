#!/usr/bin/env node
// Camera, type and transition moves from a list of shots.
//   node shots.mjs JOB.json [--format 16:9] [--stills 1,4,8] [--out DIR] [--fps 30]     # every shot in "shots", one after the other
//   node shots.mjs JOB.json --move crash-zoom                                           # one move, with its settings from the job
//   node shots.mjs --list                                                               # names and what they do
// Needs Node, FFmpeg, Chrome and playwright (npm i -g playwright). Uses the renderer in ../../video-studio/kit.
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url)), kit = path.join(here, '../../video-studio/kit'), engine = path.join(here, '../../promo-video/white/engine.js'), code = ['moves.js', 'edits.js'].map((f) => fs.readFileSync(path.join(here, '../kit', f), 'utf8')).join('\n');
const args = process.argv.slice(2), opt = (n, d) => { const i = args.indexOf('--' + n); return i < 0 ? d : args[i + 1]; }, die = (m) => { console.error('shots: ' + m); process.exit(1); };
const NAMES = Object.fromEntries([...code.matchAll(/^MOVES(?:\.(\w+)|\['([\w-]+)'\]) = .*?\{ +\/\/ (.+)$/gm)].map((m) => [m[1] || m[2], m[3]]));
if (args.includes('--list')) { for (const [n, d] of Object.entries(NAMES)) console.log(n.padEnd(16), d); process.exit(0); }
const file = args[0]; if (!file || file.startsWith('--')) die('give a job file, or --list'); if (!fs.existsSync(file)) die('cannot find ' + file);
const fmt = opt('format', '16:9'), fps = opt('fps', '30'), only = opt('move');
function size(f) { const few = /^(\d{1,2})x(\d{1,2})$/i.exec(f); if (few) f = few[1] + ':' + few[2]; let m = /^(\d+)x(\d+)$/i.exec(f); let w, h; if (m) [w, h] = [+m[1], +m[2]]; else { m = /^([\d.]+):([\d.]+)$/.exec(f) || die('format looks like 16:9 or 1200x628'); const r = m[1] / m[2]; [w, h] = r >= 1 ? [1080 * r, 1080] : [1080, 1080 / r]; if (w > 2560) [w, h] = [2560, 2560 / r]; } if (w / h > 4 || h / w > 4) die('up to 4 to 1 either way'); return [Math.round(w / 2) * 2, Math.round(h / 2) * 2]; }
const job = JSON.parse(fs.readFileSync(file, 'utf8')), root = path.dirname(path.resolve(file)); if (only) { if (!NAMES[only]) die(`no move called ${only}. See --list`); job.shots = [(job.shots || []).find((s) => s.move === only) || { move: only }]; }
if (!job.shots?.length) die('the job needs "shots"'); for (const s of job.shots) if (!NAMES[s.move]) die(`no move called ${s.move}. See --list`); if (!job.screens?.length) die('the job needs at least one picture in "screens"'); if (!job.parts?.length) job.parts = [{ box: null }];
const TYPES = { '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml' }, uri = (f, t) => `data:${t || TYPES[path.extname(f).toLowerCase()] || die('cannot use ' + f)};base64,${fs.readFileSync(f).toString('base64')}`;
function dims(f) { const r = spawnSync('ffprobe', ['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', f], { encoding: 'utf8' }); if (r.status) die('cannot read ' + f); return r.stdout.trim().split(',').map(Number); }
job.screens = job.screens.map((s) => { const f = path.resolve(root, s), [w, h] = dims(f); return { src: uri(f), w, h }; }); for (const p of job.parts) p.box ||= [0, 0, job.screens[p.screen || 0].w, job.screens[p.screen || 0].h];
job.brand = { name: 'Your product', ink: '#16171D', soft: '#666A78', accent: '#2457E6', ...job.brand }; for (const k of ['logo', 'logo_white']) if (job.brand[k]) job.brand[k] = uri(path.resolve(root, job.brand[k])); job.size = size(fmt); job.shots.forEach((s, i) => { s.id = i; });
// The free part of a tall video: left, top, right, bottom, as shares of the frame. Numbers are in ../../video-studio/references/safe-areas.md.
const FREE = { feeds: [.143, .15, .857, .65], reels: [.065, .14, .935, .65], stories: [.065, .14, .935, .8], shorts: [.143, .15, .857, .65], tiktok: [.111, .125, .722, .656], all: [.111, .15, .722, .65] }, app = opt('for', job.size[0] / job.size[1] < .6 ? 'feeds' : 'none'); if (app !== 'none' && !FREE[app]) die('--for is ' + Object.keys(FREE).join(', ') + ' or none');
if (app !== 'none') { const [l, t, r, b] = FREE[app], [w, h] = job.size; job.box = [l * w, t * h, (r - l) * w, (b - t) * h].map(Math.round); }
const fonts = job.brand.font ? [[path.resolve(root, job.brand.font), '100 900']] : [['Hanken_Grotesk-500.woff2', '100 500'], ['Hanken_Grotesk-600.woff2', '501 900']].map(([f, w]) => [path.join(here, '../../social-design/fonts', f), w]);
const css = fonts.map(([f, w]) => `@font-face{font-family:Studio;font-weight:${w};src:url(${uri(f, 'font/woff2')})}`).join('');
const html = `<!doctype html><meta charset="utf-8"><style>${css}*{margin:0}html,body{background:#fff}#stage{position:absolute;left:0;top:0;width:${job.size[0]}px;height:${job.size[1]}px;overflow:hidden;background:${job.brand.ground || '#FFFFFF'};font-family:Studio,sans-serif;font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}</style><div id="stage"></div><script>${fs.readFileSync(path.join(kit, 'sound.js'), 'utf8')}</script><script>(async()=>{const JOB=${JSON.stringify(job).replace(/</g, '\\u003c')};await Promise.all(['500 20px Studio','600 20px Studio','700 20px Studio'].map(f=>document.fonts.load(f)));
${fs.readFileSync(engine, 'utf8')}
${code}
let at=0;const shots=JOB.shots.map(s=>{const root=el('left:0;top:0;width:'+W+'px;height:'+H+'px'),n=cues.length,m=MOVES[s.move](s,root),len=s.len||m.len;cues.slice(n).forEach(c=>{c[0]+=at;});const r={root,m,at,len};at+=len;return r;});
await Promise.all([...document.images].map(i=>i.decode()));window.CANVAS_SIZE={w:JOB.size[0],h:JOB.size[1]};window.DURATION=at;window.SHOTS=shots.map((s,i)=>[JOB.shots[i].move,s.at,s.len]);const draw=t=>shots.forEach((s,i)=>{const on=t>=s.at&&(t<s.at+s.len||i===shots.length-1);s.root.style.display=on?'block':'none';if(on)s.m.draw(t-s.at);});window.seek=async t=>draw(t);
window.scoreSound=k=>{if(JOB.music)k.music('pulse',0,at-.3,{bpm:JOB.bpm||112,gain:.8,chords:[['D4','F#4','A4','C#5'],['B3','D4','F#4','A4'],['G3','B3','D4','F#4'],['A3','C#4','E4','B4']]});cues.filter(c=>c[0]<at).sort((a,b)=>a[0]-b[0]).forEach(([t,n,o])=>k.play(n,t,o));};draw(0);window.READY=true;})().catch(e=>{console.error(e);document.title='ERR '+e.stack;});</script>`;
const out = path.resolve(opt('out', path.join(root, 'exports'))); fs.mkdirSync(out, { recursive: true }); const name = `${only || path.basename(file, '.json')}-${fmt.replace(':', 'x')}`, page = path.join(out, name + '.html'), mp4 = path.join(out, name + '.mp4'); fs.writeFileSync(page, html);
const run = (c, a) => { const r = spawnSync(c, a, { stdio: 'inherit' }); if (r.status) die('stopped at ' + path.basename(a[0] || c)); }, render = path.join(kit, 'render.mjs');
if (opt('stills')) run(process.execPath, [render, page, '--stills', opt('stills'), '--outdir', path.join(out, name + '-stills'), '--for', app]);
else { run(process.execPath, [render, page, mp4, '--fps', fps, '--for', app]); const tmp = mp4 + '.tmp.mp4'; run('ffmpeg', ['-y', '-v', 'error', '-i', mp4, '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp]); fs.renameSync(tmp, mp4); fs.rmSync(mp4.replace('.mp4', '.wav'), { force: true }); console.log(mp4); }
