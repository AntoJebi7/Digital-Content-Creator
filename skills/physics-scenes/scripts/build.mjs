#!/usr/bin/env node
// node build.mjs letters,sign [--size 1080x1920] [--words "Open|Come in from Monday."] [--accent #1f55d8] [--seed 5] [--file my-scenes.js] [--out folder]
// Writes one page per scene. Draw it with ../../video-studio/kit/render.mjs. First run once: npm i --prefix <skill>/kit
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), argv = process.argv.slice(2), flag = (n, d) => { const i = argv.indexOf('--' + n); return i < 0 ? d : argv[i + 1]; };
if (!argv[0] || argv[0].startsWith('--')) { console.log('Which scene? letters, dominoes, parcels, sign'); process.exit(1); }
const size = flag('size', '1920x1080').split('x').map(Number), out = path.resolve(flag('out', '.')), mods = path.join(root, 'kit/node_modules'); if (size.length !== 2 || size.some((x) => !(x >= 64))) throw new Error('--size needs two numbers, such as 1080x1920');
if (!fs.existsSync(path.join(mods, 'esbuild'))) { console.log(`Run once: npm i --prefix "${path.join(root, 'kit')}"`); process.exit(1); }
const { build } = await import(pathToFileURL(createRequire(path.join(mods, 'x.js')).resolve('esbuild')).href); fs.mkdirSync(out, { recursive: true });
const js = (await build({ entryPoints: [path.resolve(flag('file', path.join(root, 'examples/scenes.js')))], bundle: true, write: false, format: 'iife', minify: true, nodePaths: [mods], loader: { '.ttf': 'binary' },
  plugins: [{ name: 'offline', setup: (x) => x.onResolve({ filter: /^https:.*opentype/ }, () => ({ path: createRequire(path.join(mods, 'x.js')).resolve('opentype.js/dist/opentype.module.js') })) }], logOverride: { 'empty-import-meta': 'silent' } })).outputFiles[0].text.replace(/<\/script/g, '<\\/script');
const set = { SIZE: size, WORDS: flag('words')?.split('|'), ACCENT: flag('accent'), SEED: flag('seed') === undefined ? undefined : +flag('seed') }, vars = Object.entries(set).filter(([, v]) => v !== undefined).map(([k, v]) => `window.${k}=${JSON.stringify(v).replace(/</g, '\\u003c')};`).join('');
for (const s of argv[0].split(',')) { const f = path.join(out, `${s}-${size.join('x')}.html`); fs.writeFileSync(f, `<!doctype html><meta charset="utf-8"><title>${s}</title><style>html,body{margin:0;background:#fff;overflow:hidden}canvas{display:block}</style><canvas id="c"></canvas><script>window.SCENE=${JSON.stringify(s)};${vars}</script><script>${js}</script>`); console.log(f); }
