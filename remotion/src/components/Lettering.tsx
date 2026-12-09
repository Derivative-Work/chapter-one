// The chant in illuminated-manuscript lettering (shots 43-46). The word is the sung line from the timing map
// (config/sleeve.json "chant_lines"), never typed here. A gilded initial in a bordered square, the rest in uncials;
// in 46 the letters climb a spiral stair. The sky behind is a placeholder for the world's own (M4).
import React from 'react';
import {AbsoluteFill, interpolate, Easing} from 'remotion';
import {H, LINES, PAL, SHOTS, SLEEVE, UNCIAL, W, clamp, seed} from '../config';
import {hash} from '../rand';

const SHOT_LINE: Record<string, string> = {'43': SLEEVE.chant_lines[0], '44': SLEEVE.chant_lines[1], '45': SLEEVE.chant_lines[2], '46': SLEEVE.chant_lines[3]};
const word = (shot: string) => (LINES[SHOT_LINE[shot]].text as string).replace(/[^A-Za-z]/g, '').toUpperCase();
const GOLD = `linear-gradient(175deg, #fff1b8 0%, ${PAL.gold} 38%, #b9822a 62%, #f6d77a 100%)`;
const gilt: React.CSSProperties = {backgroundImage: GOLD, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent',
  filter: 'drop-shadow(0 3px 0 #3b2208) drop-shadow(0 0 14px rgba(242,193,78,0.45))'};

const Sky: React.FC = () => (
  <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 110%, #7a4a2a 0%, ${PAL.indigo} 45%, #12112b 100%)`}}>
    <svg width={W} height={H}>
      {Array.from({length: 140}, (_, i) => (
        <circle key={i} cx={hash(seed('lettering'), 0, i) * W} cy={hash(seed('lettering'), 1, i) * H * 0.8}
          r={0.8 + hash(seed('lettering'), 2, i) * 2.2} fill="#f6e7b0" opacity={0.3 + 0.6 * hash(seed('lettering'), 3, i)} />
      ))}
    </svg>
  </AbsoluteFill>
);

const Initial: React.FC<{ch: string; size: number; p: number}> = ({ch, size, p}) => (
  <div style={{width: size, height: size, position: 'relative', transform: `scale(${0.7 + 0.3 * p})`, opacity: p, flex: 'none'}}>
    <svg width={size} height={size} style={{position: 'absolute'}} viewBox="0 0 100 100">
      <rect x={3} y={3} width={94} height={94} fill="#5b1620" stroke={PAL.gold} strokeWidth={3} />
      <rect x={9} y={9} width={82} height={82} fill="none" stroke={PAL.gold} strokeWidth={1} />
      {/* vine scrolls in the corners */}
      {[0, 90, 180, 270].map((a) => (
        <g key={a} transform={`rotate(${a} 50 50)`} fill="none" stroke="#e9c873" strokeWidth={1.4} strokeLinecap="round">
          <path d="M12 30 C12 16 22 12 30 12 C22 16 18 22 20 28 C22 33 28 31 27 26" />
          <circle cx={14} cy={14} r={1.8} fill="#e9c873" />
        </g>
      ))}
    </svg>
    <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: UNCIAL,
      fontSize: size * 0.72, lineHeight: 1, ...gilt}}>{ch}</div>
  </div>
);

export const Lettering: React.FC<{shot: string; local: number}> = ({shot, local}) => {
  const w = word(shot);
  const frames = SHOTS[shot].frames as number;
  const drift = interpolate(local, [0, frames], [1, 1.05], clamp);
  if (shot === '46') {
    // the letters spiral up the tower stair: a helix seen from the side, one letter a step
    const n = w.length;
    const per = Math.min(16, (frames * 0.55) / n);
    return (
      <AbsoluteFill>
        <Sky />
        <AbsoluteFill style={{transform: `scale(${drift})`}}>
          {Array.from({length: n * 5 + 6}, (_, k) => {
            const u = k / 5 - 0.6; // steps between the letters
            const th = (u - (n - 1) / 2) * (2.3 / (n - 1));
            const x = W / 2 + Math.sin(th) * 760;
            const y = H * 0.84 - (u + 0.6) * 112;
            const z = Math.cos(th);
            const on = interpolate(local, [u * per, u * per + 6], [0, 1], clamp);
            return <div key={k} style={{position: 'absolute', left: x - 46 * (0.8 + 0.2 * z), top: y + 62, width: 92 * (0.8 + 0.2 * z), height: 9,
              background: PAL.gold, opacity: on * (0.25 + 0.3 * (z + 1) / 2), borderRadius: 2, transform: `skewX(${-Math.sin(th) * 24}deg)`}} />;
          })}
          {w.split('').map((ch, i) => {
            const th = (i - (n - 1) / 2) * (2.3 / (n - 1));
            const x = W / 2 + Math.sin(th) * 760;
            const y = H * 0.84 - (i + 0.6) * 112;
            const z = Math.cos(th);
            const p = interpolate(local, [i * per, i * per + 8], [0, 1], {...clamp, easing: Easing.out(Easing.back(1.6))});
            const size = 170 * (0.8 + 0.2 * z);
            return (
              <div key={i} style={{position: 'absolute', left: x - size / 2, top: y - size / 2 - 20, width: size, height: size, opacity: Math.min(1, p * 1.5),
                transform: `translateY(${(1 - p) * 40}px)`, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
                {i === 0 ? <Initial ch={ch} size={size * 1.05} p={1} /> : <div style={{fontFamily: UNCIAL, fontSize: size, lineHeight: 1, ...gilt}}>{ch}</div>}
              </div>
            );
          })}
        </AbsoluteFill>
      </AbsoluteFill>
    );
  }
  const big = Math.min(190, 1500 / (w.length * 0.78));
  return (
    <AbsoluteFill>
      <Sky />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', transform: `scale(${drift})`}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 22}}>
          <Initial ch={w[0]} size={big * 1.9} p={interpolate(local, [0, 6], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)})} />
          <div style={{display: 'flex', fontFamily: UNCIAL, fontSize: big, lineHeight: 1.1, letterSpacing: 6}}>
            {w.slice(1).split('').map((ch, i) => {
              const p = interpolate(local, [3 + i * 1.5, 9 + i * 1.5], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
              return <span key={i} style={{...gilt, opacity: p, transform: `translateY(${(1 - p) * 26}px)`, display: 'inline-block'}}>{ch}</span>;
            })}
          </div>
        </div>
        {/* a ruled line under the word, as on a manuscript page */}
        <div style={{width: interpolate(local, [6, 24], [0, 1100], clamp), height: 3, background: PAL.gold, opacity: 0.6, marginTop: 26}} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
