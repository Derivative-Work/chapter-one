// The look layer (brief, 'The look layer'): one wrapper for every shot. It adds the printed-sleeve finish (faint
// halftone rosettes, slight misregistration, warm paper tooth, softened blacks) at a strength set by the shot's depth
// (config/look.json: full on a flat object, about 20% deep inside the world), the sleeve wear on sleeve shots only
// (ring wear, scuffed corners, the call-number sticker, a plastic jacket's drifting glare), and the grade.
// Everything random is seeded from config/seeds.json.
import React, {useId} from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, Easing} from 'remotion';
import {H, LOOK, PAL, SLEEVE, TYPE, W, clamp, seed, MONO} from '../config';
import {smooth} from '../rand';

export type LookState = {depth: number; wear: number; grade: Record<string, number>; finish?: number};
const ease = Easing.inOut(Easing.cubic);
const pair = (v: number | number[], t: number): number => (Array.isArray(v) ? v[0] + (v[1] - v[0]) * t : v);
const GRADE_KEYS = ['saturate', 'brightness', 'amber', 'indigo'];
const mixGrade = (a: string, b: string, t: number) =>
  Object.fromEntries(GRADE_KEYS.map((k) => [k, LOOK.grades[a][k] + (LOOK.grades[b][k] - LOOK.grades[a][k]) * t]));

/** The look of shot `id` at local frame f of `frames` (config/look.json "shots"). */
export const lookAt = (id: string, f: number, frames: number): LookState => {
  const s = LOOK.shots[id] ?? {depth: 0, wear: 0, grade: 'object'};
  const t = ease(interpolate(f, [0, Math.max(1, frames - 1)], [0, 1], clamp));
  let grade = mixGrade(s.grade, s.grade, 0);
  if (s.grade_to) grade = mixGrade(s.grade, s.grade_to, t);
  // a relight: from the old grade to this one over the first half second
  if (s.grade_from) grade = mixGrade(s.grade_from, s.grade, ease(interpolate(f, [0, 12], [0, 1], clamp)));
  return {depth: pair(s.depth, t), wear: pair(s.wear, t), grade, finish: s.finish ?? 1};
};

const P = LOOK.print;
const WR = LOOK.wear;

/** One halftone screen: dots of one ink at one angle. Four of them at the usual angles make the rosettes. */
const Screen: React.FC<{id: string; angle: number; color: string; pitch: number}> = ({id, angle, color, pitch}) => (
  <pattern id={id} width={pitch} height={pitch} patternUnits="userSpaceOnUse" patternTransform={`rotate(${angle})`}>
    <circle cx={pitch / 2} cy={pitch / 2} r={pitch * 0.27} fill={color} />
  </pattern>
);

export const Look: React.FC<{state: LookState; children: React.ReactNode}> = ({state, children}) => {
  const frame = useCurrentFrame();
  // its own ids: two looks can be on screen at once (a dissolve, the card beside a picture), each with its own strength
  const u = useId().replace(/[^a-zA-Z0-9]/g, '');
  const print = (1 + (P.inside - 1) * state.depth) * (state.finish ?? 1); // 1 on a flat object, print.inside deep in the world; none where finish is 0
  const g = state.grade;
  const mis = P.misregistration_px * print;
  const wear = state.wear;
  const glareX = 0.5 + 0.45 * smooth(seed('glare'), 0, frame, WR.glare_period_f);
  const glareA = 18 + 10 * smooth(seed('glare'), 1, frame, WR.glare_period_f * 1.7);
  const ringR = WR.ring_radius_frac * H;
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <svg width={0} height={0} style={{position: 'absolute'}}>
        <defs>
          {/* misregistration: the red plate and the blue plate each printed slightly off */}
          <filter id={`look-misreg-${u}`} x="-2%" y="-2%" width="104%" height="104%" colorInterpolationFilters="sRGB">
            <feColorMatrix in="SourceGraphic" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r" />
            <feOffset in="r" dx={mis} dy={-mis * 0.4} result="r2" />
            <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0" result="g" />
            <feColorMatrix in="SourceGraphic" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0" result="b" />
            <feOffset in="b" dx={-mis * 0.7} dy={mis * 0.6} result="b2" />
            <feBlend in="r2" in2="g" mode="screen" result="rg" />
            <feBlend in="rg" in2="b2" mode="screen" />
          </filter>
          <filter id={`look-tooth-${u}`} x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={seed('paper')} result="n" />
            <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.45  0 0 0 0 0.36  0 0 0 0 0.24  0.9 0.9 0 0 -0.62" />
          </filter>
          <filter id={`look-fibre-${u}`} x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency="0.012 0.35" numOctaves={2} seed={seed('paper') + 1} result="n" />
            <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.5  0 0 0 0 0.4  0 0 0 0 0.25  0 1.4 0 0 -0.62" />
          </filter>
          <filter id={`look-scuff-${u}`} x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency="0.035 0.05" numOctaves={4} seed={seed('wear')} result="n" />
            <feColorMatrix in="n" type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 3.2 0 -1.35" result="m" />
            <feComposite in="SourceGraphic" in2="m" operator="in" />
          </filter>
          <Screen id={`look-c-${u}`} angle={15} color="#00a0c8" pitch={P.halftone_pitch_px} />
          <Screen id={`look-m-${u}`} angle={75} color="#c8006e" pitch={P.halftone_pitch_px} />
          <Screen id={`look-y-${u}`} angle={0} color="#e6c800" pitch={P.halftone_pitch_px} />
          <Screen id={`look-k-${u}`} angle={45} color="#201a16" pitch={P.halftone_pitch_px} />
          <radialGradient id={`look-corner-${u}`}>
            <stop offset="0" stopColor="#f6eedc" stopOpacity="1" />
            <stop offset="0.55" stopColor="#f6eedc" stopOpacity="0.55" />
            <stop offset="1" stopColor="#f6eedc" stopOpacity="0" />
          </radialGradient>
        </defs>
      </svg>
      {/* the picture, graded, with its plates off register */}
      {/* scaled a hair so the shifted plates never leave a bare strip at the frame's edge */}
      <AbsoluteFill style={{filter: `${mis > 0.05 ? `url(#look-misreg-${u}) ` : ''}saturate(${g.saturate}) brightness(${g.brightness})`, transform: `scale(${1 + (mis * 2.5) / H})`}}>
        {children}
      </AbsoluteFill>
      {/* grade: amber into the lights, indigo into the shadows */}
      <AbsoluteFill style={{backgroundColor: PAL.amber, mixBlendMode: 'soft-light', opacity: g.amber}} />
      <AbsoluteFill style={{backgroundColor: PAL.indigo, mixBlendMode: 'screen', opacity: g.indigo * 0.55}} />
      <AbsoluteFill style={{backgroundColor: PAL.indigo, mixBlendMode: 'multiply', opacity: g.indigo * 0.6}} />
      {/* softened blacks: printed black is never darker than ink on paper */}
      <AbsoluteFill style={{backgroundColor: P.black_floor, mixBlendMode: 'lighten', opacity: P.black_floor_opacity * (0.35 + 0.65 * print)}} />
      {/* paper showing through the inks */}
      <AbsoluteFill style={{backgroundColor: PAL.paper, mixBlendMode: 'multiply', opacity: P.paper_tint_opacity * print}} />
      {/* halftone rosettes */}
      <AbsoluteFill style={{mixBlendMode: 'multiply', opacity: P.halftone_opacity * print}}>
        <svg width={W} height={H}>
          {['c', 'm', 'y', 'k'].map((k) => <rect key={k} width={W} height={H} fill={`url(#look-${k}-${u})`} opacity={k === 'y' ? 0.5 : 0.75} />)}
        </svg>
      </AbsoluteFill>
      {/* paper tooth and fibre */}
      <AbsoluteFill style={{mixBlendMode: 'multiply', opacity: P.tooth_opacity * print}}>
        <svg width={W} height={H}><rect width={W} height={H} filter={`url(#look-tooth-${u})`} /></svg>
      </AbsoluteFill>
      <AbsoluteFill style={{mixBlendMode: 'multiply', opacity: P.tooth_opacity * 0.6 * print}}>
        <svg width={W} height={H}><rect width={W} height={H} filter={`url(#look-fibre-${u})`} /></svg>
      </AbsoluteFill>
      {wear > 0.01 ? (
        <AbsoluteFill style={{opacity: wear}}>
          {/* ring wear: the record's edge rubbed through the sleeve */}
          <svg width={W} height={H} style={{position: 'absolute', mixBlendMode: 'screen', opacity: WR.ring_opacity}}>
            <g filter={`url(#look-scuff-${u})`}>
              <circle cx={W / 2} cy={H / 2} r={ringR} fill="none" stroke="#f3ead6" strokeWidth={26} />
              <circle cx={W / 2} cy={H / 2} r={ringR - 30} fill="none" stroke="#f3ead6" strokeWidth={8} opacity={0.6} />
            </g>
          </svg>
          {/* scuffed corners and edges */}
          <svg width={W} height={H} style={{position: 'absolute', opacity: WR.corner_opacity}}>
            <g filter={`url(#look-scuff-${u})`}>
              {[[0, 0], [W, 0], [0, H], [W, H]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={150} fill={`url(#look-corner-${u})`} />)}
              <rect x={0} y={0} width={W} height={9} fill="#f6eedc" opacity={0.8} />
              <rect x={0} y={H - 9} width={W} height={9} fill="#f6eedc" opacity={0.8} />
              <rect x={0} y={0} width={7} height={H} fill="#f6eedc" opacity={0.8} />
              <rect x={W - 7} y={0} width={7} height={H} fill="#f6eedc" opacity={0.8} />
            </g>
          </svg>
          {/* the sticker: the disclosure, typed (config/sleeve.json; human interventions 52) */}
          {WR.sticker.show ? (
            <div style={{position: 'absolute', left: WR.sticker.x, top: WR.sticker.y, width: WR.sticker.w, height: WR.sticker.h,
              background: '#f4efe2', borderRadius: 6, transform: 'rotate(-1.6deg)', boxShadow: '0 1px 3px rgba(0,0,0,0.35)',
              border: '1px solid #cfc6ae', fontFamily: TYPE, fontSize: WR.sticker.font_px, lineHeight: 1.42, color: '#282422', textAlign: 'center',
              display: 'flex', flexDirection: 'column', justifyContent: 'center', paddingTop: 5}}>
              {(SLEEVE.sticker.lines as string[]).map((l) => <div key={l} style={{whiteSpace: 'nowrap'}}>{l}</div>)}
            </div>
          ) : null}
          {/* the plastic jacket's glare, drifting */}
          <AbsoluteFill style={{mixBlendMode: 'screen', opacity: WR.glare_opacity,
            background: `linear-gradient(${90 + glareA}deg, transparent ${glareX * 100 - 22}%, rgba(255,255,255,0.85) ${glareX * 100 - 4}%, rgba(255,255,255,0.35) ${glareX * 100 + 3}%, rgba(255,255,255,0.7) ${glareX * 100 + 7}%, transparent ${glareX * 100 + 24}%)`}} />
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

/** A shot through the wrapper: looks up its entry and animates it over its own length. */
export const ShotLook: React.FC<{id: string; frames: number; children: React.ReactNode}> = ({id, frames, children}) => {
  const f = useCurrentFrame();
  return <Look state={lookAt(id, f, frames)}>{children}</Look>;
};
