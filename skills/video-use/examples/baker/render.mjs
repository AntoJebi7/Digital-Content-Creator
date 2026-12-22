// node render.mjs <out.mp4>   draws scene.html frame by frame and adds voice.wav
import { spawn, execFileSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
import { chromium } from '../../../animate/tools/browser.mjs';
const dir = path.dirname(fileURLToPath(import.meta.url)), voice = path.join(dir, 'voice.wav'), fps = 24;
const pcm = execFileSync('ffmpeg', ['-v', 'error', '-i', voice, '-f', 's16le', '-ac', '1', '-ar', '24000', '-'], { maxBuffer: 1 << 28 });
const s = new Int16Array(pcm.buffer, pcm.byteOffset, pcm.length >> 1), frames = Math.floor(s.length / 24000 * fps), level = [];
for (let i = 0; i < frames; i++) { let e = 0; for (let j = 0; j < 1000; j++) e += (s[i * 1000 + j] || 0) ** 2; level.push(Math.min(1, Math.sqrt(e / 1000) / 5200)); }
const smooth = level.map((v, i) => (v * 2 + (level[i - 1] ?? 0) + (level[i + 1] ?? 0)) / 4);
const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
await page.goto(pathToFileURL(path.join(dir, 'scene.html')).href);
const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-i', voice, '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', process.argv[2]], { stdio: ['pipe', 'inherit', 'inherit'] });
for (let i = 0; i < frames; i++) {
  const url = await page.evaluate(([t, l]) => { renderFrame(t, l); return document.getElementById('c').toDataURL('image/jpeg', 0.95); }, [i / fps, smooth[i]]);
  if (!ff.stdin.write(Buffer.from(url.split(',')[1], 'base64'))) await new Promise(r => ff.stdin.once('drain', r));
}
ff.stdin.end(); await new Promise(r => ff.on('close', r)); await browser.close(); console.log(frames, 'frames');
