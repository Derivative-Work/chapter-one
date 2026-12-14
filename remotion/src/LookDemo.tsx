// Review: the look wrapper on one test picture. Each frame of this composition is one state (see STATES), so a still
// per frame shows the print at depth 0, 0.5 and 1, the sleeve wear, the gold relight and the outro grade. CardFull is
// the due-date card as shot 74 lands on it (the five stamps, before RETURNED).
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {H, LOOK, PAL, SHOTS, W, seed} from './config';
import {Fonts} from './Fonts';
import {Look, lookAt} from './components/Look';
import {DueDateCard} from './components/DueDateCard';
import {hash} from './rand';

/** A stand-in painting: sky, sun, hills, a few blocks of flat colour and a black-to-white ramp to judge the blacks. */
export const TestPlate: React.FC = () => (
  <AbsoluteFill>
    <svg width={W} height={H}>
      <defs>
        <linearGradient id="tp-sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#1a1840" /><stop offset="0.45" stopColor={PAL.indigo} /><stop offset="0.75" stopColor="#c46a3a" /><stop offset="1" stopColor={PAL.gold} />
        </linearGradient>
        <linearGradient id="tp-ramp" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#000" /><stop offset="1" stopColor="#fff" /></linearGradient>
      </defs>
      <rect width={W} height={H} fill="url(#tp-sky)" />
      <circle cx={1380} cy={610} r={150} fill="#ffe9a8" />
      {Array.from({length: 60}, (_, i) => <circle key={i} cx={hash(seed('paper'), 5, i) * W} cy={hash(seed('paper'), 6, i) * 420} r={1 + 2 * hash(seed('paper'), 7, i)} fill="#fff4cf" />)}
      <path d={`M0 760 C300 640 520 700 800 740 C1100 780 1400 650 ${W} 720 L${W} ${H} L0 ${H} Z`} fill="#6b3f2a" />
      <path d={`M0 860 C400 780 700 860 1000 840 C1400 810 1700 880 ${W} 850 L${W} ${H} L0 ${H} Z`} fill="#2a1d2e" />
      <path d={`M0 980 C500 930 1200 990 ${W} 950 L${W} ${H} L0 ${H} Z`} fill="#000" />
      {['#d9953a', '#2c2a5e', '#a8452c', '#3f7a5a', '#efe2c6', '#000000'].map((c, i) => <rect key={c} x={90 + i * 150} y={90} width={130} height={130} fill={c} />)}
      <rect x={90} y={250} width={880} height={50} fill="url(#tp-ramp)" />
    </svg>
  </AbsoluteFill>
);

const G = LOOK.grades;
export const STATES: {name: string; depth: number; wear: number; grade: string}[] = [
  {name: 'depth_0_flat', depth: 0, wear: 0, grade: 'object'},
  {name: 'depth_0.5', depth: 0.5, wear: 0, grade: 'world'},
  {name: 'depth_1_inside', depth: 1, wear: 0, grade: 'world'},
  {name: 'sleeve_wear', depth: 0, wear: 1, grade: 'object'},
  {name: 'gold_relight', depth: 1, wear: 0, grade: 'gold'},
  {name: 'outro', depth: 0, wear: 0, grade: 'outro'},
  {name: 'none', depth: -1, wear: 0, grade: 'object'},
];

export const LookDemo: React.FC = () => {
  const f = useCurrentFrame();
  const s = STATES[Math.min(f, STATES.length - 1)];
  if (s.depth < 0) return <TestPlate />;
  return <Look state={{depth: s.depth, wear: s.wear, grade: G[s.grade]}}><TestPlate /></Look>;
};

/** A real Blender frame (gen/look_plate.png, staged by hand: production log 23) through the wrapper: none, inside, half, flat. */
export const PLATE_DEPTHS = [-1, 1, 0.5, 0];
export const LookPlate: React.FC = () => {
  const d = PLATE_DEPTHS[Math.min(useCurrentFrame(), PLATE_DEPTHS.length - 1)];
  const img = <Img src={staticFile('gen/look_plate.png')} style={{width: W, height: H}} />;
  return d < 0 ? img : <Look state={{depth: d, wear: 0, grade: G[d === 0 ? 'object' : 'world']}}>{img}</Look>;
};

export const CardFull: React.FC = () => {
  const frame = SHOTS['74'].end_frame - 1;
  return (
    <AbsoluteFill>
      <Fonts />
      <Look state={{depth: 0, wear: 0, grade: G.card}}><DueDateCard frame={frame} focus="full" local={0} frames={1} /></Look>
    </AbsoluteFill>
  );
};

/** A still rendered for a thumbnail alone (a shot reshot: scripts/thumbnail_bait.py) under the look its shot has at that
 *  frame in the edit. Props: src, a picture under public/ (gen/thumb/…); shot; local, the frame within the shot. */
export const LookStill: React.FC<{src?: string; shot?: string; local?: number}> = ({src, shot = '47', local = 0}) => (
  <Look state={lookAt(shot, local, SHOTS[shot].frames)}>
    {src ? <Img src={staticFile(src)} style={{width: W, height: H}} /> : null}
  </Look>
);
