// The chant in illuminated-manuscript lettering (shots 43-45). The word is the sung line from the timing map
// (config/sleeve.json "chant_lines"), never typed here. A gilded initial in a bordered square, the rest in uncials.
// Shot 46, the letters climbing the stair, is a rendered shot of the stair itself (blender/set_stair.py letters=46).
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, staticFile} from 'remotion';
import {H, LINES, PAL, SHOTS, SLEEVE, UNCIAL, W, clamp, smooth} from '../config';

const SHOT_LINE: Record<string, string> = {'43': SLEEVE.chant_lines[0], '44': SLEEVE.chant_lines[1], '45': SLEEVE.chant_lines[2]};
const word = (shot: string) => (LINES[SHOT_LINE[shot]].text as string).replace(/[^A-Za-z]/g, '').toUpperCase();
const GOLD = `linear-gradient(175deg, #fff1b8 0%, ${PAL.gold} 38%, #b9822a 62%, #f6d77a 100%)`;
const gilt: React.CSSProperties = {backgroundImage: GOLD, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent',
  filter: 'drop-shadow(0 3px 0 #3b2208) drop-shadow(0 0 14px rgba(242,193,78,0.45))'};

// The sky is the world's own (human interventions 43: "put these atop the painted sky instead -- the code-written one
// doesn't match visually"): shot 42's last frame, held (scripts/m5_stage.py), drifting in slowly through the three
// shots as one; a soft dusk behind the word seats the gilt on the paint.
const HOLD0 = SHOTS['43'].start_frame as number;
const HOLD1 = SHOTS['45'].end_frame as number;
const Sky: React.FC<{frame: number}> = ({frame}) => (
  <AbsoluteFill style={{background: '#12112b'}}>
    <Img src={staticFile('gen/plates/s42_last.png')} style={{width: W, height: H, transformOrigin: '50% 34%',
      transform: smooth(`scale(${interpolate(frame, [HOLD0, HOLD1], [1, 1.07], clamp)})`)}} />
    <AbsoluteFill style={{background: 'radial-gradient(ellipse 60% 30% at 50% 50%, rgba(16,11,44,0.66) 0%, rgba(16,11,44,0.4) 55%, rgba(16,11,44,0) 100%)',
      opacity: interpolate(frame, [HOLD0, HOLD0 + 8], [0, 1], clamp)}} />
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
  const drift = interpolate(local, [0, frames], [1, 1.03], clamp);
  const big = Math.min(190, 1500 / (w.length * 0.78));
  return (
    <AbsoluteFill>
      <Sky frame={local + (SHOTS[shot].start_frame as number)} />
      <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', transform: smooth(`scale(${drift})`)}}>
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
