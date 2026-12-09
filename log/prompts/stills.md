# Stills: prompts and takes

Append-only: every still, kept or rejected. Picks are in `config/picks.json`; reasons in the production log.

FLUX.2 [dev]: model `flux2_dev_fp8mixed.safetensors`, text encoder `mistral_3_small_flux2_fp4_mixed.safetensors`, VAE `flux2-vae.safetensors`; 28 steps, euler, guidance 4.0; ComfyUI v0.42.1. No negative prompt (FLUX.2 [dev] is guidance-distilled). Prompts verbatim in `log/prompts/stills/<item>.txt`; seeds from `config/seeds.json`.

| Item | Seed | Size | Output | Seconds | When |
| --- | --- | --- | --- | --- | --- |
| concept_cover | 1108 | 1440×1440 | `assets/gen/stills/concept_cover/concept_cover_s1108.png` | 74.4 | 2026-12-09T00:00:12-05:00 |
| concept_cover | 1109 | 1440×1440 | `assets/gen/stills/concept_cover/concept_cover_s1109.png` | 57.1 | 2026-12-09T00:01:09-05:00 |
| concept_cover | 1110 | 1440×1440 | `assets/gen/stills/concept_cover/concept_cover_s1110.png` | 58.1 | 2026-12-09T00:02:07-05:00 |
| concept_cover | 1111 | 1440×1440 | `assets/gen/stills/concept_cover/concept_cover_s1111.png` | 57.1 | 2026-12-09T00:03:04-05:00 |
| lt_library | 1108 | 1920×1088 | `assets/gen/stills/lt_library/lt_library_s1108.png` | 67.2 | 2026-12-09T00:04:14-05:00 |
| lt_library | 1109 | 1920×1088 | `assets/gen/stills/lt_library/lt_library_s1109.png` | 58.3 | 2026-12-09T00:05:12-05:00 |
| lt_library | 1110 | 1920×1088 | `assets/gen/stills/lt_library/lt_library_s1110.png` | 59.2 | 2026-12-09T00:06:12-05:00 |
| lt_library | 1111 | 1920×1088 | `assets/gen/stills/lt_library/lt_library_s1111.png` | 57.4 | 2026-12-09T00:07:09-05:00 |
| lt_popup_crystal | 1108 | 1280×1280 | `assets/gen/stills/lt_popup_crystal/lt_popup_crystal_s1108.png` | 52.1 | 2026-12-09T00:08:01-05:00 |
| lt_popup_crystal | 1109 | 1280×1280 | `assets/gen/stills/lt_popup_crystal/lt_popup_crystal_s1109.png` | 48.1 | 2026-12-09T00:08:49-05:00 |
| lt_popup_crystal | 1110 | 1280×1280 | `assets/gen/stills/lt_popup_crystal/lt_popup_crystal_s1110.png` | 48.1 | 2026-12-09T00:09:37-05:00 |
| lt_popup_crystal | 1111 | 1280×1280 | `assets/gen/stills/lt_popup_crystal/lt_popup_crystal_s1111.png` | 48.1 | 2026-12-09T00:10:25-05:00 |
| concept_cover_v2 | 1108 | 1440×1440 | `assets/gen/stills/concept_cover/concept_cover_v2_s1108.png` | 79.5 | 2026-12-09T07:03:23-05:00 |
| concept_cover_v2 | 1109 | 1440×1440 | `assets/gen/stills/concept_cover/concept_cover_v2_s1109.png` | 56.2 | 2026-12-09T07:04:19-05:00 |
| concept_cover_v2 | 1110 | 1440×1440 | `assets/gen/stills/concept_cover/concept_cover_v2_s1110.png` | 57.2 | 2026-12-09T07:05:16-05:00 |
| concept_cover_v2 | 1111 | 1440×1440 | `assets/gen/stills/concept_cover/concept_cover_v2_s1111.png` | 58.3 | 2026-12-09T07:06:15-05:00 |
