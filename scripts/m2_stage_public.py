"""M2: stage the edit's inputs into remotion/public/gen/ (git-ignored): the edited track as edit.wav (a hard link
where possible). The timing map and the configs are imported by remotion/src/config.ts directly.
After Sitting On It's scripts/stage_public.py (same author, MIT).
Usage: .venv/bin/python -I scripts/m2_stage_public.py
"""
import json
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "remotion/public/gen"
OUT.mkdir(parents=True, exist_ok=True)
audio = json.load(open(ROOT / "timing/audio_edit.json"))
edl = json.load(open(ROOT / "config/edl.json"))
src = ROOT / audio[edl["default_master"]]["out"]
dest = OUT / "edit.wav"
if dest.exists() or dest.is_symlink():
    dest.unlink()
try:
    os.link(src, dest)
except OSError:
    shutil.copy2(src, dest)
print(f"gen/edit.wav <- {src.relative_to(ROOT)}")
