// The edit (every shot at its frames: the M4 moves, the code shots, a stand-in for the capture), the same with each
// shot named under the picture (EditIds, for notes), the vertical cuts (Short-<id>: config/shorts.json), and the M2
// look-test compositions.
// One still: npx remotion still Edit out.png --frame=<frame from timing/map.json>. All of M2's: scripts/m2_stills.mjs.
import React from 'react';
import {Composition} from 'remotion';
import {FPS, H, TOTAL_F, W} from './config';
import {Edit, EditIds, STRIP} from './Edit';
import {CardFull, LookDemo, LookPlate, LookStill, PLATE_DEPTHS, STATES} from './LookDemo';
import {RUNS, SplitTrial, runFrames} from './SplitTrial';
import {SHORTS, SHORT_H, SHORT_W, Short} from './Shorts';

export const Root: React.FC = () => (
  <>
    <Composition id="Edit" component={Edit} width={W} height={H} fps={FPS} durationInFrames={TOTAL_F} defaultProps={{audio: true}} />
    <Composition id="EditIds" component={EditIds} width={W} height={H + STRIP} fps={FPS} durationInFrames={TOTAL_F} />
    {SHORTS.map((s) => (
      <Composition key={s.id} id={`Short-${s.id}`} component={Short} width={SHORT_W} height={SHORT_H} fps={FPS} durationInFrames={s.frames} defaultProps={{id: s.id, ids: false}} />
    ))}
    <Composition id="LookDemo" component={LookDemo} width={W} height={H} fps={FPS} durationInFrames={STATES.length} />
    <Composition id="LookPlate" component={LookPlate} width={W} height={H} fps={FPS} durationInFrames={PLATE_DEPTHS.length} />
    <Composition id="CardFull" component={CardFull} width={W} height={H} fps={FPS} durationInFrames={1} />
    <Composition id="LookStill" component={LookStill} width={W} height={H} fps={FPS} durationInFrames={1} defaultProps={{}} />
    {Object.keys(RUNS).map((r) => (
      <Composition key={r} id={`SplitTrial-${r}`} component={SplitTrial} width={W} height={H} fps={FPS} durationInFrames={runFrames(r)} defaultProps={{run: r}} />
    ))}
  </>
);
