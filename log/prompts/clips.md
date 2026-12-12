# Clips: prompts and takes

Append-only: every clip, kept or rejected. LTX-2.3: `ltx-2.3-22b-distilled-fp8.safetensors`, text encoder `gemma_3_12B_it_fp4_mixed.safetensors`; 8 steps, CFG 1.0, euler_ancestral, linear_quadratic; 24 fps. Prompts verbatim in `log/prompts/clips/<id>.txt` (the camera sentence, then the clip's); the negative prompt in `config/clips.json` (without effect at CFG 1).

| Clip | Seed | Frames | Size | Still: pinned frames | Output | Seconds | When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| margin_mill | 1108 | 217 | 832x1248 | `assets/gen/clips/_inputs/margin_mill.png`: first | `assets/gen/clips/margin_mill/margin_mill_s1108.mp4` | 67.3 | 2026-12-12T07:18:14-05:00 |
| margin_mill | 1109 | 217 | 832x1248 | `assets/gen/clips/_inputs/margin_mill.png`: first | `assets/gen/clips/margin_mill/margin_mill_s1109.mp4` | 59.1 | 2026-12-12T07:19:13-05:00 |
| margin_mill | 1110 | 217 | 832x1248 | `assets/gen/clips/_inputs/margin_mill.png`: first | `assets/gen/clips/margin_mill/margin_mill_s1110.mp4` | 57.4 | 2026-12-12T07:20:10-05:00 |
