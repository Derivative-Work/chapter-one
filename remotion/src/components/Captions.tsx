// Burned-in captions: the lines as sung, on the frames the timing map gives them (brief: within two frames of the
// map). A line holds a few frames past its last word unless the next begins. Off in the shots that carry their own
// words (config/look.json "captions.off_in_shots").
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {LOOK, MAP, SERIF, SHOTS} from '../config';

const C = LOOK.captions;
const PART: Record<string, React.CSSProperties> = {author: {}, founder: {fontWeight: 700}, engineers: {letterSpacing: 3, textTransform: 'uppercase', fontSize: C.font_px * 0.86},
  everyone: {fontWeight: 700}};
const OFF: [number, number][] = (C.off_in_shots as string[]).map((id) => [SHOTS[id].start_frame, SHOTS[id].end_frame]);

export const lineAt = (frame: number): any | null => {
  const lines = MAP.lines as any[];
  for (let i = 0; i < lines.length; i++) {
    const l = lines[i];
    const next = lines[i + 1];
    const end = Math.min(l.end_frame + C.hold_f, next ? Math.max(l.end_frame, next.start_frame) : Infinity);
    if (frame >= l.start_frame && frame < Math.max(end, l.end_frame)) {
      // two voices can overlap (an answer over a held note): the later line wins once it starts
      if (next && frame >= next.start_frame) continue;
      return l;
    }
  }
  return null;
};

export const Captions: React.FC<{frame: number}> = ({frame}) => {
  if (OFF.some(([a, b]) => frame >= a && frame < b)) return null;
  const l = lineAt(frame);
  if (!l) return null;
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: C.bottom_px}}>
      <div style={{fontFamily: SERIF, fontSize: C.font_px, color: '#fff8e8', maxWidth: C.max_width_px, textAlign: 'center', lineHeight: 1.2,
        textShadow: '0 0 6px rgba(0,0,0,0.95), 0 2px 3px rgba(0,0,0,0.9), 0 0 22px rgba(0,0,0,0.7)', ...PART[l.part]}}>{l.text}</div>
    </AbsoluteFill>
  );
};
