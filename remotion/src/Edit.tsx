// The whole edit: every shot at its frames from timing/map.json, through the look wrapper. W and O shots are their
// M4 moves (scripts/m5_stage.py puts them in public/gen/shots/); K shots are the code components; the capture (78b,
// under 78c's highlight) is the human's recording of the Suno page (config/capture.json).
// The stamp shots of a run (config/split.json; human interventions 37, 39; decisions 45): the picture is pushed to the
// left and holds its last frame with a slow drift, and the due-date card lies at the right; each stamp lands there
// while the wonder it names is still on screen. The card comes in with the run's first stamp and leaves when the
// shot after the run begins. The last stamp (81) is the card alone.
import React from 'react';
import {AbsoluteFill, Audio, Easing, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {CAPTURE, FPS, H, LOOK, MAP, SERIF, SHOTS, SLEEVE, SPLIT, STAMPS, W, clamp, smooth} from './config';
import {Fonts} from './Fonts';
import {Look, lookAt} from './components/Look';
import {DueDateCard, SIDE} from './components/DueDateCard';
import {Lettering} from './components/Lettering';
import {Marginalia} from './components/Marginalia';
import {BackCover, Capture, LinerCard1, LinerCard2, LinerCard3, Placeholder, SeriesCard} from './components/Cards';
import {Captions} from './components/Captions';

const STAMP_SHOTS = new Set((STAMPS.stamps as any[]).map((s) => s.shot));
const MARGINS = new Set(['55', '56', '57', '58', '59', '60', '61', '63']);
const MOVE = SPLIT.move_f as number; // frames the slide takes
const PUSH = Math.round((W - SIDE.left) / 2); // the picture's middle comes to the middle of what the card leaves clear
const DISSOLVE = SPLIT.dissolve_in as Record<string, number>;

type Run = {cardIn: number; cardOut: number; stamps: string[]};
const RUNS: Run[] = (SPLIT.runs as any[]).map((r) => {
  const stamps = (r.pictures as [string, string | null][]).map((p) => p[1]).filter(Boolean) as string[];
  return {cardIn: SHOTS[stamps[0]].start_frame, cardOut: SHOTS[r.after].start_frame, stamps};
});
/** stamp shot -> the picture that carries on beside it */
const PICTURE_OF: Record<string, string> = Object.fromEntries(
  (SPLIT.runs as any[]).flatMap((r) => (r.pictures as [string, string | null][]).filter((p) => p[1]).map((p) => [p[1], p[0]])));
const slide = {...clamp, easing: Easing.inOut(Easing.cubic)};
/** How far the split is on at an edit frame: 0 the picture alone, 1 the card beside it. */
export const splitOn = (frame: number): number =>
  RUNS.reduce((a, r) => a + interpolate(frame, [r.cardIn, r.cardIn + MOVE], [0, 1], slide) - interpolate(frame, [r.cardOut, r.cardOut + MOVE], [0, 1], slide), 0);

/** A W or O shot's picture from frame `from` of its staged move; held: the last frame, not dead still. */
const Picture: React.FC<{id: string; from?: number; held?: boolean}> = ({id, from = 0, held = false}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{transform: held ? smooth(`scale(${1 + (SPLIT.drift_per_f as number) * f})`) : undefined}}>
      <OffthreadVideo src={staticFile(`gen/shots/s${id}.mp4`)} muted startFrom={from} style={{width: W, height: H}} />
    </AbsoluteFill>
  );
};

export const ShotBody: React.FC<{shot: any}> = ({shot}) => {
  const local = useCurrentFrame();
  const frame = local + shot.start_frame;
  const id = shot.id as string;
  if (shot.type === 'W' || shot.type === 'O') return <Picture id={id} />;
  if (PICTURE_OF[id]) return <Picture id={PICTURE_OF[id]} from={SHOTS[PICTURE_OF[id]].frames} held />;
  if (STAMP_SHOTS.has(id)) return <DueDateCard frame={frame} focus={id} local={local} frames={shot.frames} />;
  if (['43', '44', '45'].includes(id)) return <Lettering shot={id} local={local} />;
  if (MARGINS.has(id)) return <Marginalia shot={id} local={local} />;
  if (id === '78b' || id === '78c') return <Capture shot={id} local={local} frames={shot.frames} />;
  if (id === '80') return <BackCover local={local} frames={shot.frames} />;
  if (id === '82') return <LinerCard1 local={local} />;
  if (id === '83') return <LinerCard2 local={local} />;
  if (id === '83a') return <LinerCard3 local={local} />;
  if (id === '85') return <SeriesCard local={local} />;
  return <Placeholder shot={shot} />;
};

/** One shot in the frame: its look, its place (pushed left while a card lies beside it), its dissolve in. */
const ShotFrame: React.FC<{shot: any; split: boolean}> = ({shot, split}) => {
  const local = useCurrentFrame();
  const id = shot.id as string;
  const on = split ? splitOn(local + shot.start_frame) : 0;
  const pic = PICTURE_OF[id];
  // beside the card the picture keeps the look it ended on; past its own end (under a dissolve) a shot keeps its last look
  const state = pic ? lookAt(pic, SHOTS[pic].frames - 1, SHOTS[pic].frames) : lookAt(id, Math.min(local, shot.frames - 1), shot.frames);
  const opacity = DISSOLVE[id] ? interpolate(local, [0, DISSOLVE[id]], [0, 1], clamp) : 1;
  return (
    <AbsoluteFill style={{opacity, transform: on > 0 ? `translateX(${-PUSH * on}px)` : undefined}}>
      <Look state={state}><ShotBody shot={shot} /></Look>
    </AbsoluteFill>
  );
};

/** The due-date card beside the picture, through one run of stamps. */
const CardBeside: React.FC<{run: Run}> = ({run}) => {
  const frame = useCurrentFrame() + run.cardIn;
  const on = splitOn(frame);
  const focus = [...run.stamps].reverse().find((k) => frame >= SHOTS[k].start_frame) ?? run.stamps[0];
  if (on <= 0) return null;
  return (
    <AbsoluteFill style={{transform: `translateX(${(W - SIDE.left + 40) * (1 - on)}px)`}}>
      {/* the card's sleeve stands over the picture: its shade on the picture's edge */}
      <div style={{position: 'absolute', left: SIDE.left - 30, top: 0, width: 30, height: H, background: 'linear-gradient(90deg, rgba(0,0,0,0), rgba(0,0,0,0.5))'}} />
      <AbsoluteFill style={{clipPath: `inset(0px 0px 0px ${SIDE.left}px)`}}>
        <Look state={lookAt(focus, 0, 1)}>
          <DueDateCard frame={frame} focus={focus} local={frame - SHOTS[focus].start_frame} frames={SHOTS[focus].frames} side />
        </Look>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

/** 78a: the caption that glosses the etching's first word (config/sleeve.json), in the captions' own type. */
const Gloss: React.FC<{frame: number}> = ({frame}) => {
  const s = SHOTS['78a'];
  const G = SPLIT.gloss_78a;
  const local = frame - s.start_frame;
  if (local < G.from_f || local >= G.to_f) return null;
  const C = LOOK.captions;
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: C.bottom_px, opacity: interpolate(local, [G.from_f, G.from_f + G.in_f, G.to_f - G.in_f, G.to_f], [0, 1, 1, 0], clamp)}}>
      <div style={{fontFamily: SERIF, fontSize: C.font_px, color: '#fff8e8', fontStyle: 'italic', textAlign: 'center',
        textShadow: '0 0 6px rgba(0,0,0,0.95), 0 2px 3px rgba(0,0,0,0.9), 0 0 22px rgba(0,0,0,0.7)'}}>{SLEEVE.etching_78a.caption}</div>
    </AbsoluteFill>
  );
};

/** 78c: what the two lit phrases mean (config/sleeve.json caption_78c; M7: Gemini 7), in the gloss's type, from the
 * first phrase's lighting to the shot's end. */
const Skipped: React.FC<{frame: number}> = ({frame}) => {
  const s = SHOTS['78c'];
  const local = frame - s.start_frame;
  const from = Math.min(...(CAPTURE.phrases as any[]).map((p) => p.at_f as number));
  if (local < from || local >= s.frames) return null;
  const C = LOOK.captions;
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: C.bottom_px, opacity: interpolate(local, [from, from + 6], [0, 1], clamp)}}>
      <div style={{fontFamily: SERIF, fontSize: C.font_px, color: '#fff8e8', fontStyle: 'italic', textAlign: 'center',
        textShadow: '0 0 6px rgba(0,0,0,0.95), 0 2px 3px rgba(0,0,0,0.9), 0 0 22px rgba(0,0,0,0.7)'}}>{SLEEVE.caption_78c}</div>
    </AbsoluteFill>
  );
};

/** split: the stamp shots' split layout (off in the vertical cuts, which lay the card under the picture: Shorts.tsx). */
export const Edit: React.FC<{audio?: boolean; captions?: boolean; split?: boolean}> = ({audio = true, captions = true, split = true}) => {
  const frame = useCurrentFrame();
  const shots = MAP.shots as any[];
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Fonts />
      {shots.map((s, i) => {
        // a shot stays under the one that dissolves in over it
        const tail = i + 1 < shots.length ? DISSOLVE[shots[i + 1].id] ?? 0 : 0;
        return (
          <Sequence key={s.id} from={s.start_frame} durationInFrames={s.frames + tail} name={`${s.id} ${s.type}`}>
            <ShotFrame shot={s} split={split} />
          </Sequence>
        );
      })}
      {(split ? RUNS : []).map((r) => (
        <Sequence key={r.cardIn} from={r.cardIn} durationInFrames={r.cardOut + MOVE - r.cardIn} name={`card beside ${r.stamps.join(' ')}`}>
          <CardBeside run={r} />
        </Sequence>
      ))}
      {/* the vertical cuts (Shorts.tsx) set the sung line under the picture, larger */}
      {captions ? <Captions frame={frame} beside={splitOn(frame)} /> : null}
      <Gloss frame={frame} />
      <Skipped frame={frame} />
      {/* the picture goes down with the room tone over the edit's last second */}
      <AbsoluteFill style={{backgroundColor: '#000', opacity: interpolate(frame, [MAP.frames - 24, MAP.frames - 1], [0, 1], clamp)}} />
      {audio ? <Audio src={staticFile('gen/edit.wav')} /> : null}
    </AbsoluteFill>
  );
};

/** The edit with each shot named under the picture (shot ID, frame within the shot, edit time), for notes (human interventions 34). */
export const STRIP = 72;
export const EditIds: React.FC = () => {
  const frame = useCurrentFrame();
  const s = (MAP.shots as any[]).find((x) => frame >= x.start_frame && frame < x.start_frame + x.frames) ?? MAP.shots[MAP.shots.length - 1];
  const sec = Math.floor(frame / FPS);
  const what = PICTURE_OF[s.id] ? `K: the stamp beside shot ${PICTURE_OF[s.id]}'s picture` : s.type;
  return (
    <AbsoluteFill style={{backgroundColor: '#14131a'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, overflow: 'hidden'}}><Edit /></div>
      <div style={{position: 'absolute', left: 28, top: H + 12, fontFamily: "'Courier Prime', monospace", fontSize: 40, color: '#f0e8d0', whiteSpace: 'pre'}}>
        {`SHOT ${s.id}   frame ${String(frame - s.start_frame + 1).padStart(3, ' ')} of ${s.frames}   ${Math.floor(sec / 60)}m${String(sec % 60).padStart(2, '0')}s   ${what}`}
      </div>
    </AbsoluteFill>
  );
};
