// The margins (shots 55-61, 63): flat SVG line art that draws itself on, on the book's page (brief: 'The marginalia
// stay flat'). The drawings are M2 placeholders, original and simple, to prove the draw-on; the page's text block is
// blank rules, since no word is painted. Each stroke is a path drawn from 0 to 1 over its own span of the shot.
import React from 'react';
import {AbsoluteFill, interpolate, Easing} from 'remotion';
import {H, PAL, SHOTS, W, clamp, seed} from '../config';
import {hash} from '../rand';

type Stroke = {d: string; from: number; to: number; w?: number; fill?: string};
const circ = (x: number, y: number, r: number) => `M${x - r} ${y} a${r} ${r} 0 1 0 ${2 * r} 0 a${r} ${r} 0 1 0 ${-2 * r} 0`;
const ell = (x: number, y: number, rx: number, ry: number) => `M${x - rx} ${y} a${rx} ${ry} 0 1 0 ${2 * rx} 0 a${rx} ${ry} 0 1 0 ${-2 * rx} 0`;
/** Spread strokes evenly over [a, b] of the shot, each overlapping the next a little. */
const seq = (ds: (string | [string, number])[], a: number, b: number): Stroke[] => {
  const n = ds.length;
  const step = (b - a) / n;
  return ds.map((d, i) => ({d: typeof d === 'string' ? d : d[0], w: typeof d === 'string' ? undefined : d[1], from: a + i * step, to: a + (i + 1.6) * step}));
};

/** One path, drawn on by p in 0..1 (negative: drawn off again from the end). */
export const Draw: React.FC<{d: string; p: number; w?: number; color?: string}> = ({d, p, w = 4, color = PAL.ink}) =>
  p <= 0 ? null : (
    <path d={d} pathLength={1} fill="none" stroke={color} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round"
      strokeDasharray="1 1" strokeDashoffset={1 - Math.min(1, p)} />
  );

const Strokes: React.FC<{strokes: Stroke[]; t: number; undo?: [number, number]}> = ({strokes, t, undo}) => (
  <>
    {strokes.map((s, i) => {
      let p = interpolate(t, [s.from, s.to], [0, 1], {...clamp, easing: Easing.inOut(Easing.quad)});
      if (undo) p *= 1 - interpolate(t, [undo[0] + (undo[1] - undo[0]) * (i / strokes.length) * 0.6, undo[1]], [0, 1], clamp);
      return <Draw key={i} d={s.d} p={p} w={s.w} />;
    })}
  </>
);

// The drawings, in a 600 x 900 margin box.
const AUTHOR = ['M70 640 L530 640', 'M100 640 L100 830', 'M500 640 L500 830', circ(290, 400, 40),
  'M225 640 C225 520 255 455 290 448 C325 455 355 520 355 640', 'M235 612 L290 596 L345 612', 'M290 596 L290 622',
  'M455 640 L455 480 L415 450', 'M385 452 L445 452 L428 418 L402 418 Z', ['M395 470 L380 500 M415 472 L415 505 M435 470 L450 500', 2.5]] as (string | [string, number])[];
const FOUNDER = [circ(300, 320, 44), 'M245 780 L262 470 C268 395 332 395 338 470 L355 780', 'M266 500 L226 566 L300 590',
  'M334 500 L374 566 L300 590', 'M250 548 L300 566 L350 548 L350 596 L300 614 L250 596 Z', 'M300 566 L300 614',
  ['M284 334 Q300 352 318 334', 3], 'M245 780 L215 800 M355 780 L385 800'] as (string | [string, number])[];
const BEAST = ['M150 650 C100 500 180 380 300 370 C430 360 500 480 460 640 C520 700 480 780 420 760 C400 820 330 800 320 760 C290 820 220 810 220 750 C160 790 110 720 150 650 Z',
  ell(305, 490, 56, 72), 'M460 560 C545 520 565 440 520 380 C505 360 480 372 492 392', 'M160 560 C75 540 55 450 100 400 C115 382 138 396 126 414',
  'M250 380 C235 320 260 280 300 300', 'M350 372 C372 318 420 300 440 340',
  ['M190 640 L215 620 M215 660 L240 640 M370 650 L395 630 M395 670 L420 650 M270 690 L295 670 M300 720 L325 700', 2.5]] as (string | [string, number])[];
const GEAR = (x: number, y: number, r: number) => [circ(x, y, r), circ(x, y, r * 0.22),
  ...Array.from({length: 8}, (_, i) => { const a = (i / 8) * Math.PI * 2; return `M${x + Math.cos(a) * r * 0.22} ${y + Math.sin(a) * r * 0.22} L${x + Math.cos(a) * r} ${y + Math.sin(a) * r}`; })];
const MILL = ['M170 250 L430 250 L350 400 L250 400 Z', ...GEAR(230, 500, 105), ...GEAR(390, 520, 90), 'M90 640 L510 640 L540 700 L60 700 Z',
  // the painted world going in: a hill, two roofs, a tree
  'M190 235 C230 170 280 170 320 235', 'M330 235 L330 195 L355 172 L380 195 L380 235', 'M395 235 L395 205 L412 190 L429 205 L429 235',
  'M250 180 L250 150 M236 150 C236 126 264 126 264 150 Z'] as string[];
const ROADMAP = ['M60 640 L545 640', 'M522 620 L548 640 L522 660', 'M60 600 L180 540 L300 470 L420 370 L530 250', 'M500 252 L532 248 L524 280',
  'M165 640 L180 622 L195 640 L180 658 Z', 'M285 640 L300 622 L315 640 L300 658 Z', 'M405 640 L420 622 L435 640 L420 658 Z',
  'M120 700 L240 700 L240 760 L120 760 Z', 'M260 700 L380 700 L380 760 L260 760 Z', 'M400 700 L520 700 L520 760 L400 760 Z',
  ['M140 730 L152 742 L174 718 M280 730 L292 742 L314 718 M420 730 L432 742 L454 718', 3]] as (string | [string, number])[];
const FLOURISH = ['M300 820 C300 700 360 640 420 660 C470 680 450 750 400 740 C370 732 372 700 396 698',
  'M300 820 C300 680 230 610 170 632 C122 652 140 724 190 712 C220 704 218 672 196 670', 'M300 640 C300 560 300 480 300 420',
  'M300 520 C340 500 360 470 356 440', 'M300 560 C260 540 240 510 244 480', ['M300 400 L310 380 L300 360 L290 380 Z', 3]] as (string | [string, number])[];

const Page: React.FC<{children: React.ReactNode; cam: {x: number; y: number; s: number}; spread?: boolean}> = ({children, cam, spread}) => (
  <AbsoluteFill style={{backgroundColor: '#2a211a'}}>
    <svg width={0} height={0} style={{position: 'absolute'}}>
      <defs>
        <filter id="marg-ink" x="-5%" y="-5%" width="110%" height="110%">
          <feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves={2} seed={seed('marginalia')} result="n" />
          <feDisplacementMap in="SourceGraphic" in2="n" scale={5} />
        </filter>
      </defs>
    </svg>
    <AbsoluteFill style={{transform: `translate(${cam.x}px, ${cam.y}px) scale(${cam.s})`, transformOrigin: '50% 50%'}}>
      <div style={{position: 'absolute', left: spread ? 60 : -500, top: -80, width: spread ? W - 120 : W + 420, height: H + 160,
        background: `linear-gradient(90deg, ${PAL.paper_shade} 0%, ${PAL.paper} 12%, ${PAL.paper} 86%, ${PAL.paper_shade} 100%)`, boxShadow: '0 0 40px rgba(0,0,0,0.6)'}} />
      {children}
    </AbsoluteFill>
  </AbsoluteFill>
);

/** The page's text block: blank rules, where the chapter's words would be. */
const TextBlock: React.FC<{x: number; y: number; w: number; h: number; k?: number}> = ({x, y, w, h, k = 0}) => (
  <svg style={{position: 'absolute', left: x, top: y}} width={w} height={h}>
    {Array.from({length: Math.floor(h / 38)}, (_, i) => (
      <rect key={i} x={0} y={i * 38 + 12} width={w * (i % 7 === 6 ? 0.55 + 0.3 * hash(seed('marginalia'), 9 + k, i) : 1)} height={9} fill="#8d7a5e" opacity={0.2} />
    ))}
  </svg>
);

const Margin: React.FC<{x?: number; children: React.ReactNode}> = ({x = 1180, children}) => (
  <svg style={{position: 'absolute', left: x, top: 90, overflow: 'visible'}} width={600} height={900} viewBox="0 0 600 900">
    <g filter="url(#marg-ink)">{children}</g>
  </svg>
);

export const Marginalia: React.FC<{shot: string; local: number}> = ({shot, local}) => {
  const frames = SHOTS[shot].frames as number;
  const t = local / frames;
  const glide = {x: interpolate(t, [0, 1], [30, -30]), y: 0, s: interpolate(t, [0, 1], [1.02, 1.07])};
  if (shot === '55') {
    // black, then the edge of a page
    const p = interpolate(local, [frames * 0.45, frames], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
    return (
      <AbsoluteFill style={{backgroundColor: '#000'}}>
        <div style={{position: 'absolute', left: W - p * 520, top: -40, width: 900, height: H + 80, opacity: p,
          background: `linear-gradient(90deg, ${PAL.paper_shade}, ${PAL.paper} 14%)`, boxShadow: '-30px 0 60px rgba(0,0,0,0.8)'}} />
      </AbsoluteFill>
    );
  }
  if (shot === '60') {
    // the beast along every margin of a spread: a tendril round both pages, with blank faces along it
    const pts = (x0: number, y0: number, x1: number, y1: number) => {
      let d = `M${x0 + 20} ${y0 + 20}`;
      const seg = (ax: number, ay: number, bx: number, by: number, n: number) => {
        for (let i = 1; i <= n; i++) {
          const u = i / n; const x = ax + (bx - ax) * u; const y = ay + (by - ay) * u;
          const nx = -(by - ay); const ny = bx - ax; const l = Math.hypot(nx, ny) || 1; const off = (i % 2 ? 26 : -26);
          d += ` Q${x - (bx - ax) / n / 2 + (nx / l) * off} ${y - (by - ay) / n / 2 + (ny / l) * off} ${x} ${y}`;
        }
      };
      seg(x0 + 20, y0 + 20, x1 - 20, y0 + 20, 9); seg(x1 - 20, y0 + 20, x1 - 20, y1 - 20, 11); seg(x1 - 20, y1 - 20, x0 + 20, y1 - 20, 9); seg(x0 + 20, y1 - 20, x0 + 20, y0 + 20, 11);
      return d;
    };
    const pages = [[110, 60, 930, 1020], [990, 60, 1810, 1020]];
    return (
      <Page cam={{x: 0, y: 0, s: interpolate(t, [0, 1], [1.08, 1.0])}} spread>
        <div style={{position: 'absolute', left: W / 2 - 2, top: -80, width: 4, height: H + 160, background: 'rgba(60,40,20,0.35)', boxShadow: '0 0 30px 12px rgba(60,40,20,0.25)'}} />
        {pages.map(([x0, y0, x1, y1], k) => <TextBlock key={k} x={x0 + 130} y={y0 + 130} w={x1 - x0 - 260} h={y1 - y0 - 260} k={k} />)}
        <svg style={{position: 'absolute'}} width={W} height={H}>
          <g filter="url(#marg-ink)">
            {pages.map(([x0, y0, x1, y1], k) => (
              <g key={k}>
                <Draw d={pts(x0, y0, x1, y1)} p={interpolate(t, [0.02 + k * 0.3, 0.6 + k * 0.3], [0, 1], clamp)} w={5} />
                {Array.from({length: 10}, (_, i) => {
                  const side = i % 4; const u = 0.15 + 0.7 * hash(seed('marginalia'), 20 + k, i);
                  const x = side === 0 ? x0 + (x1 - x0) * u : side === 1 ? x1 - 62 : side === 2 ? x0 + (x1 - x0) * u : x0 + 62;
                  const y = side === 0 ? y0 + 66 : side === 1 ? y0 + (y1 - y0) * u : side === 2 ? y1 - 66 : y0 + (y1 - y0) * u;
                  return <Draw key={i} d={ell(x, y, 20, 26)} p={interpolate(t, [0.1 + k * 0.3 + i * 0.05, 0.2 + k * 0.3 + i * 0.05], [0, 1], clamp)} w={3.5} />;
                })}
              </g>
            ))}
          </g>
        </svg>
      </Page>
    );
  }
  let body: React.ReactNode = null;
  if (shot === '56') body = <Strokes strokes={seq(FLOURISH, 0.15, 0.95)} t={t} />;
  if (shot === '57') body = <Strokes strokes={seq(AUTHOR, 0.02, 0.8)} t={t} />;
  if (shot === '58') body = <Strokes strokes={seq(FOUNDER, 0.02, 0.6)} t={t} />;
  if (shot === '59') body = <Strokes strokes={seq(BEAST, 0.02, 0.7)} t={t} />;
  if (shot === '61') {
    const turn = local * 2.2;
    const dust = Array.from({length: 70}, (_, i) => {
      const born = 0.45 + 0.5 * hash(seed('marginalia'), 30, i);
      const age = t - born;
      if (age < 0) return null;
      return <circle key={i} cx={90 + 420 * hash(seed('marginalia'), 31, i) + age * 60 * (hash(seed('marginalia'), 33, i) - 0.5)}
        cy={720 + age * 500 * (0.4 + hash(seed('marginalia'), 32, i))} r={2 + 3 * hash(seed('marginalia'), 34, i)} fill={PAL.ink} opacity={Math.max(0, 0.8 - age * 1.2)} />;
    });
    const s = seq(MILL, 0.02, 0.5);
    // the gears turn once drawn: strokes 1-10 (first gear), 11-20 (second)
    body = (
      <>
        <Strokes strokes={[s[0], ...s.slice(21)]} t={t} />
        <g transform={`rotate(${t > 0.3 ? turn : 0} 230 500)`}><Strokes strokes={s.slice(1, 11)} t={t} /></g>
        <g transform={`rotate(${t > 0.3 ? -turn * 1.17 : 0} 390 520)`}><Strokes strokes={s.slice(11, 21)} t={t} /></g>
        {dust}
      </>
    );
  }
  if (shot === '63') {
    // the mill is drawn off, stroke by stroke, and a tidy roadmap is drawn in its place
    const s = MILL.map((d) => ({d, from: -1, to: -0.5}));
    body = (
      <>
        <Strokes strokes={s} t={t} undo={[0.02, 0.45]} />
        <Strokes strokes={seq(ROADMAP, 0.25, 0.85)} t={t} />
      </>
    );
  }
  return (
    <Page cam={glide}>
      <TextBlock x={150} y={110} w={900} h={860} />
      <div style={{position: 'absolute', left: 1110, top: 60, width: 2, height: H - 120, background: PAL.rust, opacity: 0.25}} />
      <Margin>{body}</Margin>
    </Page>
  );
};
