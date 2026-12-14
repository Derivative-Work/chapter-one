// The due-date card (brief: 'the only part of the video that contains real names'; plain stamp text, never logos).
// Stamps come from config/stamps.json and land on the frame of their thump in the timing map (sounds stamp_<shot>).
// A stamp that has landed stays on the card in every later shot. Each row carries a typed one-line blurb from the
// start of its stamp's shot, so the link reads in the moment; the heading (author, title, call number) is typed from
// config/sleeve.json card_heading (human interventions 11).
import React from 'react';
import {AbsoluteFill, interpolate, Easing} from 'remotion';
import {H, PAL, SHOTS, SLEEVE, SOUNDS, STAMPS, TYPE, SERIF, W, clamp, seed, smooth} from '../config';
import {hash} from '../rand';

const CW = 1000; // card space
const CH = 1500;
const ROW0 = 250;
const ROWH = 128;
const ROWS = 9;
const INKS = [PAL.stamp_red, PAL.stamp_blue, PAL.stamp_violet, PAL.stamp_black, PAL.stamp_green, PAL.stamp_red];
const ALL = STAMPS.stamps as any[];
export const stampFrame = (shot: string): number => SOUNDS[`stamp_${shot}`].frame as number;
const rowY = (i: number) => ROW0 + ROWH * (i + 0.5);
const HEAD = SLEEVE.card_heading;
const printed: React.CSSProperties = {fontFamily: SERIF, fontWeight: 700, fontSize: 21, letterSpacing: 3, textTransform: 'uppercase', color: PAL.rust, opacity: 0.8};
const typed: React.CSSProperties = {fontFamily: TYPE, color: '#2b2622', opacity: 0.88, whiteSpace: 'nowrap'};

/** The typed line on a stamp's row: there from the start of the stamp's shot. */
const Blurb: React.FC<{i: number; frame: number}> = ({i, frame}) => {
  const s = ALL[i];
  if (!s.blurb) return null;
  const o = interpolate(frame, [SHOTS[s.shot].start_frame, SHOTS[s.shot].start_frame + 5], [0, 1], clamp);
  if (o <= 0) return null;
  return <div style={{...typed, position: 'absolute', left: 0, width: CW, top: rowY(i) + 26, textAlign: 'center', fontSize: 27, opacity: 0.88 * o}}>{s.blurb}</div>;
};

const Stamp: React.FC<{i: number; age: number}> = ({i, age}) => {
  const s = ALL[i];
  const last = s.tier === null; // RETURNED: bigger, boxed
  const rot = (hash(seed('stamp_jitter'), 0, i) - 0.5) * (last ? 7 : 5);
  const dx = (hash(seed('stamp_jitter'), 1, i) - 0.5) * 50;
  const hit = interpolate(age, [0, 3], [1.14, 1], {...clamp, easing: Easing.out(Easing.cubic)});
  const size = last ? 50 : s.text.join('').length > 22 ? 41 : 48;
  return (
    <div style={{position: 'absolute', left: 0, width: CW, top: rowY(i) + (last ? 26 : s.blurb ? -20 : 0), height: 0, display: 'flex',
      justifyContent: 'center', alignItems: 'center'}}>
      <div style={{transform: `translateX(${dx}px) rotate(${rot}deg) scale(${hit})`, fontFamily: TYPE, fontSize: size,
        letterSpacing: last ? 3 : 1.5, color: INKS[i % INKS.length], whiteSpace: 'nowrap', filter: 'url(#card-ink)',
        opacity: 0.96, fontWeight: 700, WebkitTextStroke: '0.6px currentColor', mixBlendMode: 'multiply', padding: last ? '14px 26px 6px' : 0,
        border: last ? `5px double ${INKS[i % INKS.length]}` : 'none', borderRadius: 6}}>
        {s.text.join(STAMPS.separator)}
      </div>
    </div>
  );
};

/** The card's rows for a vertical cut (config/shorts.json; human interventions 58: "the card on the same screen, along
 * with some sort of indicator which company is being discussed"), in the cut's own pixels: `n` rows from row `top` (the
 * card slides when `top` changes), each stamp there from its own frame of the edit and its typed line with it. The row
 * of the stamp `mark` (a stamp's shot) is run over with a marker, `on` of the way in, and the other rows stand back.
 * With `book` (the Short "turn", after M7: human interventions 62) no row is marked and none stands back: the marker
 * runs over the story named in the row's typed line (config/stamps.json book), and `head` stands in the card's head. */
export const CardRows: React.FC<{frame: number; w: number; rowH: number; n: number; top: number; mark: string | null; on: number; book?: boolean; head?: string}> = ({frame, w, rowH, n, top, mark, on, book = false, head}) => {
  const HEAD_H = 40;
  const rows = ALL.filter((s) => s.tier !== null);
  const landing = rows.find((s) => frame - stampFrame(s.shot) >= -5 && frame - stampFrame(s.shot) <= 14);
  const age = landing ? frame - stampFrame(landing.shot) : 99;
  const jolt = landing && age >= 0 ? 5 * Math.exp(-age / 2.2) * Math.cos(age * 1.9) : 0;
  const press = landing ? interpolate(age, [-5, -1, 1, 6], [0, 0.4, 0.3, 0], clamp) : 0;
  return (
    <div style={{position: 'absolute', left: 0, top: jolt, width: w, height: HEAD_H + n * rowH, background: `linear-gradient(180deg, ${PAL.paper} 0%, ${PAL.paper_shade} 100%)`,
      boxShadow: '0 8px 22px rgba(0,0,0,0.5)', borderRadius: 5, overflow: 'hidden'}}>
      <svg width={0} height={0} style={{position: 'absolute'}}>
        <defs>
          <filter id="rows-ink" x="-5%" y="-20%" width="110%" height="140%">
            <feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves={2} seed={seed('ink')} result="n" />
            <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.5 1.72" result="holes" />
            <feComposite in="SourceGraphic" in2="holes" operator="in" result="worn" />
            <feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves={2} seed={seed('ink') + 1} result="w" />
            <feDisplacementMap in="worn" in2="w" scale={3} />
          </filter>
        </defs>
      </svg>
      {head
        ? <div style={{...typed, position: 'absolute', left: 0, width: w, top: 5, textAlign: 'center', fontSize: 25, opacity: 0.9}}>{head}</div>
        : <div style={{...printed, position: 'absolute', left: 0, width: w, top: 9, textAlign: 'center'}}>{HEAD.labels.date_due}</div>}
      <div style={{position: 'absolute', left: 0, top: HEAD_H, width: w, height: n * rowH, overflow: 'hidden'}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: w, transform: `translateY(${-top * rowH}px)`}}>
          {Array.from({length: ROWS + 1}, (_, r) => (
            <div key={r} style={{position: 'absolute', left: 30, right: 30, top: rowH * r, borderTop: '1.5px solid #5f7fa3', opacity: 0.45}} />
          ))}
          <div style={{position: 'absolute', left: 30, top: 0, height: rowH * ROWS, borderLeft: '1.5px solid #5f7fa3', opacity: 0.45}} />
          <div style={{position: 'absolute', left: w - 30, top: 0, height: rowH * ROWS, borderLeft: '1.5px solid #5f7fa3', opacity: 0.45}} />
          {rows.map((s, i) => {
            const marked = mark === s.shot;
            const cut = book && marked && s.book ? s.blurb.indexOf(s.book) : -1;
            const a = frame - stampFrame(s.shot);
            const hit = interpolate(a, [0, 3], [1.14, 1], {...clamp, easing: Easing.out(Easing.cubic)});
            const typedOn = interpolate(frame, [SHOTS[s.shot].start_frame, SHOTS[s.shot].start_frame + 5], [0, 1], clamp);
            return (
              <div key={s.shot} style={{position: 'absolute', left: 0, top: rowH * i, width: w, height: rowH, opacity: mark && !marked && !book ? 1 - 0.62 * on : 1}}>
                {marked && !book ? <div style={{position: 'absolute', left: 44, right: 44, top: 7, height: rowH - 13, background: PAL.marker ?? '#ffdc3c', opacity: 0.62 * on,
                  borderRadius: '9px 14px 11px 16px', transform: 'rotate(-0.35deg)', mixBlendMode: 'multiply'}} /> : null}
                {a >= 0 ? (
                  <div style={{position: 'absolute', left: 0, width: w, top: rowH * 0.36, height: 0, display: 'flex', justifyContent: 'center', alignItems: 'center'}}>
                    <div style={{transform: `translateX(${(hash(seed('stamp_jitter'), 1, i) - 0.5) * 30}px) rotate(${(hash(seed('stamp_jitter'), 0, i) - 0.5) * 4}deg) scale(${hit})`,
                      fontFamily: TYPE, fontSize: s.text.join('').length > 22 ? 40 : 45, letterSpacing: 1.5, color: INKS[i % INKS.length], whiteSpace: 'nowrap', filter: 'url(#rows-ink)',
                      opacity: 0.96, fontWeight: 700, WebkitTextStroke: '0.6px currentColor', mixBlendMode: 'multiply'}}>{s.text.join(STAMPS.separator)}</div>
                  </div>
                ) : null}
                {s.blurb && typedOn > 0 ? <div style={{...typed, position: 'absolute', left: 0, width: w, top: rowH * 0.62, textAlign: 'center', fontSize: 26, opacity: 0.88 * typedOn}}>
                  {cut < 0 ? s.blurb : <>{s.blurb.slice(0, cut)}<span style={{background: `rgba(255,220,60,${0.85 * on})`, borderRadius: '5px 8px 6px 9px', padding: '3px 7px', margin: '0 -7px',
                    boxShadow: `0 0 0 ${1.5 * on}px rgba(255,220,60,${0.85 * on})`}}>{s.book}</span>{s.blurb.slice(cut + s.book.length)}</>}
                </div> : null}
              </div>
            );
          })}
          {press > 0 && landing ? (
            <div style={{position: 'absolute', left: w / 2 - 400, top: rowH * rows.indexOf(landing) + rowH * 0.36 - 50, width: 800, height: 100, background: '#1b1410',
              opacity: press, filter: 'blur(14px)', transform: `scale(${interpolate(age, [-5, 0, 6], [1.5, 1, 1.5], clamp)})`, borderRadius: 16}} />
          ) : null}
        </div>
      </div>
      <div style={{position: 'absolute', left: 30, right: 30, top: HEAD_H - 4, borderTop: `2px solid ${PAL.rust}`, opacity: 0.6}} />
    </div>
  );
};

/** The card's place when it lies beside the picture (SplitTrial; human interventions 37): its scale, and the frame's x where its sleeve ground begins. */
export const SIDE = {scale: 0.84, left: W - Math.round(0.84 * CW) - 112};

/** frame: the edit's frame. focus: the shot whose stamp the camera is on ('full' = the whole card). side: the card
 * lies at the right of the frame on a strip of its sleeve, whole from its head down, and the camera does not go in on
 * the stamp; the rest of the frame is left clear for the picture. */
export const DueDateCard: React.FC<{frame: number; focus: string; local: number; frames: number; side?: boolean}> = ({frame, focus, local, frames, side = false}) => {
  const idx = ALL.findIndex((s) => s.shot === focus);
  const last = idx >= 0 && ALL[idx].tier === null; // RETURNED: every stamp in frame
  const full = idx < 0;
  const land = idx >= 0 ? stampFrame(focus) : -1;
  const age = frame - land;
  const t = interpolate(local, [0, Math.max(1, frames - 1)], [0, 1], clamp);
  const scale = side ? SIDE.scale : full ? 0.68 + 0.02 * t : last ? 1.0 + 0.05 * t : 1.42 + 0.1 * t;
  const cy = side ? (H / 2 - 30) / SIDE.scale : full ? CH / 2 - 20 : last ? 640 : rowY(idx);  // beside the picture: its head 30 px under the frame's top
  const cx = side ? (SIDE.left + W) / 2 : W / 2;
  const jolt = idx >= 0 && age >= 0 ? 7 * Math.exp(-age / 2.2) * Math.cos(age * 1.9) : 0;
  // the rubber stamp's shadow coming down and lifting
  const press = idx >= 0 ? interpolate(age, [-5, -1, 1, 6], [0, 0.4, 0.3, 0], clamp) : 0;
  const pressScale = idx >= 0 ? interpolate(age, [-5, 0, 6], [1.5, 1, 1.5], clamp) : 1;
  return (
    <AbsoluteFill style={side ? {left: SIDE.left, width: W - SIDE.left, overflow: 'hidden', boxShadow: '-10px 0 28px rgba(0,0,0,0.55)'} : {backgroundColor: '#6b5a45'}}>
     <AbsoluteFill style={side ? {left: -SIDE.left, width: W} : {}}>
      <svg width={0} height={0} style={{position: 'absolute'}}>
        <defs>
          <filter id="card-ink" x="-5%" y="-20%" width="110%" height="140%">
            <feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves={2} seed={seed('ink')} result="n" />
            <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -1.5 1.72" result="holes" />
            <feComposite in="SourceGraphic" in2="holes" operator="in" result="worn" />
            <feTurbulence type="fractalNoise" baseFrequency="0.05" numOctaves={2} seed={seed('ink') + 1} result="w" />
            <feDisplacementMap in="worn" in2="w" scale={3} />
          </filter>
        </defs>
      </svg>
      {/* the inside of the sleeve */}
      <AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 40%, #8a7458 0%, #5d4c39 80%)`}} />
      <div style={{position: 'absolute', left: cx, top: H / 2 + jolt, width: 0, height: 0,
        transform: smooth(`scale(${scale}) translate(${-CW / 2}px, ${-cy}px)`), transformOrigin: '0 0'}}>
        {/* the pocket, glued to the sleeve */}
        <div style={{position: 'absolute', left: -60, top: 880, width: CW + 120, height: 760, background: '#c9a66b',
          boxShadow: '0 4px 14px rgba(0,0,0,0.4)', borderRadius: 4}} />
        {/* the card */}
        <div style={{position: 'absolute', left: 0, top: 0, width: CW, height: CH, background: `linear-gradient(180deg, ${PAL.paper} 0%, ${PAL.paper_shade} 100%)`,
          boxShadow: '0 6px 18px rgba(0,0,0,0.45)', borderRadius: 5, transform: 'rotate(-0.6deg)', overflow: 'hidden'}}>
          <div style={{...typed, position: 'absolute', left: 70, top: 34, fontSize: 30, lineHeight: 1.22}}>
            {HEAD.call_number.map((l: string) => <div key={l}>{l}</div>)}
          </div>
          <div style={{position: 'absolute', left: 270, right: 60, top: 30}}>
            <div style={{display: 'flex', alignItems: 'baseline', gap: 18, borderBottom: '1.5px solid #5f7fa388', height: 46}}>
              <span style={{...printed, width: 110}}>{HEAD.labels.author}</span><span style={{...typed, fontSize: 31}}>{HEAD.author}</span>
            </div>
            <div style={{display: 'flex', alignItems: 'baseline', gap: 18, borderBottom: '1.5px solid #5f7fa388', height: 52}}>
              <span style={{...printed, width: 110}}>{HEAD.labels.title}</span><span style={{...typed, fontSize: 31}}>{HEAD.title}</span>
            </div>
            <div style={{...typed, fontSize: 24, marginLeft: 128, marginTop: 10, opacity: 0.75}}>{HEAD.series}</div>
          </div>
          <div style={{position: 'absolute', left: 60, right: 60, top: 178, borderTop: `3px solid ${PAL.rust}`, opacity: 0.6}} />
          <div style={{position: 'absolute', left: 60, right: 60, top: 190, borderTop: `1px solid ${PAL.rust}`, opacity: 0.6}} />
          <div style={{...printed, position: 'absolute', left: 0, width: CW, top: 208, textAlign: 'center'}}>{HEAD.labels.date_due}</div>
          {Array.from({length: ROWS + 1}, (_, r) => (
            <div key={r} style={{position: 'absolute', left: 60, right: 60, top: ROW0 + ROWH * r, borderTop: '1.5px solid #5f7fa3', opacity: 0.45}} />
          ))}
          <div style={{position: 'absolute', left: 60, top: ROW0, height: ROWH * ROWS, borderLeft: '1.5px solid #5f7fa3', opacity: 0.45}} />
          <div style={{position: 'absolute', right: 60, top: ROW0, height: ROWH * ROWS, borderLeft: '1.5px solid #5f7fa3', opacity: 0.45}} />
          {ALL.map((s, i) => <Blurb key={'b' + s.shot} i={i} frame={frame} />)}
          {ALL.map((s, i) => (frame >= stampFrame(s.shot) ? <Stamp key={s.shot} i={i} age={frame - stampFrame(s.shot)} /> : null))}
        </div>
        {/* the pocket's front, over the card's foot, with the library's mark */}
        <div style={{position: 'absolute', left: -60, top: 1180, width: CW + 120, height: 460, background: 'linear-gradient(180deg, #d2b077, #bd995e)',
          boxShadow: '0 -3px 8px rgba(0,0,0,0.3)', borderRadius: 4, display: 'flex', justifyContent: 'center', paddingTop: 70}}>
          <div style={{fontFamily: SERIF, fontWeight: 700, fontSize: 44, letterSpacing: 6, textTransform: 'uppercase', color: PAL.stamp_blue,
            opacity: 0.6, filter: 'url(#card-ink)', transform: 'rotate(1.2deg)', mixBlendMode: 'multiply', height: 60}}>{SLEEVE.library_stamp}</div>
        </div>
        {/* the stamp coming down */}
        {press > 0 ? (
          <div style={{position: 'absolute', left: CW / 2 - 420, top: rowY(idx) - 60, width: 840, height: 120, background: '#1b1410',
            opacity: press, filter: 'blur(14px)', transform: `scale(${pressScale})`, borderRadius: 16}} />
        ) : null}
      </div>
     </AbsoluteFill>
    </AbsoluteFill>
  );
};
