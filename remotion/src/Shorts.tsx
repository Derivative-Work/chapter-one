// M6: the vertical cuts (config/shorts.json; human interventions 57, 58), 1080x1920, one composition each (Short-<id>).
// Each is one unbroken stretch of the edit with the edit's own sound from its first frame, and no end card:
// - the title, on one line;
// - the picture: the edit's frame without its split layout and its caption pad, enlarged to fill the Short's box, the
//   part shown set per shot (views);
// - where the Short has a card: rows of the due-date card under the picture, each stamp there from its own frame of
//   the edit, the row of the company the line is about marked;
// - the sung line on the edit's pad of paper, larger (in the margins too, whose page type is left out);
// - the track's title and the sticker's first line.
// Everything sits in the platforms' safe zone (config 'safe', y). No Short may hold 78a, 78b or 78c.
// ids: each shot named under the safe zone (shot ID, frame within the shot, edit time), for a copy sent for notes.
import React from 'react';
import {AbsoluteFill, Audio, Easing, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import shorts from '../../config/shorts.json';
import {FPS, H, LOOK, MAP, PAL, SERIF, SHOTS, SLEEVE, UNCIAL, W, clamp, smooth} from './config';
import {Edit} from './Edit';
import {Fonts} from './Fonts';
import {Captions} from './components/Captions';
import {CardRows} from './components/DueDateCard';
import {BareMargins} from './components/Marginalia';

const C = shorts as any;
export const [SHORT_W, SHORT_H] = C.size as [number, number];
const [SAFE_TOP, SAFE_BOTTOM] = C.safe as [number, number];
const CP = LOOK.captions;
const KP = (C.pad_w as number) / CP.page_w_px;
const ROW_H = C.card_row_h as number;
const HEAD_H = 74;
const PAD_H = Math.round((CP.page_h_px + 16) * KP);
const FOOT_H = 30;
const CARD_W = SHORT_W - 40;

type View = [number, number, number];
type Key = [number, number, number, number]; // share of the shot, then a view
export const SHORTS: any[] = (C.shorts as any[]).map((s) => {
  const from = SHOTS[s.from].start_frame as number;
  const to = SHOTS[s.to].end_frame as number;
  if (['78a', '78b', '78c'].some((id) => SHOTS[id].start_frame < to && SHOTS[id].end_frame > from)) throw new Error(`Short ${s.id} may not hold 78a, 78b or 78c`);
  return {...s, fromF: from, body: to - from, frames: to - from + (s.tail_f ?? 0)};
});
const shotAt = (ef: number): any => (MAP.shots as any[]).find((x) => ef >= x.start_frame && ef < x.start_frame + x.frames) ?? MAP.shots[MAP.shots.length - 1];
/** The value a per-shot table gives at a shot: its own, or the last one keyed at or before it in the edit's order. */
const keyed = (table: Record<string, any> | undefined, id: string, carry: boolean): any => {
  if (!table) return undefined;
  if (id in table || !carry) return table[id];
  const order = (MAP.shots as any[]).map((x) => x.id as string);
  const before = order.slice(0, order.indexOf(id)).reverse().find((k) => k in table);
  return before === undefined ? undefined : table[before];
};

/** The picture: the edit's frame, the part of it the shot's view names filling the box. */
const Picture: React.FC<{s: any; f: number; ef: number}> = ({s, f, ef}) => {
  const [bw, bh] = s.box as [number, number];
  const shot = shotAt(ef);
  const v = (s.views?.[shot.id] ?? [0.5, 0.5, 1]) as View | Key[];
  const moving = Array.isArray(v[0]);
  let [cx, cy, zoom] = moving ? ((v as Key[])[0].slice(1) as View) : (v as View);
  if (moving) {
    // keys: the view at shares of the shot; between two keys it eases out of the one and into the other
    const keys = v as Key[];
    const t = (ef - shot.start_frame) / Math.max(1, shot.frames - 1);
    const i = Math.max(0, Math.min(keys.length - 2, keys.findIndex((k) => k[0] > t) - 1 + (keys.every((k) => k[0] <= t) ? keys.length : 0)));
    const u = Easing.inOut(Easing.quad)(Math.min(1, Math.max(0, (t - keys[i][0]) / (keys[i + 1][0] - keys[i][0]))));
    [cx, cy, zoom] = [1, 2, 3].map((j) => keys[i][j] + (keys[i + 1][j] - keys[i][j]) * u) as View;
  }
  const k = Math.max(bw / W, bh / H) * zoom;
  const x0 = Math.min(Math.max(cx * W - bw / k / 2, 0), W - bw / k);
  const y0 = Math.min(Math.max(cy * H - bh / k / 2, 0), H - bh / k);
  const tr = `translate(${-x0 * k}px, ${-y0 * k}px) scale(${k})`;
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: bw, height: bh, overflow: 'hidden', boxShadow: '0 14px 40px rgba(0,0,0,0.55)', background: '#000'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: '0 0', transform: moving ? smooth(tr) : tr}}>
        {/* the edit, moved so that it stands at the frame this frame of the cut shows (in the tail: the last frame) */}
        <Sequence from={f - ef} layout="none">
          <BareMargins.Provider value={!!s.bare_margins}>
            <Edit audio={false} captions={false} split={false} />
          </BareMargins.Provider>
        </Sequence>
      </div>
    </div>
  );
};

export const Short: React.FC<{id: string; ids?: boolean}> = ({id, ids = false}) => {
  const f = useCurrentFrame();
  const s = SHORTS.find((x) => x.id === id);
  const ef = s.fromF + Math.min(f, s.body - 1);
  const shot = shotAt(ef);
  const [bw, bh] = s.box as [number, number];
  const cardH = s.card ? 40 + s.card.rows * ROW_H : 0;
  const block = HEAD_H + 10 + bh + (s.card ? 14 + cardH : 0) + 16 + PAD_H + 10 + FOOT_H;
  const top = SAFE_TOP + Math.max(0, Math.round((SAFE_BOTTOM - SAFE_TOP - block) / 2)); // the block stands in the middle of the safe zone
  const picTop = top + HEAD_H + 10;
  const cardTop = picTop + bh + 14;
  const padTop = picTop + bh + (s.card ? 14 + cardH : 0) + 16;
  // the card: its first row slides to the row keyed for the shot in view; the marked row comes up with its shot
  let rowTop = 0;
  if (s.card) {
    const order = (MAP.shots as any[]).map((x) => x.id as string);
    for (const k of order) {
      if (!(k in s.card.top)) continue;
      const at = SHOTS[k].start_frame as number;
      rowTop = at <= s.fromF ? s.card.top[k] : rowTop + (s.card.top[k] - rowTop) * interpolate(ef, [at, at + 12], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
    }
  }
  const mark = s.card ? ((s.card.mark[shot.id] ?? null) as string | null) : null;
  const sameBefore = mark && ef - shot.start_frame < 6 && s.card.mark[shotAt(shot.start_frame - 1).id] === mark && shot.start_frame > s.fromF;
  const markOn = mark ? (sameBefore ? 1 : interpolate(ef - shot.start_frame, [0, 5], [0, 1], clamp)) : 0;
  const IN = (s.in_f ?? C.in_f) as number;
  const OUT = (s.out_f ?? C.out_f) as number;
  const sec = Math.floor(ef / FPS);
  return (
    <AbsoluteFill style={{background: `linear-gradient(180deg, #17163a 0%, ${PAL.indigo} 38%, #1b1a44 100%)`}}>
      <Fonts />
      <div style={{position: 'absolute', left: 0, top, width: SHORT_W, height: HEAD_H, display: 'flex', alignItems: 'center', justifyContent: 'center',
        fontFamily: UNCIAL, fontSize: 60, lineHeight: 1, color: PAL.paper, whiteSpace: 'nowrap'}}>{s.title}</div>
      <div style={{position: 'absolute', left: (SHORT_W - bw) / 2, top: picTop, width: bw, height: bh}}>
        <Picture s={s} f={f} ef={ef} />
      </div>
      {s.card ? (
        <div style={{position: 'absolute', left: (SHORT_W - CARD_W) / 2, top: cardTop, width: CARD_W, height: cardH}}>
          <CardRows frame={ef} w={CARD_W} rowH={ROW_H} n={s.card.rows} top={rowTop} mark={mark} on={markOn} book={!!s.card.book} head={s.card.head} />
        </div>
      ) : null}
      {/* the sung line: the edit's pad, larger */}
      <div style={{position: 'absolute', left: (SHORT_W - C.pad_w) / 2, top: padTop, width: C.pad_w, height: PAD_H}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: '0 0',
          transform: `scale(${KP}) translate(${-(W - CP.page_w_px) / 2}px, ${-(H - CP.bottom_px - CP.page_h_px) + 4}px)`}}>
          <Captions frame={ef} margins since={s.fromF} />
        </div>
      </div>
      <div style={{position: 'absolute', left: 0, top: padTop + PAD_H + 10, width: SHORT_W, height: FOOT_H, display: 'flex', alignItems: 'center', justifyContent: 'center',
        fontFamily: SERIF, fontSize: 25, fontStyle: 'italic', color: PAL.paper, opacity: 0.72, whiteSpace: 'nowrap'}}>{`${C.foot} · ${C.foot_note}`}</div>
      {ids ? (
        <div style={{position: 'absolute', left: 0, top: SAFE_BOTTOM + 60, width: SHORT_W, textAlign: 'center', fontFamily: "'Courier Prime', monospace", fontSize: 40, color: '#f0e8d0', whiteSpace: 'pre'}}>
          {`SHOT ${shot.id}   frame ${String(ef - shot.start_frame + 1).padStart(3, ' ')} of ${shot.frames}   ${Math.floor(sec / 60)}m${String(sec % 60).padStart(2, '0')}s`}
        </div>
      ) : null}
      <Audio src={staticFile('gen/edit.wav')} startFrom={s.fromF}
        volume={(t) => Math.min(interpolate(t, [0, IN], [0, 1], clamp), interpolate(t, [s.frames - OUT, s.frames - 1], [1, 0], clamp))} />
    </AbsoluteFill>
  );
};
