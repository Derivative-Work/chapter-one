// After Sitting On It's Fonts.tsx (same author, MIT): load the faces, hold the render. Sources: public/fonts/SOURCES.md.
import React, {useEffect, useState} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';

const FACES: [string, string, string][] = [
  ['Old Standard TT', 'fonts/OldStandard-Regular.ttf', '400'],
  ['Old Standard TT', 'fonts/OldStandard-Bold.ttf', '700'],
  ['Special Elite', 'fonts/SpecialElite-Regular.ttf', '400'],
  ['Courier Prime', 'fonts/CourierPrime-Regular.ttf', '400'],
  ['Courier Prime', 'fonts/CourierPrime-Bold.ttf', '700'],
  ['Uncial Antiqua', 'fonts/UncialAntiqua-Regular.ttf', '400'],
  ['Inter', 'fonts/Inter-VF.ttf', '100 900'],
];

let ready: Promise<void> | null = null;
export const fontsReady = (): Promise<void> => (ready ??= Promise.all(FACES.map(([family, file, weight]) =>
  new FontFace(family, `url(${staticFile(file)})`, {weight}).load().then((f) => { document.fonts.add(f); })))
  .then(() => undefined));

export const Fonts: React.FC = () => {
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    fontsReady().then(() => continueRender(handle)).catch((e) => { console.error(e); continueRender(handle); });
  }, [handle]);
  return null;
};
