// The margins (shots 55-61, 63): the book's page, flat (brief: 'The marginalia stay flat'). Human interventions 43:
// the drawings "are all turning out very plain -- see about generating images and using them as a guide for the
// drawings"; "the burned captions can go in as actual book text instead"; "59: use the probe"; "61: make the
// depicted world more clearly that of the LP cover".
//  - The drawings are generated ink drawings (config/stills.json stage notes8), and code draws them on: each is its
//    own ink with a grey picture of the order a pen would lay its lines in (scripts/margin_trace.py), shown up to a
//    moving point of that order. No word is in them.
//  - The page's text is the song: the lines of The Margins, set as the book's type, each word inked on the frame the
//    timing map gives it. The pad of captions is off in these shots (config/look.json captions.off_in_shots).
//  - Four pages: 56-57 (the vine, the Author), 58 (the Founder), 59-60 (the probe; then every margin of the spread,
//    and the rest of the page), 61 and 63 (the mill with the cover's world going into it; redrawn as a roadmap).
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, staticFile} from 'remotion';
import {CLIPS, H, LINES, MARGINS, PAL, SERIF, SHOTS, W, clamp, seed, smooth} from '../config';
import {hash} from '../rand';

const PAGE_W = 1900; // a page, in the frame's own pixels at scale 1: from the gutter at x = -60 to the fore-edge at 1840
const PAGE_H = 2400;
const BOX = {x: 1180, y: 90, w: 600, h: 900}; // the outer margin's drawing
const TEXT = {x: 150, y: 150, size: 59, pitch: 94};

/** A generated drawing, drawn on up to p (0..1) of its pen's way; p >= 1: all of it. src: another picture of the
 * same drawing in its place (a frame of its clip), under the same pen's way. */
const Ink: React.FC<{name: string; p: number; x: number; y: number; w: number; h: number; id: string; flip?: boolean; src?: string}> = ({name, p, x, y, w, h, id, flip, src}) => {
  if (p <= 0) return null;
  const K = 60;
  return (
    <div style={{position: 'absolute', left: x, top: y, width: w, height: h, mixBlendMode: 'multiply', isolation: 'isolate', background: '#fff', transform: flip ? 'scaleX(-1)' : undefined}}>
      <Img src={staticFile(src ?? `gen/margins/${name}.png`)} style={{position: 'absolute', left: 0, top: 0, width: w, height: h}} />
      {p < 1 ? (
        <>
          <svg width={0} height={0} style={{position: 'absolute'}}>
            <defs>
              {/* white wherever the pen has not yet been: the order's grey above p */}
              <filter id={id} colorInterpolationFilters="sRGB" x="0" y="0" width="100%" height="100%">
                <feColorMatrix type="matrix" values={`0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  ${K} 0 0 0 ${-K * p + 0.5}`} />
              </filter>
            </defs>
          </svg>
          <Img src={staticFile(`gen/margins/${name}_order.png`)} style={{position: 'absolute', left: 0, top: 0, width: w, height: h, filter: `url(#${id})`}} />
        </>
      ) : null}
    </div>
  );
};

/** True where the page's type is left out: a vertical cut shows the drawing large and sets the line on its pad (Shorts.tsx). */
export const BareMargins = React.createContext(false);

/** The lines of The Margins as the page's type: each word is there from its own frame of the timing map. */
const Type: React.FC<{lines: number[]; frame: number; x?: number}> = (props) => (React.useContext(BareMargins) ? null : <TypeSet {...props} />);
const TypeSet: React.FC<{lines: number[]; frame: number; x?: number}> = ({lines, frame, x = TEXT.x}) => (
  <div style={{position: 'absolute', left: x, top: TEXT.y, width: 940, fontFamily: SERIF, fontSize: TEXT.size, color: PAL.ink, lineHeight: `${TEXT.pitch}px`}}>
    {lines.map((i) => {
      const l = LINES[`The Margins|${i}`];
      const words = (l.text as string).split(' ');
      return (
        <div key={i} style={{whiteSpace: 'nowrap', fontWeight: l.part === 'founder' ? 700 : 400, marginTop: i % 2 === 0 && i !== lines[0] ? 30 : 0, paddingLeft: i % 2 ? 56 : 0}}>
          {words.map((w, k) => {
            const at = l.words[Math.min(k, l.words.length - 1)].frame as number;
            return <span key={k} style={{opacity: interpolate(frame, [at - 1, at + 2], [0, 1], clamp)}}>{w} </span>;
          })}
        </div>
      );
    })}
  </div>
);

/** One page: paper, a rule between the text and the outer margin. verso: the facing page, its margin at the left. */
const Sheet: React.FC<{verso?: boolean; children?: React.ReactNode}> = ({verso, children}) => (
  <div style={{position: 'absolute', left: verso ? -60 - PAGE_W : -60, top: -80, width: PAGE_W, height: PAGE_H,
    background: `linear-gradient(${verso ? 270 : 90}deg, ${PAL.paper_shade} 0%, ${PAL.paper} 9%, ${PAL.paper} 90%, ${PAL.paper_shade} 100%)`, boxShadow: '0 0 40px rgba(0,0,0,0.6)'}}>
    <div style={{position: 'absolute', left: verso ? PAGE_W - 1170 : 1170, top: 140, width: 2, height: 1000, background: PAL.rust, opacity: 0.25}} />
    <div style={{position: 'absolute', left: 60, top: 80}}>{children}</div>
  </div>
);

/** The camera: the point of the page at the middle of the frame, and the scale. */
const Table: React.FC<{cx: number; cy: number; s: number; children: React.ReactNode}> = ({cx, cy, s, children}) => (
  <AbsoluteFill style={{backgroundColor: '#2a211a'}}>
    <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: '0 0', transform: smooth(`translate(${W / 2 - cx * s}px, ${H / 2 - cy * s}px) scale(${s})`)}}>{children}</div>
  </AbsoluteFill>
);

const S = seed('marginalia');
// Shot 60: the probes that follow the first, over both pages of the spread: the margins first, nearest the first
// probe first, then whatever of the page is bare; none on the type or on the first probe.
const SWARM = (() => {
  const out: {x: number; y: number; w: number; flip: boolean; d: number; name: string}[] = [];
  const keep = [[TEXT.x - 30, TEXT.y - 30, 1010, 4 * TEXT.pitch + 90], [BOX.x - 20, BOX.y - 20, BOX.w + 40, BOX.h + 40]];
  const cell = 215;
  let n = 0;
  for (let gx = -60 - PAGE_W + 40; gx < 1840 - cell; gx += cell) {
    for (let gy = -70; gy < PAGE_H - 80 - cell * 1.5; gy += cell * 1.08) {
      n++;
      const w = 130 + 110 * hash(S, 41, n);
      const x = gx + (cell - w) * hash(S, 42, n) + 70 * (hash(S, 45, n) - 0.5);
      const y = gy + 110 * (hash(S, 43, n) - 0.5);
      if (keep.some(([kx, ky, kw, kh]) => x + w > kx && x < kx + kw && y + w * 1.5 > ky && y < ky + kh)) continue;
      if (x < -60 && x + w > -80) continue; // not across the gutter
      out.push({x, y, w, flip: hash(S, 44, n) < 0.5, d: Math.hypot(x + w / 2 - (BOX.x + 300), (y + w * 0.75 - (BOX.y + 450)) * 1.3), name: ''});
    }
  }
  out.sort((a, b) => a.d - b.d);
  // which drawing each is (config/margins.json): by its hash, and never the one drawn just before it; the first few
  // go through the drawings in turn, so that every view has been seen before any comes twice
  const names = MARGINS.swarm as string[];
  let last = 0; // 59's own drawing stands on the page already
  out.forEach((q, i) => {
    let k = i < names.length - 1 ? i + 1 : Math.floor(hash(S, 46, i) * names.length) % names.length;
    if (k === last) k = (k + 1) % names.length;
    q.name = names[k];
    last = k;
  });
  return out;
})();

export const Marginalia: React.FC<{shot: string; local: number}> = ({shot, local}) => {
  const frames = SHOTS[shot].frames as number;
  const frame = (SHOTS[shot].start_frame as number) + local;
  const t = local / frames;
  const on = (a: number, b: number) => interpolate(t, [a, b], [0, 1], clamp);
  const glide = {cx: W / 2 + interpolate(t, [0, 1], [-28, 28]), cy: H / 2, s: interpolate(t, [0, 1], [1.02, 1.07])};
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
  const VINE = {x: 1098, y: 96, w: 190, h: 900};
  const AUTHOR = {x: 1284, y: 160, w: 540, h: 810};
  if (shot === '56') {
    // the camera glides from the type into the margin as the vine grows up it
    const g = interpolate(t, [0, 1], [0, 1], {easing: Easing.inOut(Easing.quad)});
    return (
      <Table cx={W / 2 - 300 + 330 * g} cy={H / 2} s={1.1 - 0.06 * g}>
        <Sheet><Type lines={[0]} frame={frame} /><Ink name="margin_vine" id="mv" p={on(0.12, 0.98)} {...VINE} /></Sheet>
      </Table>
    );
  }
  if (shot === '57') {
    // the same page as 56: the camera goes on from where 56 left it (human interventions 48: "56-57: smooth the transition")
    const g = interpolate(t, [0, 1], [0, 1], {easing: Easing.inOut(Easing.quad)});
    return (
      <Table cx={W / 2 + 30 + 14 * g} cy={H / 2} s={1.04 + 0.03 * g}>
        <Sheet><Type lines={[0, 1]} frame={frame} /><Ink name="margin_vine" id="mv" p={1} {...VINE} /><Ink name="margin_author" id="ma" p={on(0.02, 0.86)} {...AUTHOR} /></Sheet>
      </Table>
    );
  }
  if (shot === '58') {
    return (
      <Table {...glide}>
        <Sheet><Type lines={[2, 3]} frame={frame} /><Ink name="margin_founder" id="mf" p={on(0.02, 0.62)} {...BOX} /></Sheet>
      </Table>
    );
  }
  if (shot === '59') {
    return (
      <Table {...glide}>
        <Sheet><Type lines={[4, 5]} frame={frame} /><Ink name="margin_probe" id="mp" p={on(0.02, 0.7)} {...BOX} /></Sheet>
      </Table>
    );
  }
  if (shot === '60') {
    // the camera draws back from the page to the spread, and the page below; the probes come one after another,
    // each a little sooner after the last
    const g = interpolate(t, [0.04, 0.96], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});
    const n = SWARM.length;
    const born = (i: number) => 0.05 + 0.8 * (Math.log(1 + i) / Math.log(1 + n));
    const probe = (side: boolean) => SWARM.map((q, i) => (q.x < -60) !== side ? null
      : <Ink key={i} name={q.name} id={`ms${i}`} p={interpolate(t, [born(i), born(i) + 0.085], [0, 1], clamp)} x={q.x + (side ? PAGE_W + 60 : 0)} y={q.y} w={q.w} h={q.w * 1.5} flip={q.flip} />);
    return (
      <Table cx={W / 2 + 28 + (-60 - W / 2 - 28) * g} cy={H / 2 + 420 * g} s={1.07 + (0.52 - 1.07) * g}>
        <Sheet verso>{probe(true)}</Sheet>
        <Sheet><Type lines={[4, 5, 6, 7]} frame={frame} /><Ink name="margin_probe" id="mp" p={1} {...BOX} />{probe(false)}</Sheet>
        <div style={{position: 'absolute', left: -62, top: -80, width: 4, height: PAGE_H, background: 'rgba(60,40,20,0.35)', boxShadow: '0 0 30px 12px rgba(60,40,20,0.25)'}} />
      </Table>
    );
  }
  // The mill moves (human interventions 48, 50: "see about animating the gears", "if you run the whole thing through
  // the video model it might be able to visibly grind the world too"): the drawing run through the video model
  // (config/clips.json margin_mill; scripts/clips.py, clip_frames.py). The pen draws the clip's first frame; from the
  // frame the pen is done the clip runs, through the rest of 61 and on under 63, where the pen takes it away again.
  const MILL = CLIPS.clips.margin_mill as any;
  const MILL_AT = Math.round(0.35 * (SHOTS['61'].frames as number));
  const millSrc = (k: number) => `gen/margins/margin_mill/f_${String(Math.min(Math.max(k, 0), MILL.edit_frames - 1)).padStart(4, '0')}.jpg`;
  if (shot === '61' && MILL.edit_frames) {
    return (
      <Table {...glide}>
        <Sheet><Type lines={[8, 9]} frame={frame} /><Ink name="margin_mill" id="mm" p={interpolate(local, [4, MILL_AT], [0, 1], clamp)} src={millSrc(local - MILL_AT)} {...BOX} /></Sheet>
      </Table>
    );
  }
  if (shot === '63' && MILL.edit_frames) {
    return (
      <Table {...glide}>
        <Sheet>
          <Type lines={[8, 9, 10, 11]} frame={frame} />
          {/* in frames, not in parts of the shot: the shot's added length (human interventions 52) is all held on the finished roadmap */}
          <Ink name="margin_mill" id="mm" p={local < 2 ? 1 : 1 - interpolate(local, [2, 34], [0, 1], clamp)} src={millSrc((SHOTS['61'].frames as number) - MILL_AT + local)} {...BOX} />
          <Ink name="margin_roadmap" id="mr" p={interpolate(local, [24, 72], [0, 1], clamp)} {...BOX} />
        </Sheet>
      </Table>
    );
  }
  if (shot === '61') {
    // (without a clip) the mill, the cover's world going into it; once it is drawn the dust falls
    const dust = Array.from({length: 90}, (_, i) => {
      const born = 0.5 + 0.48 * hash(S, 30, i);
      const age = (t - born) * frames / 24;
      if (age < 0) return null;
      const x = BOX.x + 292 + (hash(S, 31, i) - 0.5) * (30 + 260 * Math.min(age * 1.6, 1));
      const y = BOX.y + 590 + Math.min(age * age * 420 + age * 60, 205 + 30 * hash(S, 32, i));
      return <div key={i} style={{position: 'absolute', left: x, top: y, width: 3 + 3 * hash(S, 34, i), height: 3 + 3 * hash(S, 34, i), borderRadius: 4, background: PAL.ink, opacity: Math.max(0, 0.85 - age * 0.5)}} />;
    });
    return (
      <Table {...glide}>
        <Sheet><Type lines={[8, 9]} frame={frame} /><Ink name="margin_mill" id="mm" p={on(0.02, 0.6)} {...BOX} />{dust}</Sheet>
      </Table>
    );
  }
  // 63: the mill is drawn off, back along the pen's way, and a tidy roadmap is drawn in its place
  return (
    <Table {...glide}>
      <Sheet>
        <Type lines={[8, 9, 10, 11]} frame={frame} />
        <Ink name="margin_mill" id="mm" p={1 - on(0.02, 0.42) + (t < 0.02 ? 1 : 0)} {...BOX} />
        <Ink name="margin_roadmap" id="mr" p={on(0.3, 0.9)} {...BOX} />
      </Sheet>
    </Table>
  );
};
