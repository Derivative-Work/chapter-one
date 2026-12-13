// M5: check stills of the animatic's edit (one bundle, many stills, at 960x540) -> review/m5/stills/*.png.
//   every shot at its middle (s<start frame>_<id>.png), and the moments the split layout, the dissolves and the gloss
//   turn on: the card sliding in and out, each stamp just landed, the etching's caption, the two dissolves half way,
//   and one frame of the edit with the shot named under it (EditIds).
// Usage: node scripts/m5_stills.mjs [name-filter]     then: .venv/bin/python -I scripts/m5_sheet.py
import fs from 'fs';
import os from 'os';
import path from 'path';
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const MAP = JSON.parse(fs.readFileSync(path.join(ROOT, 'timing/map.json')));
const SPLIT = JSON.parse(fs.readFileSync(path.join(ROOT, 'config/split.json')));
const S = Object.fromEntries(MAP.shots.map((s) => [s.id, s]));
const SND = Object.fromEntries(MAP.sounds.map((s) => [s.id, s]));
const jobs = [];
const add = (name, comp, frame) => jobs.push({name, comp, frame});
for (const s of MAP.shots) add(`s${String(s.start_frame).padStart(5, '0')}_${s.id}`, 'Edit', s.start_frame + Math.floor(s.frames / 2));
for (const r of SPLIT.runs) {
  const stamps = r.pictures.map((p) => p[1]).filter(Boolean);
  add(`x_card_in_${stamps[0]}`, 'Edit', S[stamps[0]].start_frame + 4);
  for (const k of stamps) {
    add(`x_stamp_${k}_before`, 'Edit', SND[`stamp_${k}`].frame - 3);
    add(`x_stamp_${k}_landed`, 'Edit', SND[`stamp_${k}`].frame + 8);
  }
  add(`x_card_out_${r.after}`, 'Edit', S[r.after].start_frame + 4);
}
add('x_gloss_78a', 'Edit', S['78a'].start_frame + Math.round((SPLIT.gloss_78a.from_f + SPLIT.gloss_78a.to_f) / 2));
for (const [id, n] of Object.entries(SPLIT.dissolve_in)) add(`x_dissolve_${id}`, 'Edit', S[id].start_frame + Math.floor(n / 2));
add('x_ids_11', 'EditIds', SND.stamp_11.frame + 8);
add('x_ids_40', 'EditIds', S['40'].start_frame + 20);

// node scripts/m5_stills.mjs frames <composition> <frame,frame,…> [name]: those frames alone, to scratch/m5/<name>_<frame>.png
if (process.argv[2] === 'frames') {
  jobs.length = 0;
  for (const f of process.argv[4].split(',')) add(`${process.argv[5] ?? 'f'}_${String(f).padStart(5, '0')}`, process.argv[3], Number(f));
}
const filter = process.argv[2] === 'frames' ? undefined : process.argv[2];
const browserExecutable = path.join(os.homedir(), '.cache/puppeteer/chrome-headless-shell/linux-148.0.7778.97/chrome-headless-shell-linux64/chrome-headless-shell');
const out = path.join(ROOT, process.argv[2] === 'frames' ? 'scratch/m5' : 'review/m5/stills');
fs.mkdirSync(out, {recursive: true});
const serveUrl = await bundle({entryPoint: path.join(ROOT, 'remotion/src/index.ts'), publicDir: path.join(ROOT, 'remotion/public')});
const inputProps = JSON.parse(process.env.PROPS ?? '{}');  // PROPS='{"captions":false}': the edit without the sung line's pad (the thumbnail)
const comps = {};
const t0 = Date.now();
let n = 0;
for (const j of jobs) {
  if (filter && !j.name.includes(filter)) continue;
  comps[j.comp] ??= await selectComposition({serveUrl, id: j.comp, browserExecutable, chromiumOptions: {gl: 'swangle'}, inputProps});
  await renderStill({composition: comps[j.comp], serveUrl, inputProps, frame: j.frame, output: path.join(out, `${j.name}.png`), browserExecutable,
    chromiumOptions: {gl: 'swangle'}, overwrite: true, scale: Number(process.env.SCALE ?? 0.5)});
  n++;
  console.log(`${j.name}.png  ${j.comp} frame ${j.frame}`);
}
console.log(`${n} stills in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
// the bundle is a copy of remotion/public in /tmp (in memory): 28 of them, 14 GB, were left there before this line (production log 99)
if (path.basename(serveUrl).startsWith('remotion-webpack-bundle-')) fs.rmSync(serveUrl, {recursive: true, force: true});
if (process.argv[2] !== 'frames') fs.writeFileSync(path.join(out, 'stills.json'), JSON.stringify(jobs, null, 1));
