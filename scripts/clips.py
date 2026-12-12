"""LTX-2.3 clips from a picked still, image to video (config/clips.json): human interventions 48 and 50, the margin
drawing of the mill run whole through the video model. The graph is Sitting On It's (its scripts/clips.py, from Sugar
Push's ltx_graph; same author, MIT): the distilled checkpoint, one stage, KSampler 8 steps at CFG 1, an empty audio
latent (the model is audio-video; the sound is dropped). The still goes in as the first frame
(LTXVImgToVideoInplace); in mode 'loop' the last frame is guided back to it (LTXVAddGuide, frame_idx -1).
Inputs: the still laid on white and scaled to the clip's size -> assets/gen/clips/_inputs/<id>.png.
Outputs: assets/gen/clips/<id>/<id>_s<seed>.mp4; the prompt verbatim in log/prompts/clips/<id>.txt and one row a take
in log/prompts/clips.md. Existing takes are skipped (resumable).
Usage: .venv/bin/python -I scripts/clips.py [id ...] [--seeds 1108,1109]      (inside scripts/comfy_batch.sh)
"""
import argparse
import datetime
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import comfy_client as cc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CFG = json.load(open(ROOT / "config/clips.json"))
SEEDS = json.load(open(ROOT / "config/seeds.json"))["m5_clips"]
OUT, PROMPTS, LOG = ROOT / "assets/gen/clips", ROOT / "log/prompts/clips", ROOT / "log/prompts/clips.md"


class G:
    def __init__(self):
        self.g, self.n = {}, 0

    def add(self, cls, **inputs):
        self.n += 1
        self.g[str(self.n)] = {"class_type": cls, "inputs": inputs}
        return str(self.n)

    @staticmethod
    def o(k, i=0):
        return [k, i]


def graph(prompt, seed, n, size, first, last=None, last_strength=0.6, prefix="c1/clip"):
    assert (n - 1) % 8 == 0, f"LTX needs 8k+1 frames, not {n}"
    assert size[0] % 32 == 0 and size[1] % 32 == 0, f"LTX needs sides in steps of 32, not {size}"
    M, fps = CFG["model"], CFG["fps"]
    g = G()
    ck = g.add("CheckpointLoaderSimple", ckpt_name=M["ckpt"])
    te = g.add("LTXAVTextEncoderLoader", text_encoder=M["text_encoder"], ckpt_name=M["ckpt"], device="default")
    pos = g.add("CLIPTextEncode", text=prompt, clip=G.o(te))
    neg = g.add("CLIPTextEncode", text=CFG["negative"], clip=G.o(te))
    cond = g.add("LTXVConditioning", positive=G.o(pos), negative=G.o(neg), frame_rate=float(fps))
    p, ng, vae = G.o(cond, 0), G.o(cond, 1), G.o(ck, 2)
    lat = G.o(g.add("EmptyLTXVLatentVideo", width=size[0], height=size[1], length=n, batch_size=1))
    lat = G.o(g.add("LTXVImgToVideoInplace", vae=vae, image=G.o(g.add("LoadImage", image=first)), latent=lat, strength=1.0, bypass=False))
    if last:
        ag = g.add("LTXVAddGuide", positive=p, negative=ng, vae=vae, latent=lat, image=G.o(g.add("LoadImage", image=last)), frame_idx=-1, strength=last_strength)
        p, ng, lat = G.o(ag, 0), G.o(ag, 1), G.o(ag, 2)
    avae = g.add("LTXVAudioVAELoader", ckpt_name=M["ckpt"])
    alat = g.add("LTXVEmptyLatentAudio", frames_number=n, frame_rate=int(fps), batch_size=1, audio_vae=G.o(avae))
    av = g.add("LTXVConcatAVLatent", video_latent=lat, audio_latent=G.o(alat))
    ks = g.add("KSampler", model=G.o(ck), seed=seed, steps=M["steps"], cfg=M["cfg"], sampler_name=M["sampler"], scheduler=M["scheduler"],
               positive=p, negative=ng, latent_image=G.o(av), denoise=1.0)
    sep = g.add("LTXVSeparateAVLatent", av_latent=G.o(ks))
    crop = g.add("LTXVCropGuides", positive=p, negative=ng, latent=G.o(sep, 0))
    dec = g.add("VAEDecodeTiled", samples=G.o(crop, 2), vae=vae, tile_size=768, overlap=64, temporal_size=4096, temporal_overlap=64)
    vid = g.add("CreateVideo", images=G.o(dec), fps=float(fps))
    save = g.add("SaveVideo", video=G.o(vid), filename_prefix=prefix, format="auto", codec="auto")
    return g.g, save


def input_for(cid, c):
    """The still on white, at the clip's size (it must have the size's proportions)."""
    dest = OUT / "_inputs" / f"{cid}.png"
    if not dest.exists():
        im = Image.open(ROOT / c["image"]).convert("RGBA")
        assert abs(im.width / im.height - c["size"][0] / c["size"][1]) < 0.01, f"{c['image']} is {im.size}, the clip {c['size']}"
        bg = Image.new("RGBA", im.size, "white")
        bg.alpha_composite(im)
        dest.parent.mkdir(parents=True, exist_ok=True)
        bg.convert("RGB").resize(tuple(c["size"]), Image.LANCZOS).save(dest)
    return dest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--seeds")
    a = ap.parse_args()
    PROMPTS.mkdir(parents=True, exist_ok=True)
    M = CFG["model"]
    if not LOG.exists():
        LOG.write_text("# Clips: prompts and takes\n\nAppend-only: every clip, kept or rejected. LTX-2.3: "
                       f"`{M['ckpt']}`, text encoder `{M['text_encoder']}`; {M['steps']} steps, CFG {M['cfg']}, {M['sampler']}, {M['scheduler']}; "
                       f"{CFG['fps']} fps. Prompts verbatim in `log/prompts/clips/<id>.txt` (the camera sentence, then the clip's); the negative "
                       "prompt in `config/clips.json` (without effect at CFG 1).\n\n"
                       "| Clip | Seed | Frames | Size | Still: pinned frames | Output | Seconds | When |\n| --- | --- | --- | --- | --- | --- | --- | --- |\n")
    for cid in a.ids or list(CFG["clips"]):
        c = CFG["clips"][cid]
        mode = c.get("mode", "free")
        prompt = CFG["camera"] + c["prompt"]
        (PROMPTS / f"{cid}.txt").write_text(prompt + "\n")
        src = input_for(cid, c)
        name = cc.upload_image(src)
        for seed in [int(s) for s in a.seeds.split(",")] if a.seeds else SEEDS[:c.get("takes", 1)]:
            dest = OUT / cid / f"{cid}_s{seed}.mp4"
            if dest.exists():
                continue
            ls = c.get("last_strength", 0.6)
            g, save = graph(prompt, seed, c["frames"], c["size"], name, name if mode == "loop" else None, ls, f"c1/{cid}_s{seed}")
            outputs, secs = cc.run(g)
            vid = next(v for k, vs in outputs[save].items() if k in ("images", "videos", "gifs") for v in vs)
            cc.download(vid, dest)
            when = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
            pinned = f"`{src.relative_to(ROOT)}`: " + ("first" if mode == "free" else f"first and last (at {ls})")
            with open(LOG, "a") as f:
                f.write(f"| {cid} | {seed} | {c['frames']} | {c['size'][0]}x{c['size'][1]} | {pinned} | `{dest.relative_to(ROOT)}` | {secs:.1f} | {when} |\n")
            print(f"{cid} seed {seed}: {dest.relative_to(ROOT)} ({secs:.1f} s)", flush=True)


if __name__ == "__main__":
    main()
