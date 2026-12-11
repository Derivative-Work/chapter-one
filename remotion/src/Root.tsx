// The edit (every shot at its frames, K shots real, the rest stand-ins) and the M2 look-test compositions.
// One still: npx remotion still Edit out.png --frame=<frame from timing/map.json>. All of M2's: scripts/m2_stills.mjs.
import React from 'react';
import {Composition} from 'remotion';
import {FPS, H, TOTAL_F, W} from './config';
import {Edit} from './Edit';
import {CardFull, LookDemo, LookPlate, PLATE_DEPTHS, STATES} from './LookDemo';
import {RUNS, SplitTrial, runFrames} from './SplitTrial';

export const Root: React.FC = () => (
  <>
    <Composition id="Edit" component={Edit} width={W} height={H} fps={FPS} durationInFrames={TOTAL_F} defaultProps={{audio: true}} />
    <Composition id="LookDemo" component={LookDemo} width={W} height={H} fps={FPS} durationInFrames={STATES.length} />
    <Composition id="LookPlate" component={LookPlate} width={W} height={H} fps={FPS} durationInFrames={PLATE_DEPTHS.length} />
    <Composition id="CardFull" component={CardFull} width={W} height={H} fps={FPS} durationInFrames={1} />
    {Object.keys(RUNS).map((r) => (
      <Composition key={r} id={`SplitTrial-${r}`} component={SplitTrial} width={W} height={H} fps={FPS} durationInFrames={runFrames(r)} defaultProps={{run: r}} />
    ))}
  </>
);
