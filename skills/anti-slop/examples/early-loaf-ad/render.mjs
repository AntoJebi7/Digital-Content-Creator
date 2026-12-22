// node render.mjs before.html before.mp4 [sound.wav]     draws a page that has renderFrame(t) and DURATION
// node render.mjs after.html --stills 1.5,8 out/after     saves single frames
import { spawn } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import { chromium } from '../../../animate/tools/browser.mjs';
const [src, out, a3, a4] = process.argv.slice(2), dir = path.dirname(fileURLToPath(import.meta.url)), fps = 30;
const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
await page.goto(pathToFileURL(path.join(dir, src)).href); await page.evaluate(() => document.fonts.ready);
const shot = async (t, o) => { await page.evaluate(t => renderFrame(t), t); return page.screenshot(o); };
if (out === '--stills') for (const t of a3.split(',').map(Number)) await shot(t, { path: `${a4}-${t}.png` });
else {
  const n = Math.round(await page.evaluate(() => DURATION) * fps);
  const sound = a3 ? ['-i', a3, '-c:a', 'aac', '-b:a', '192k', '-ar', '48000'] : [];
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', ...sound, '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) if (!ff.stdin.write(await shot(i / fps, { type: 'jpeg', quality: 94 }))) await new Promise(r => ff.stdin.once('drain', r));
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); console.log(n, 'frames');
}
await browser.close();
