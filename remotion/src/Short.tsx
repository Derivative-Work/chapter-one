// M6: the 60-second vertical cut (config/short.json; brief: the Chapter One verse, "No spoilers!" and the tone arm
// lifting, with no Suno screen), 1080x1920. Stretches of the edit, one after another, with the edit's own sound:
// - above: the sleeve's own words (config/sleeve.json) and the track's title;
// - the edit's picture as it is (the due-date card beside it where a stamp lands), without its caption pad;
// - under it: the sung line on the same pad of paper, larger, its page turning as in the edit;
// - last: the tone arm's last frame held, the title over it.
// Everything sits in the platforms' safe zone (config 'safe', y). No stretch may hold 78a, 78b or 78c.
import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import short from '../../config/short.json';
import {H, LOOK, PAL, SERIF, SHOTS, SLEEVE, UNCIAL, W, clamp} from './config';
import {Edit} from './Edit';
import {Fonts} from './Fonts';
import {Captions} from './components/Captions';

const C = short as any;
export const [SHORT_W, SHORT_H] = C.size as [number, number];
const [SAFE_TOP, SAFE_BOTTOM] = C.safe as [number, number];
const FADE = C.fade_f as number;
const PARTS: {from: number; frames: number; at: number}[] = [];
for (const p of C.parts as any[]) {
  if (['78a', '78b', '78c'].some((id) => SHOTS[id].start_frame < SHOTS[p.to].end_frame && SHOTS[id].end_frame > SHOTS[p.from].start_frame)) throw new Error('the vertical cut may not hold 78a, 78b or 78c');
  const from = SHOTS[p.from].start_frame;
  const at: number = PARTS.length ? PARTS[PARTS.length - 1].at + PARTS[PARTS.length - 1].frames : 0;
  PARTS.push({from, frames: SHOTS[p.to].end_frame - from, at});
}
const BODY = PARTS[PARTS.length - 1].at + PARTS[PARTS.length - 1].frames;
export const SHORT_F = BODY + (C.end.hold_f as number);
const K = (C.pic_w as number) / W;
const PIC_H = Math.round(H * K);
const HEAD_H = 300;
const BLOCK_H = HEAD_H + PIC_H + 44 + Math.round((LOOK.captions.page_h_px + 16) * ((C.pad_w as number) / LOOK.captions.page_w_px));
const TOP = SAFE_TOP + Math.max(0, Math.round((SAFE_BOTTOM - SAFE_TOP - BLOCK_H) / 2)); // header, picture and pad stand in the middle of the safe zone
const PIC_TOP = TOP + HEAD_H;
const CP = LOOK.captions;
const KP = (C.pad_w as number) / CP.page_w_px;
const PAD_TOP = PIC_TOP + PIC_H + 44;

/** The edit's frame shown at a frame of the cut: the part it falls in, or the last part's last frame while the end holds. */
const editFrame = (f: number): number => {
  const p = [...PARTS].reverse().find((x) => f >= x.at) ?? PARTS[0];
  return p.from + Math.min(f - p.at, p.frames - 1);
};

const Header: React.FC = () => (
  <div style={{position: 'absolute', left: 0, top: TOP, width: SHORT_W, height: HEAD_H, display: 'flex', flexDirection: 'column', alignItems: 'center',
    justifyContent: 'center', textAlign: 'center', gap: 12, color: PAL.paper}}>
    <div style={{fontFamily: SERIF, fontSize: 30, letterSpacing: 9, textTransform: 'uppercase', color: PAL.gold}}>{SLEEVE.band}</div>
    <div style={{fontFamily: UNCIAL, fontSize: 92, lineHeight: 1.0, color: PAL.paper}}>{C.title}</div>
    <div style={{fontFamily: SERIF, fontSize: 34, fontStyle: 'italic', opacity: 0.92}}>{SLEEVE.album}</div>
    <div style={{fontFamily: SERIF, fontSize: 24, letterSpacing: 4, textTransform: 'uppercase', opacity: 0.7}}>{SLEEVE.album_subtitle}</div>
  </div>
);

export const Short: React.FC = () => {
  const f = useCurrentFrame();
  const ef = editFrame(f);
  const end = interpolate(f, [BODY, BODY + 18], [0, 1], clamp);
  const out = interpolate(f, [SHORT_F - 14, SHORT_F - 1], [1, 0], clamp);
  return (
    <AbsoluteFill style={{background: `linear-gradient(180deg, #17163a 0%, ${PAL.indigo} 38%, #1b1a44 100%)`}}>
      <Fonts />
      <Header />
      <div style={{position: 'absolute', left: (SHORT_W - C.pic_w) / 2, top: PIC_TOP, width: C.pic_w, height: PIC_H, overflow: 'hidden', boxShadow: '0 14px 40px rgba(0,0,0,0.55)'}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: '0 0', transform: `scale(${K})`}}>
          {PARTS.map((p, i) => (
            <Sequence key={i} from={p.at} durationInFrames={i === PARTS.length - 1 ? p.frames + C.end.hold_f : p.frames} layout="none">
              {/* the edit, moved so that it stands at the frame this frame of the cut shows (in the hold: the last part's last frame) */}
              <AbsoluteFill style={{opacity: i ? interpolate(f - p.at, [0, FADE], [0, 1], clamp) : 1}}>
                <Sequence from={f - p.at - ef} layout="none">
                  <Edit audio={false} captions={false} />
                </Sequence>
              </AbsoluteFill>
            </Sequence>
          ))}
        </div>
        {/* the end: the title over the held picture */}
        <AbsoluteFill style={{background: 'rgba(16,14,40,0.72)', opacity: end, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 10, color: PAL.paper, textAlign: 'center'}}>
          <div style={{fontFamily: UNCIAL, fontSize: 86, lineHeight: 1.05}}>{C.end.lines[0]}</div>
          <div style={{fontFamily: SERIF, fontSize: 44, fontStyle: 'italic'}}>{C.end.lines[1]}</div>
          <div style={{fontFamily: SERIF, fontSize: 28, letterSpacing: 2, opacity: 0.8, marginTop: 18}}>{C.end.note}</div>
        </AbsoluteFill>
      </div>
      {/* the sung line: the edit's pad, larger, under the picture */}
      <div style={{position: 'absolute', left: (SHORT_W - C.pad_w) / 2, top: PAD_TOP, width: C.pad_w, height: (CP.page_h_px + 60) * KP, opacity: 1 - end}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: '0 0',
          transform: `scale(${KP}) translate(${-(W - CP.page_w_px) / 2}px, ${-(H - CP.bottom_px - CP.page_h_px) + 10}px)`}}>
          <Captions frame={ef} />
        </div>
      </div>
      {PARTS.map((p, i) => (
        <Sequence key={i} from={p.at} durationInFrames={p.frames + (i === PARTS.length - 1 ? C.end.hold_f : 0)} layout="none">
          <Audio src={staticFile('gen/edit.wav')} startFrom={p.from}
            volume={(t) => Math.min(interpolate(t, [0, FADE], [i ? 0 : 1, 1], clamp), interpolate(t, [p.frames - FADE, p.frames], [1, i === PARTS.length - 1 ? 1 : 0], clamp),
              i === PARTS.length - 1 ? interpolate(t, [p.frames + C.end.hold_f - 30, p.frames + C.end.hold_f - 1], [1, 0], clamp) : 1)} />
        </Sequence>
      ))}
      <AbsoluteFill style={{backgroundColor: '#000', opacity: 1 - out}} />
    </AbsoluteFill>
  );
};
