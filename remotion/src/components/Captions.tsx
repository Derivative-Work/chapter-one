// Captions: the lines as sung, on the frames the timing map gives them (brief: within two frames of the map), each
// on a page of a small pad of paper at the foot of the frame, in ink; the page is turned for the next line (human
// interventions 43: "burned captions are hard to read -- let's see about making this look like it's on a page
// that's turned for the next line"). Within a sung passage a line stays on its page until the next line begins and
// the page turns; where the singing stops for longer than captions.passage_gap_f the pad leaves, and comes back with
// the next line. Off in the shots that carry their own words (config/look.json "captions.off_in_shots"; the
// margins set their lines as the book's own text).
import React from 'react';
import {AbsoluteFill, Easing, interpolate} from 'remotion';
import {LOOK, MAP, PAL, SERIF, SHOTS, W, clamp} from '../config';
import {SIDE} from './DueDateCard';

const C = LOOK.captions;
const PART: Record<string, React.CSSProperties> = {author: {}, founder: {fontWeight: 700}, engineers: {letterSpacing: 3, textTransform: 'uppercase', fontSize: C.font_px * 0.86},
  everyone: {fontWeight: 700}};
/** The margins, whose lines are the page's own type in the edit; a vertical cut leaves that type out and sets them on the pad (Shorts.tsx). */
export const MARGIN_SHOTS = ['55', '56', '57', '58', '59', '60', '61', '63'];
const spans = (ids: string[]): [number, number][] => ids.map((id) => [SHOTS[id].start_frame, SHOTS[id].end_frame]);
const OFF = spans(C.off_in_shots as string[]);
const OFF_BARE = spans((C.off_in_shots as string[]).filter((id) => !MARGIN_SHOTS.includes(id)));
const offIn = (OFF: [number, number][], frame: number) => OFF.some(([a, b]) => frame >= a && frame < b);
const TURN = C.turn_f as number; // frames a page takes to turn
const LEAD = C.turn_lead_f as number; // the turn starts this many frames before the next line, so the line is in view on its frame
const INOUT = C.in_out_f as number;

type Page = {line: any; from: number; to: number; turns: boolean; first: boolean};
/** Each line's page: from its first frame to the frame the next page takes over (turns) or the pad leaves. */
const pages = (OFF: [number, number][]): Page[] => {
  const lines = (MAP.lines as any[]).filter((l) => !offIn(OFF, l.start_frame));
  return lines.map((l, i) => {
    const next = lines[i + 1];
    const prev = lines[i - 1];
    // two voices can overlap (an answer over a held note): the later line takes the pad once it starts
    const joined = (a: any, b: any) => !!a && !!b && b.start_frame - a.end_frame <= C.passage_gap_f && !OFF.some(([s]) => s > a.start_frame && s <= b.start_frame);
    const turns = joined(l, next);
    return {line: l, from: l.start_frame, to: turns ? next.start_frame : l.end_frame + C.hold_f, turns, first: !joined(prev, l)};
  });
};
const PAGES_EDIT = pages(OFF);
const PAGES_BARE = pages(OFF_BARE);

export const lineAt = (frame: number): any | null => PAGES_EDIT.find((p) => frame >= p.from && frame < p.to)?.line ?? null;

const Sheet: React.FC<{line: any | null; w: number; h: number; style?: React.CSSProperties; shade?: number}> = ({line, w, h, style, shade = 0}) => (
  <div style={{position: 'absolute', left: 0, top: 0, width: w, height: h, display: 'flex', alignItems: 'center', justifyContent: 'center',
    background: `linear-gradient(180deg, ${PAL.paper} 0%, ${PAL.paper_shade} 100%)`, borderRadius: 3, overflow: 'hidden', ...style}}>
    {line ? (
      <div style={{fontFamily: SERIF, fontSize: C.font_px, color: PAL.ink, textAlign: 'center', lineHeight: 1.12, padding: '0 36px', ...PART[line.part]}}>{line.text}</div>
    ) : null}
    {/* the pad's binding, at the left */}
    <div style={{position: 'absolute', left: 0, top: 0, width: 16, height: h, background: 'linear-gradient(90deg, rgba(90,60,30,0.38), rgba(90,60,30,0))'}} />
    {shade > 0 ? <div style={{position: 'absolute', left: 0, top: 0, width: w, height: h, background: '#2b1c10', opacity: shade}} /> : null}
  </div>
);

const N = 14; // the strips a turning page is bent in
/** The page being turned (human interventions 46: "make the paper those captions are on bend, like a book when its
 * pages are turned"): it swings over about the binding at its left and bends as paper does, its free edge lifting
 * first and trailing behind at the end; past upright it shows its blank back, and it is gone before it would lie on
 * the picture. Strips, each hinged on the one before, so the bend is a true curve in depth. */
const Turning: React.FC<{line: any; w: number; h: number; t: number}> = ({line, w, h, t}) => {
  const spine = -150 * (t * t * (3 - 2 * t));
  const bend = -C.bend_deg * Math.sin(2 * Math.PI * t) * (t < 0.5 ? 1 : 0.7); // the free edge leads, then trails
  const at = (i: number) => spine + bend * Math.pow(i / (N - 1), 1.5);
  const fade = interpolate(t, [0.5, 0.8], [1, 0], clamp);
  const sw = w / N;
  const strip = (i: number): React.ReactNode => {
    const a = at(i);
    const back = a < -82;
    return (
      <div key={i} style={{position: 'absolute', left: i ? sw : 0, top: 0, width: sw, height: h, transformStyle: 'preserve-3d', transformOrigin: '0% 50%',
        transform: `rotateY(${a - (i ? at(i - 1) : 0)}deg)`}}>
        <div style={{position: 'absolute', left: 0, top: 0, width: sw + (fade < 1 ? 0 : 0.6), height: h, overflow: 'hidden', opacity: fade}}>
          {back ? <div style={{position: 'absolute', left: 0, top: 0, width: sw + 1, height: h, background: PAL.paper_shade}} />
            : <Sheet line={line} w={w} h={h} style={{left: -i * sw}} />}
          <div style={{position: 'absolute', left: 0, top: 0, width: sw + 1, height: h, background: '#2b1c10', opacity: back ? 0.12 : 0.3 * Math.abs(Math.sin((a * Math.PI) / 180))}} />
        </div>
        {i < N - 1 ? strip(i + 1) : null}
      </div>
    );
  };
  return <div style={{position: 'absolute', left: 0, top: 0, width: w, height: h, transformStyle: 'preserve-3d'}}>{strip(0)}</div>;
};

/** margins: the margins' lines too (a vertical cut). since: the edit frame a cut begins on. beside: how far the due-date card lies beside the picture (0 to 1); the pad then sits under the picture, clear of the card. */
export const Captions: React.FC<{frame: number; beside?: number; margins?: boolean; since?: number}> = ({frame, beside = 0, margins = false, since}) => {
  const PAGES = margins ? PAGES_BARE : PAGES_EDIT;
  if (offIn(margins ? OFF_BARE : OFF, frame)) return null;
  // the page in view, and the one turning away over it (the page before, for TURN frames from LEAD before this one's line)
  const k = PAGES.findIndex((p) => frame >= p.from - (p.first ? 3 : LEAD) && frame < p.to - (p.turns ? LEAD : 0) + (p.turns ? 0 : INOUT));
  if (k < 0) return null;
  const p = PAGES[k];
  // a cut that begins at `since` (a vertical cut) knows nothing of the line before it: its first page lies there, plain
  const fresh = since !== undefined && p.from - 3 <= since + 1;
  const prev = !p.first && !fresh ? PAGES[k - 1] : null;
  const t0 = p.from - LEAD;
  const turn = prev ? interpolate(frame, [t0, t0 + TURN], [0, 1], clamp) : 1;
  const enter = fresh ? 1 : p.first ? interpolate(frame, [p.from - 3, p.from - 3 + INOUT], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)}) : 1; // nearly there on the line's own frame
  const leave = !p.turns ? interpolate(frame, [p.to, p.to + INOUT], [0, 1], {...clamp, easing: Easing.in(Easing.cubic)}) : 0;
  const w = C.page_w_px + (SIDE.left - 88 - C.page_w_px) * beside;
  const h = C.page_h_px + (C.page_h_split_px - C.page_h_px) * beside;
  const x = (W - w) / 2 - ((W - SIDE.left) / 2) * beside;
  const y = LOOK.frame.height - C.bottom_px - h + 40 * (1 - enter) + 40 * leave;
  return (
    <AbsoluteFill style={{opacity: Math.min(enter, 1 - leave)}}>
      <div style={{position: 'absolute', left: x, top: y, width: w, height: h, perspective: 2600, perspectiveOrigin: '50% 320%'}}>
        {/* the pad: the edges of the pages under the top one, and its shadow on the picture */}
        <div style={{position: 'absolute', left: 5, top: 6, width: w, height: h, background: '#c9b88f', borderRadius: 3, boxShadow: '0 8px 22px rgba(0,0,0,0.6), 0 0 3px rgba(0,0,0,0.5)'}} />
        <div style={{position: 'absolute', left: 2.5, top: 3, width: w, height: h, background: '#dccba4', borderRadius: 3}} />
        <Sheet line={p.line} w={w} h={h} shade={turn < 1 ? 0.22 * (1 - turn) : 0} />
        {prev && turn < 1 ? <Turning line={prev.line} w={w} h={h} t={turn} /> : null}
      </div>
    </AbsoluteFill>
  );
};
