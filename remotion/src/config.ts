// Shared settings: the frame and the look (config/look.json), the seeds, the timing map, and every word on screen
// (config/stamps.json, config/liner.json, config/sleeve.json), and the split layout of the stamp shots (config/split.json). After Sitting On It's config.ts (same author, MIT).
import look from '../../config/look.json';
import seeds from '../../config/seeds.json';
import tmap from '../../timing/map.json';
import stamps from '../../config/stamps.json';
import liner from '../../config/liner.json';
import sleeve from '../../config/sleeve.json';
import split from '../../config/split.json';
import capture from '../../config/capture.json';
import clips from '../../config/clips.json';
import margins from '../../config/margins.json';

export const LOOK = look as any;
export const MAP = tmap as any;
export const STAMPS = stamps as any;
export const LINER = liner as any;
export const SLEEVE = sleeve as any;
export const SPLIT = split as any;
export const CAPTURE = capture as any;
export const CLIPS = clips as any;
export const MARGINS = margins as any;
export const PAL = LOOK.palette as Record<string, string>;
export const W = LOOK.frame.width as number;
export const H = LOOK.frame.height as number;
export const FPS = LOOK.frame.fps as number;
export const TOTAL_F = MAP.frames as number;
const MAIN = (seeds as any).main as number;
/** A named seed: main plus the offset in config/seeds.json "remotion". */
export const seed = (name: string): number => MAIN + ((seeds as any).remotion[name] as number);
export const SHOTS: Record<string, any> = Object.fromEntries(MAP.shots.map((s: any) => [s.id, s]));
export const LINES: Record<string, any> = Object.fromEntries(MAP.lines.map((l: any) => [l.key, l]));
export const SOUNDS: Record<string, any> = Object.fromEntries(MAP.sounds.map((s: any) => [s.id, s]));
export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const SERIF = "'Old Standard TT', serif";
export const TYPE = "'Special Elite', 'Courier Prime', monospace";
export const MONO = "'Courier Prime', monospace";
export const UNCIAL = "'Uncial Antiqua', 'Old Standard TT', serif";
export const SANS = "'Inter', sans-serif";

/** Smooth movement for a layer of type or a picture that is scaled or moved slowly (human interventions 52: "pixel
 * jumping on text … likely need subpixel layout throughout"). Chrome draws a layer that is only moved and scaled in
 * 2D straight onto the pixel grid, and there a line of type sits on whole pixels vertically: under a slow zoom each
 * line jumped a pixel every few frames (a picture, half a pixel). With a hair of perspective the layer is drawn
 * once and laid in as a texture, resampled in both directions, as sharp as before (measured: production log 103).
 * Usage: transform: smooth(`translate(...) scale(...)`). The tilt is 0.05 degrees about a point 40,000 px away:
 * less than a fiftieth of a pixel anywhere in the frame. */
export const smooth = (t: string): string => `perspective(40000px) ${t} rotateX(0.05deg)`;
