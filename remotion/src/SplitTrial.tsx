// A trial for the stamp shots (human interventions 37: "let's try a version where the shot is pushed to the left and
// the card goes on top to the right so that both are visible"): instead of cutting away to the due-date card, the
// picture slides left and the card comes in over its right side on a strip of its sleeve; the stamp lands there while
// the wonder it names is still on screen. Through a run of stamps (11 to 17) the card stays, and the pictures cut
// beside it; it leaves when the run is over. Each picture is its shot's move (scripts/split_trial.sh copies them to
// public/gen/trial/), held on its last frame with a slow drift while its stamp lands: the moves were rendered to their
// cuts, and longer ones are for M5 if the layout is kept.
import React from 'react';
import {AbsoluteFill, Audio, Easing, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {H, SHOTS, STAMPS, W, clamp} from './config';
import {Fonts} from './Fonts';
import {DueDateCard, SIDE} from './components/DueDateCard';

// run: the pictures in order (each with the stamp shot that follows it, if any), and the shot after the run
export const RUNS: Record<string, {pics: [string, string | null][]; after: string}> = {
  a: {pics: [['10', '11'], ['12', '13'], ['14', '15'], ['16', '17']], after: '18'},
  b: {pics: [['29', null], ['30', '31']], after: '32'},
};
const TAIL = 30; // frames of the shot after the run, to see the card leave
const PUSH = Math.round((W - SIDE.left) / 2); // the picture's middle comes to the middle of what the card leaves clear
const MOVE = 9; // frames the slide takes
export const runFrames = (id: string): number => SHOTS[RUNS[id].after].start_frame + TAIL - SHOTS[RUNS[id].pics[0][0]].start_frame;

const Picture: React.FC<{shot: string; frames: number; own: number}> = ({shot, frames, own}) => {
  const f = useCurrentFrame();
  const drift = 1 + 0.00022 * Math.max(0, f - own); // the held frame is not dead still
  return (
    <AbsoluteFill style={{transform: `scale(${drift})`}}>
      <OffthreadVideo src={staticFile(`gen/trial/s${shot}.mp4`)} muted style={{width: W, height: H}} endAt={frames} />
    </AbsoluteFill>
  );
};

export const SplitTrial: React.FC<{run: string}> = ({run}) => {
  const local = useCurrentFrame();
  const R = RUNS[run];
  const f0 = SHOTS[R.pics[0][0]].start_frame as number;
  const frame = local + f0;
  const firstStamp = R.pics.find((p) => p[1])![1] as string;
  const cardIn = SHOTS[firstStamp].start_frame as number;
  const cardOut = SHOTS[R.after].start_frame as number;
  const ease = {...clamp, easing: Easing.inOut(Easing.cubic)};
  const on = interpolate(frame, [cardIn, cardIn + MOVE], [0, 1], ease) - interpolate(frame, [cardOut, cardOut + MOVE], [0, 1], ease);
  const stampShots = (STAMPS.stamps as any[]).map((s) => s.shot as string);
  const focus = [...R.pics].reverse().map((p) => p[1]).find((k) => k && frame >= SHOTS[k].start_frame && stampShots.includes(k)) ?? firstStamp;
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Fonts />
      <AbsoluteFill style={{transform: `translateX(${-PUSH * on}px)`}}>
        {R.pics.map(([w, k]) => {
          const s = SHOTS[w];
          const dur = s.frames + (k ? SHOTS[k].frames : 0);
          return (
            <Sequence key={w} from={s.start_frame - f0} durationInFrames={dur} name={`picture ${w}`}>
              <Picture shot={w} frames={dur} own={s.frames} />
            </Sequence>
          );
        })}
        <Sequence from={cardOut - f0} durationInFrames={TAIL} name={`picture ${R.after}`}>
          <Picture shot={R.after} frames={TAIL} own={TAIL} />
        </Sequence>
      </AbsoluteFill>
      {on > 0 ? (
        <AbsoluteFill style={{transform: `translateX(${(W - SIDE.left + 40) * (1 - on)}px)`}}>
          <DueDateCard frame={frame} focus={focus} local={frame - SHOTS[focus].start_frame} frames={SHOTS[focus].frames} side />
        </AbsoluteFill>
      ) : null}
      <Audio src={staticFile('gen/edit.wav')} startFrom={f0} />
    </AbsoluteFill>
  );
};
