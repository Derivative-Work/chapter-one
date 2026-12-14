// The flat printed cards: the back cover (80), the liner notes (82, 83), the series card (85) and the highlight over
// the Suno page (78c). Words come from config/liner.json and config/sleeve.json; config/sleeve.json "card_print" says
// which liner entries each card prints. The Suno CEO's quote and his walk-back are one note and are never split.
import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, interpolate, Easing, staticFile} from 'remotion';
import {CAPTURE, FPS, H, LINER, LOOK, MONO, PAL, SANS, SERIF, SLEEVE, STAMPS, TYPE, W, clamp, smooth} from '../config';

const paper: React.CSSProperties = {background: `linear-gradient(180deg, ${PAL.paper} 0%, ${PAL.paper_shade} 100%)`, color: PAL.ink, fontFamily: SERIF};
const ROWS: Record<string, any> = Object.fromEntries(LINER.rows.map((r: any) => [r.id, r]));
const NOTES: Record<string, any> = Object.fromEntries(LINER.notes.map((n: any) => [n.label, n]));
const fadeIn = (local: number, at = 0) => interpolate(local, [at, at + 10], [0, 1], clamp);

const Rule: React.FC<{w?: number}> = ({w = 2}) => <div style={{borderTop: `${w}px solid ${PAL.ink}`, opacity: 0.7}} />;

export const BackCover: React.FC<{local: number; frames: number}> = ({local, frames}) => {
  const B = SLEEVE.back_cover;
  const s = interpolate(local, [0, frames], [1.0, 1.03], clamp);
  return (
    <AbsoluteFill style={{background: `linear-gradient(160deg, #3a3566 0%, ${PAL.indigo} 55%, #1c1b3d 100%)`, color: PAL.paper, fontFamily: SERIF, transform: smooth(`scale(${s})`)}}>
      <div style={{position: 'absolute', left: 150, top: 96, right: 150}}>
        <div style={{fontSize: 34, letterSpacing: 14, textTransform: 'uppercase', color: PAL.gold}}>{SLEEVE.band}</div>
        <div style={{fontSize: 68, fontWeight: 700, marginTop: 10, lineHeight: 1.08}}>{SLEEVE.album}</div>
        <div style={{fontSize: 36, marginTop: 8, opacity: 0.85}}>{SLEEVE.album_subtitle}</div>
        <div style={{borderTop: `2px solid ${PAL.gold}`, marginTop: 34, opacity: 0.7}} />
      </div>
      <div style={{position: 'absolute', left: 150, top: 420, width: 700}}>
        <div style={{fontSize: 30, letterSpacing: 8, textTransform: 'uppercase', color: PAL.gold, marginBottom: 22}}>{B.side_one.label}</div>
        {B.side_one.tracks.map((t: any) => (
          <div key={t.title} style={{display: 'flex', justifyContent: 'space-between', fontSize: 44, borderBottom: '1px dotted rgba(239,226,198,0.5)', paddingBottom: 8}}>
            <span>{t.title}</span><span>{t.time}</span>
          </div>
        ))}
      </div>
      <div style={{position: 'absolute', left: 930, top: 420, width: 860}}>
        <div style={{fontSize: 30, letterSpacing: 8, textTransform: 'uppercase', color: PAL.gold, marginBottom: 22}}>{B.side_two.label}</div>
        {B.side_two.tracks.map((t: any, i: number) => {
          const p = interpolate(local, [14 + i * 9, 17 + i * 9], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
          return (
            <div key={t.title} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', fontSize: 38, marginBottom: 26, whiteSpace: 'nowrap',
              borderBottom: '1px dotted rgba(239,226,198,0.5)', paddingBottom: 8}}>
              <span><span style={{opacity: 0.7, fontSize: 30}}>{t.chapter}</span>&ensp;{t.title}</span>
              <span style={{fontFamily: TYPE, fontSize: 30, letterSpacing: 2, textTransform: 'uppercase', color: '#ff8d7d', border: '3px solid #ff8d7d',
                padding: '5px 12px 0', borderRadius: 4, transform: `rotate(${i % 2 ? 2 : -2.5}deg) scale(${1.25 - 0.25 * p})`, opacity: p * 0.92, whiteSpace: 'nowrap'}}>{B.side_two.mark}</span>
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 150, bottom: 96, fontSize: 30, letterSpacing: 6, textTransform: 'uppercase', color: PAL.paper,
        border: `3px solid ${PAL.paper}`, padding: '10px 20px 6px', opacity: 0.55, transform: 'rotate(-3deg)', fontWeight: 700}}>{SLEEVE.library_stamp}</div>
    </AbsoluteFill>
  );
};

export const LinerCard1: React.FC<{local: number}> = ({local}) => {
  const C = SLEEVE.card_print['82'];
  // five rows, the longest of five lines at the old measure: narrower margins and columns, a little less type and
  // air than the cards had with shorter rows (M7), so the table stands clear of the frame's top and foot
  const cols = '400px 1fr 250px';
  return (
    <AbsoluteFill style={{...paper, padding: '0 80px', justifyContent: 'center'}}>
      <div style={{display: 'grid', gridTemplateColumns: cols, columnGap: 36, fontSize: 25, letterSpacing: 4, textTransform: 'uppercase', fontWeight: 700, paddingBottom: 14}}>
        {C.headers.map((h: string) => <div key={h}>{h}</div>)}
      </div>
      <Rule w={3} />
      {C.rows.map((id: string, i: number) => {
        const r = ROWS[id];
        return (
          <div key={id} style={{opacity: fadeIn(local, 4 + i * 10)}}>
            <div style={{display: 'grid', gridTemplateColumns: cols, columnGap: 36, padding: '22px 0 20px', alignItems: 'start'}}>
              <div style={{fontSize: 36, fontWeight: 700, lineHeight: 1.2}}>{r[C.columns.image]}</div>
              <div style={{fontSize: 32, lineHeight: 1.28}}>{r[C.columns.case]}</div>
              <div style={{fontFamily: TYPE, fontSize: 28, letterSpacing: 1.5, textTransform: 'uppercase', color: PAL.stamp_red, paddingTop: 8}}>{r[C.columns.tier]}</div>
            </div>
            <Rule w={1} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

/** A liner card's notes: a bold label, then its words. `at` is the first note's place in the card's fade-in order. */
const Notes: React.FC<{notes: any[]; local: number; at?: number}> = ({notes, local, at = 0}) => (
  <>
    {notes.map((n: any, i: number) => {
      const src = NOTES[n.label];
      const text: string = n.omit ? src.text.replace(n.omit, '') : src.text;
      return (
        <div key={i} style={{fontSize: 37, lineHeight: 1.3, marginBottom: 26, opacity: fadeIn(local, 4 + (at + i) * 8), paddingLeft: 40, textIndent: -40}}>
          <span style={{fontWeight: 700}}>{n.print_label ?? n.label}:</span> {text}
        </div>
      );
    })}
  </>
);

/** Card 2 (after M7): the record itself and the lyric itself as card 1's rows are, each with its tier, and the note under them. */
export const LinerCard2: React.FC<{local: number}> = ({local}) => {
  const C = SLEEVE.card_print['83'];
  const cols = '330px 1fr 270px';
  return (
    <AbsoluteFill style={{...paper, padding: '0 100px', justifyContent: 'center'}}>
      <Rule w={3} />
      {C.rows.map((id: string, i: number) => {
        const r = ROWS[id];
        return (
          <div key={id} style={{opacity: fadeIn(local, 4 + i * 10)}}>
            <div style={{display: 'grid', gridTemplateColumns: cols, columnGap: 44, padding: '30px 0 28px', alignItems: 'start'}}>
              <div style={{fontSize: 36, fontWeight: 700, lineHeight: 1.2}}>{r[C.columns.image]}</div>
              <div style={{fontSize: 32, lineHeight: 1.28}}>{r[C.columns.case]}</div>
              <div style={{fontFamily: TYPE, fontSize: 28, letterSpacing: 1.5, textTransform: 'uppercase', color: PAL.stamp_red, paddingTop: 8}}>{r[C.columns.tier]}</div>
            </div>
            <Rule w={1} />
          </div>
        );
      })}
      <div style={{padding: '34px 30px 0'}}><Notes notes={C.notes} local={local} at={3} /></div>
    </AbsoluteFill>
  );
};

/** Card 3 (shot 83a, after M7): the meme, the other side, the disclosure, the review. */
export const LinerCard3: React.FC<{local: number}> = ({local}) => (
  <AbsoluteFill style={{...paper, padding: '0 130px', justifyContent: 'center'}}>
    <Notes notes={SLEEVE.card_print['83a'].notes} local={local} />
  </AbsoluteFill>
);

/** (For the video's description: shot 84, the sources card, is cut, human interventions 48.) The links in groups, in the order the liner notes cite them: a row or a note with its links, each link once.
 * The label is the stamp's first word, the row's image (the record itself) or the note's printed label. */
export const linkGroups = (): {label: string; urls: string[]}[] => {
  const seen = new Set<string>();
  const out: {label: string; urls: string[]}[] = [];
  const add = (label: string, sources: any[]) => {
    const urls: string[] = [];
    for (const s of sources) if (!seen.has(s.url)) { seen.add(s.url); urls.push(s.url); }
    if (urls.length) out.push({label, urls});
  };
  for (const r of LINER.rows.filter((x: any) => x.in_video !== false)) {
    const st = (STAMPS.stamps as any[]).find((x) => x.liner === r.id);
    add(st ? st.text[0].replace(/"/g, '') : r.image, r.sources);
  }
  for (const n of LINER.notes) {
    const pr = [...SLEEVE.card_print['83'].notes, ...SLEEVE.card_print['83a'].notes].find((x: any) => x.label === n.label);
    add((pr && pr.print_label) || n.label, n.sources);
  }
  return out;
};
export const allLinks = (): string[] => linkGroups().flatMap((g) => g.urls);

/** Shot 85, the series card (human interventions 48), in the back cover's design: the series' name, then its two
 * addresses (config/sleeve.json series). It stands above the middle, so the video site's end-screen tiles can lie
 * under it (the edit's last second goes to black: Edit.tsx). */
export const SeriesCard: React.FC<{local: number}> = ({local}) => {
  const R = SLEEVE.series;
  return (
    <AbsoluteFill style={{background: `linear-gradient(160deg, #3a3566 0%, ${PAL.indigo} 55%, #1c1b3d 100%)`, color: PAL.paper, fontFamily: SERIF}}>
      <div style={{position: 'absolute', left: 150, right: 150, top: 168, textAlign: 'center'}}>
        <div style={{fontSize: 132, fontWeight: 700, letterSpacing: 22, textTransform: 'uppercase', lineHeight: 1.05, opacity: fadeIn(local, 3)}}>{R.title}</div>
        <div style={{borderTop: `2px solid ${PAL.gold}`, width: 760, margin: '40px auto 44px', opacity: 0.7 * fadeIn(local, 12)}} />
        {R.socials.map((u: string, i: number) => (
          <div key={u} style={{fontFamily: TYPE, fontSize: 50, letterSpacing: 2, color: PAL.gold, marginBottom: 18, opacity: fadeIn(local, 18 + i * 8)}}>{u}</div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

/** A flat labelled stand-in for a shot that is not Remotion's (W, O) or not made yet (R: the human's capture). */
export const Placeholder: React.FC<{shot: any}> = ({shot}) => {
  const bg: Record<string, string> = {W: 'linear-gradient(160deg, #c9893a 0%, #7b4a3a 45%, #2c2a5e 100%)', O: 'linear-gradient(160deg, #8b8577, #55504a)', R: '#7d7d7d', K: PAL.paper};
  const name: Record<string, string> = {W: 'WORLD (Blender, painted)', O: 'OUTSIDE (Blender, plain)', R: "CAPTURE (the human's; never recreated)", K: 'CODE'};
  return (
    <AbsoluteFill style={{background: bg[shot.type], color: '#fff', fontFamily: SANS, padding: 80}}>
      <div style={{fontSize: 150, fontWeight: 800, lineHeight: 1}}>{shot.id}</div>
      <div style={{fontSize: 34, fontWeight: 600, letterSpacing: 2, marginTop: 10}}>PLACEHOLDER · {name[shot.type]}</div>
      <div style={{fontSize: 38, marginTop: 40, maxWidth: 1500, lineHeight: 1.3, textShadow: '0 1px 6px rgba(0,0,0,0.5)'}}>{shot.shot}</div>
    </AbsoluteFill>
  );
};

/** 78b and 78c: the capture of the Suno page (config/capture.json; scripts/suno_capture.py): the recording's own
 * pixels, never redrawn. 78b plays it at its own speed, the whole page first, then nearer the lyrics and the style
 * prompt; 78c holds the frame 78b ended on and goes to each of the two phrases as it lights up. A phrase is lit by a
 * yellow marker's stroke laid over the page; the words under it are the page's own. */
const ease = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const mixView = (a: number[], b: number[], t: number) => a.map((v, i) => v + (b[i] - v) * ease(Math.min(1, Math.max(0, t))));
export const Capture: React.FC<{shot: string; local: number; frames: number}> = ({shot, local, frames}) => {
  const V = CAPTURE.views as Record<string, number[]>;
  const [, , pw, ph] = CAPTURE.page as number[];
  let view = V.wide;
  if (shot === '78b') {
    view = mixView(V.wide, V[CAPTURE.moves_78b.to], (local - CAPTURE.moves_78b.hold_f) / (frames - 1 - CAPTURE.moves_78b.hold_f));
  } else {
    const keys = CAPTURE.moves_78c as [number, string][];
    const k = Math.max(0, keys.findIndex(([f]) => f > local) - 1);
    const [f0, v0] = keys[keys.findIndex(([f]) => f > local) < 0 ? keys.length - 1 : k];
    const next = keys[k + 1] ?? keys[k];
    view = keys.findIndex(([f]) => f > local) < 0 ? V[v0] : mixView(V[v0], V[next[1]], (local - f0) / Math.max(1, next[0] - f0));
  }
  const [vx, vy, vw] = view;
  const s = W / vw;
  return (
    <AbsoluteFill style={{backgroundColor: '#000', overflow: 'hidden'}}>
      <div style={{position: 'absolute', left: 0, top: 0, width: pw, height: ph, transformOrigin: '0 0', transform: smooth(`scale(${s}) translate(${-vx}px, ${-vy}px)`)}}>
        {shot === '78b'
          ? <OffthreadVideo src={staticFile('gen/capture/suno_78b.mp4')} muted style={{width: pw, height: ph}} />
          : <Img src={staticFile('gen/capture/suno_78c.png')} style={{width: pw, height: ph}} />}
        {shot === '78c' ? (CAPTURE.phrases as any[]).map((it) => {
          const total = it.boxes.reduce((a: number, b: number[]) => a + b[2], 0);
          let before = 0;
          return it.boxes.map((b: number[], i: number) => {
            const [x, y, w, h] = b;
            const from = it.at_f + (before / total) * 9;
            const p = interpolate(local, [from, from + (w / total) * 9], [0, 1], {...clamp, easing: Easing.out(Easing.quad)});
            before += w;
            return (
              <React.Fragment key={`${it.phrase}${i}`}>
                <div style={{position: 'absolute', left: x - 7, top: y - 5, width: (w + 14) * p, height: h + 12, background: 'rgb(255,226,74)', opacity: 0.4, borderRadius: 5}} />
                <div style={{position: 'absolute', left: x - 7, top: y - 5, width: (w + 14) * p, height: h + 12, borderRadius: 5,
                  boxShadow: `0 0 0 ${2.5 * Math.min(1, p * 3)}px rgba(255,226,74,0.95), 0 0 ${26 * p}px ${5 * p}px rgba(255,226,74,${0.5 * p})`}} />
              </React.Fragment>
            );
          });
        }) : null}
      </div>
    </AbsoluteFill>
  );
};
