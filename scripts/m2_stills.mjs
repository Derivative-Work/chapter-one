// M2: review stills of the look wrapper and every K component -> review/m2/*.png (one bundle, many stills).
// The frames come from timing/map.json: each stamp a few frames after it lands, each drawing near its end, and so on.
// Usage: node scripts/m2_stills.mjs [name-filter]     then: .venv/bin/python -I scripts/m2_contact_sheet.py
import fs from 'fs';
import os from 'os';
import path from 'path';
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const MAP = JSON.parse(fs.readFileSync(path.join(ROOT, 'timing/map.json')));
const S = Object.fromEntries(MAP.shots.map((s) => [s.id, s]));
const SND = Object.fromEntries(MAP.sounds.map((s) => [s.id, s]));
const L = Object.fromEntries(MAP.lines.map((l) => [l.key, l]));
const at = (id, u) => Math.min(S[id].end_frame - 1, Math.round(S[id].start_frame + S[id].frames * u));
const jobs = [];
const add = (name, comp, frame) => jobs.push({name, comp, frame});
['depth_0_flat', 'depth_0.5', 'depth_1_inside', 'sleeve_wear', 'gold_relight', 'outro', 'none'].forEach((n, i) => add(`look_${i}_${n}`, 'LookDemo', i));
for (const id of ['11', '13', '15', '17', '31']) add(`k${id}_stamp`, 'Edit', SND[`stamp_${id}`].frame + 10);
add('k17_stamp_landing', 'Edit', SND.stamp_17.frame + 1);
add('k74_card_full', 'CardFull', 0);
['none', 'depth_1_inside', 'depth_0.5', 'depth_0_flat'].forEach((n, i) => add(`plate_${i}_${n}`, 'LookPlate', i));
for (const id of ['43', '44', '45']) add(`k${id}_lettering`, 'Edit', at(id, 0.5));
add('k46_lettering', 'Edit', at('46', 0.85));
add('k55_page_edge', 'Edit', at('55', 0.95));
for (const id of ['56', '57', '58', '59', '60', '61']) add(`k${id}_margin`, 'Edit', at(id, 0.85));
add('k61_margin_early', 'Edit', at('61', 0.3));
add('k63_margin_mid', 'Edit', at('63', 0.38));
add('k63_margin', 'Edit', at('63', 0.95));
add('k78c_highlight', 'Edit', at('78c', 0.7));
add('k80_back_cover', 'Edit', at('80', 0.7));
add('k81_returned', 'Edit', SND.stamp_81.frame + 12);
add('k82_liner_1', 'Edit', at('82', 0.6));
add('k83_liner_2', 'Edit', at('83', 0.6));
// shot 84, the sources card, is cut (human interventions 48): its three stills are no longer made
add('k11_blurb_before_stamp', 'Edit', S['11'].start_frame + 12);
add('caption_author', 'Edit', Math.round((L['Chapter One|0'].start_frame + L['Chapter One|0'].end_frame) / 2));
add('caption_engineers', 'Edit', L['Chapter One|1'] ? Math.round((L['Turn the Page|0'].start_frame + L['Turn the Page|0'].end_frame) / 2) : 0);
add('w03_push_through_cover', 'Edit', at('3', 0.5));
add('w74_pull_back_end', 'Edit', at('74', 0.97));
add('o75_darkening', 'Edit', at('75', 0.9));

const filter = process.argv[2];
const browserExecutable = path.join(os.homedir(), '.cache/puppeteer/chrome-headless-shell/linux-148.0.7778.97/chrome-headless-shell-linux64/chrome-headless-shell');
const out = path.join(ROOT, 'review/m2');
fs.mkdirSync(out, {recursive: true});
const serveUrl = await bundle({entryPoint: path.join(ROOT, 'remotion/src/index.ts'), publicDir: path.join(ROOT, 'remotion/public')});
const comps = {};
for (const j of jobs) {
  if (filter && !j.name.includes(filter)) continue;
  comps[j.comp] ??= await selectComposition({serveUrl, id: j.comp, browserExecutable, chromiumOptions: {gl: 'swangle'}});
  await renderStill({composition: comps[j.comp], serveUrl, frame: j.frame, output: path.join(out, `${j.name}.png`), browserExecutable,
    chromiumOptions: {gl: 'swangle'}, overwrite: true});
  console.log(`${j.name}.png  ${j.comp} frame ${j.frame}`);
}
fs.writeFileSync(path.join(out, 'stills.json'), JSON.stringify(jobs, null, 1));
if (path.basename(serveUrl).startsWith('remotion-webpack-bundle-')) fs.rmSync(serveUrl, {recursive: true, force: true});  // not left in /tmp
