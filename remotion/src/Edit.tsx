// The whole edit: every shot at its frames from timing/map.json, through the look wrapper. K shots are the real
// components on placeholder art; W, O and R shots are labelled stand-ins until their renders and the capture exist.
import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame} from 'remotion';
import {MAP, STAMPS} from './config';
import {Fonts} from './Fonts';
import {ShotLook} from './components/Look';
import {DueDateCard} from './components/DueDateCard';
import {Lettering} from './components/Lettering';
import {Marginalia} from './components/Marginalia';
import {BackCover, LinerCard1, LinerCard2, Placeholder, SourcesCard, SunoHighlight} from './components/Cards';
import {Captions} from './components/Captions';

const STAMP_SHOTS = new Set((STAMPS.stamps as any[]).map((s) => s.shot));
const MARGINS = new Set(['55', '56', '57', '58', '59', '60', '61', '63']);

export const ShotBody: React.FC<{shot: any}> = ({shot}) => {
  const local = useCurrentFrame();
  const frame = local + shot.start_frame;
  const id = shot.id as string;
  if (STAMP_SHOTS.has(id)) return <DueDateCard frame={frame} focus={id} local={local} frames={shot.frames} />;
  if (['43', '44', '45', '46'].includes(id)) return <Lettering shot={id} local={local} />;
  if (MARGINS.has(id)) return <Marginalia shot={id} local={local} />;
  if (id === '78c') return <SunoHighlight local={local} shot={shot} />;
  if (id === '80') return <BackCover local={local} frames={shot.frames} />;
  if (id === '82') return <LinerCard1 local={local} />;
  if (id === '83') return <LinerCard2 local={local} />;
  if (id === '84') return <SourcesCard local={local} />;
  return <Placeholder shot={shot} />;
};

export const Edit: React.FC<{audio?: boolean}> = ({audio = true}) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      <Fonts />
      {(MAP.shots as any[]).map((s) => (
        <Sequence key={s.id} from={s.start_frame} durationInFrames={s.frames} name={`${s.id} ${s.type}`}>
          <ShotLook id={s.id} frames={s.frames}><ShotBody shot={s} /></ShotLook>
        </Sequence>
      ))}
      <Captions frame={frame} />
      {audio ? <Audio src={staticFile('gen/edit.wav')} /> : null}
    </AbsoluteFill>
  );
};
