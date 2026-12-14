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
| set_library (refs: concept_cover) | 1108 | 1920×1088 | `assets/gen/stills/set_library/set_library_s1108.png` | 96.2 | 2026-12-09T07:16:58-05:00 |
| popup_gold_hall (refs: concept_cover) | 1108 | 1280×1280 | `assets/gen/stills/popup_gold_hall/popup_gold_hall_s1108.png` | 77.1 | 2026-12-09T07:18:15-05:00 |
| fig_author (refs: concept_cover) | 1108 | 1024×1536 | `assets/gen/stills/fig_author/fig_author_s1108.png` | 78.2 | 2026-12-09T07:19:33-05:00 |
| set_valley (refs: concept_cover) | 1108 | 1920×1088 | `assets/gen/stills/set_valley/set_valley_s1108.png` | 95.3 | 2026-12-09T07:21:29-05:00 |
| set_valley (refs: concept_cover) | 1109 | 1920×1088 | `assets/gen/stills/set_valley/set_valley_s1109.png` | 87.1 | 2026-12-09T07:22:56-05:00 |
| set_valley (refs: concept_cover) | 1110 | 1920×1088 | `assets/gen/stills/set_valley/set_valley_s1110.png` | 87.1 | 2026-12-09T07:24:23-05:00 |
| set_valley (refs: concept_cover) | 1111 | 1920×1088 | `assets/gen/stills/set_valley/set_valley_s1111.png` | 87.1 | 2026-12-09T07:25:50-05:00 |
| set_sky (refs: concept_cover) | 1108 | 2048×1024 | `assets/gen/stills/set_sky/set_sky_s1108.png` | 91.1 | 2026-12-09T07:27:22-05:00 |
| set_sky (refs: concept_cover) | 1109 | 2048×1024 | `assets/gen/stills/set_sky/set_sky_s1109.png` | 87.3 | 2026-12-09T07:28:49-05:00 |
| set_sky (refs: concept_cover) | 1110 | 2048×1024 | `assets/gen/stills/set_sky/set_sky_s1110.png` | 88.1 | 2026-12-09T07:30:17-05:00 |
| set_sky (refs: concept_cover) | 1111 | 2048×1024 | `assets/gen/stills/set_sky/set_sky_s1111.png` | 88.1 | 2026-12-09T07:31:45-05:00 |
| set_valley_fire (refs: concept_cover) | 1108 | 1920×1088 | `assets/gen/stills/set_valley_fire/set_valley_fire_s1108.png` | 89.4 | 2026-12-09T07:33:15-05:00 |
| set_valley_fire (refs: concept_cover) | 1109 | 1920×1088 | `assets/gen/stills/set_valley_fire/set_valley_fire_s1109.png` | 88.5 | 2026-12-09T07:34:43-05:00 |
| set_valley_fire (refs: concept_cover) | 1110 | 1920×1088 | `assets/gen/stills/set_valley_fire/set_valley_fire_s1110.png` | 92.9 | 2026-12-09T07:36:16-05:00 |
| set_valley_fire (refs: concept_cover) | 1111 | 1920×1088 | `assets/gen/stills/set_valley_fire/set_valley_fire_s1111.png` | 87.2 | 2026-12-09T07:37:43-05:00 |
| set_tower (refs: concept_cover) | 1108 | 1088×1920 | `assets/gen/stills/set_tower/set_tower_s1108.png` | 95.2 | 2026-12-09T07:39:19-05:00 |
| set_tower (refs: concept_cover) | 1109 | 1088×1920 | `assets/gen/stills/set_tower/set_tower_s1109.png` | 87.1 | 2026-12-09T07:40:46-05:00 |
| set_tower (refs: concept_cover) | 1110 | 1088×1920 | `assets/gen/stills/set_tower/set_tower_s1110.png` | 88.2 | 2026-12-09T07:42:14-05:00 |
| set_tower (refs: concept_cover) | 1111 | 1088×1920 | `assets/gen/stills/set_tower/set_tower_s1111.png` | 87.4 | 2026-12-09T07:43:41-05:00 |
| set_stair (refs: concept_cover) | 1108 | 1088×1920 | `assets/gen/stills/set_stair/set_stair_s1108.png` | 91.2 | 2026-12-09T07:45:12-05:00 |
| set_stair (refs: concept_cover) | 1109 | 1088×1920 | `assets/gen/stills/set_stair/set_stair_s1109.png` | 87.1 | 2026-12-09T07:46:40-05:00 |
| set_stair (refs: concept_cover) | 1110 | 1088×1920 | `assets/gen/stills/set_stair/set_stair_s1110.png` | 88.2 | 2026-12-09T07:48:08-05:00 |
| set_stair (refs: concept_cover) | 1111 | 1088×1920 | `assets/gen/stills/set_stair/set_stair_s1111.png` | 88.1 | 2026-12-09T07:49:36-05:00 |
| set_library (refs: concept_cover) | 1109 | 1920×1088 | `assets/gen/stills/set_library/set_library_s1109.png` | 91.2 | 2026-12-09T07:51:07-05:00 |
| set_library (refs: concept_cover) | 1110 | 1920×1088 | `assets/gen/stills/set_library/set_library_s1110.png` | 88.2 | 2026-12-09T07:52:35-05:00 |
| set_library (refs: concept_cover) | 1111 | 1920×1088 | `assets/gen/stills/set_library/set_library_s1111.png` | 88.2 | 2026-12-09T07:54:03-05:00 |
| set_vault (refs: concept_cover) | 1108 | 1920×1088 | `assets/gen/stills/set_vault/set_vault_s1108.png` | 92.2 | 2026-12-09T07:55:36-05:00 |
| set_vault (refs: concept_cover) | 1109 | 1920×1088 | `assets/gen/stills/set_vault/set_vault_s1109.png` | 88.1 | 2026-12-09T07:57:04-05:00 |
| set_vault (refs: concept_cover) | 1110 | 1920×1088 | `assets/gen/stills/set_vault/set_vault_s1110.png` | 87.4 | 2026-12-09T07:58:31-05:00 |
| set_vault (refs: concept_cover) | 1111 | 1920×1088 | `assets/gen/stills/set_vault/set_vault_s1111.png` | 88.1 | 2026-12-09T07:59:59-05:00 |
| set_mirror (refs: concept_cover) | 1108 | 1920×1088 | `assets/gen/stills/set_mirror/set_mirror_s1108.png` | 91.2 | 2026-12-09T08:01:31-05:00 |
| set_mirror (refs: concept_cover) | 1109 | 1920×1088 | `assets/gen/stills/set_mirror/set_mirror_s1109.png` | 91.2 | 2026-12-09T08:03:02-05:00 |
| set_mirror (refs: concept_cover) | 1110 | 1920×1088 | `assets/gen/stills/set_mirror/set_mirror_s1110.png` | 91.2 | 2026-12-09T08:04:33-05:00 |
| set_mirror (refs: concept_cover) | 1111 | 1920×1088 | `assets/gen/stills/set_mirror/set_mirror_s1111.png` | 91.3 | 2026-12-09T08:06:04-05:00 |
| set_towertop (refs: concept_cover) | 1108 | 1920×1088 | `assets/gen/stills/set_towertop/set_towertop_s1108.png` | 115.4 | 2026-12-09T08:08:00-05:00 |
| set_towertop (refs: concept_cover) | 1109 | 1920×1088 | `assets/gen/stills/set_towertop/set_towertop_s1109.png` | 90.2 | 2026-12-09T08:09:30-05:00 |
| set_towertop (refs: concept_cover) | 1110 | 1920×1088 | `assets/gen/stills/set_towertop/set_towertop_s1110.png` | 87.2 | 2026-12-09T08:10:57-05:00 |
| set_towertop (refs: concept_cover) | 1111 | 1920×1088 | `assets/gen/stills/set_towertop/set_towertop_s1111.png` | 87.2 | 2026-12-09T08:12:25-05:00 |
| prop_synth (refs: concept_cover) | 1108 | 1280×1280 | `assets/gen/stills/prop_synth/prop_synth_s1108.png` | 78.1 | 2026-12-09T08:13:43-05:00 |
| prop_synth (refs: concept_cover) | 1109 | 1280×1280 | `assets/gen/stills/prop_synth/prop_synth_s1109.png` | 74.4 | 2026-12-09T08:14:57-05:00 |
| prop_synth (refs: concept_cover) | 1110 | 1280×1280 | `assets/gen/stills/prop_synth/prop_synth_s1110.png` | 74.1 | 2026-12-09T08:16:11-05:00 |
| prop_synth (refs: concept_cover) | 1111 | 1280×1280 | `assets/gen/stills/prop_synth/prop_synth_s1111.png` | 74.1 | 2026-12-09T08:17:25-05:00 |
| popup_crystal (refs: concept_cover) | 1108 | 1280×1280 | `assets/gen/stills/popup_crystal/popup_crystal_s1108.png` | 84.3 | 2026-12-09T08:18:53-05:00 |
| popup_crystal (refs: concept_cover) | 1109 | 1280×1280 | `assets/gen/stills/popup_crystal/popup_crystal_s1109.png` | 74.2 | 2026-12-09T08:20:07-05:00 |
| popup_crystal (refs: concept_cover) | 1110 | 1280×1280 | `assets/gen/stills/popup_crystal/popup_crystal_s1110.png` | 74.1 | 2026-12-09T08:21:21-05:00 |
| popup_crystal (refs: concept_cover) | 1111 | 1280×1280 | `assets/gen/stills/popup_crystal/popup_crystal_s1111.png` | 74.1 | 2026-12-09T08:22:35-05:00 |
| popup_gold_hall (refs: concept_cover) | 1109 | 1280×1280 | `assets/gen/stills/popup_gold_hall/popup_gold_hall_s1109.png` | 77.1 | 2026-12-09T08:23:52-05:00 |
| popup_gold_hall (refs: concept_cover) | 1110 | 1280×1280 | `assets/gen/stills/popup_gold_hall/popup_gold_hall_s1110.png` | 74.1 | 2026-12-09T08:25:07-05:00 |
| popup_gold_hall (refs: concept_cover) | 1111 | 1280×1280 | `assets/gen/stills/popup_gold_hall/popup_gold_hall_s1111.png` | 73.4 | 2026-12-09T08:26:20-05:00 |
| popup_mirror (refs: concept_cover) | 1108 | 1280×1280 | `assets/gen/stills/popup_mirror/popup_mirror_s1108.png` | 76.1 | 2026-12-09T08:27:36-05:00 |
| popup_mirror (refs: concept_cover) | 1109 | 1280×1280 | `assets/gen/stills/popup_mirror/popup_mirror_s1109.png` | 73.3 | 2026-12-09T08:28:50-05:00 |
| popup_mirror (refs: concept_cover) | 1110 | 1280×1280 | `assets/gen/stills/popup_mirror/popup_mirror_s1110.png` | 74.2 | 2026-12-09T08:30:04-05:00 |
| popup_mirror (refs: concept_cover) | 1111 | 1280×1280 | `assets/gen/stills/popup_mirror/popup_mirror_s1111.png` | 74.3 | 2026-12-09T08:31:18-05:00 |
| popup_glass (refs: concept_cover) | 1108 | 1280×1280 | `assets/gen/stills/popup_glass/popup_glass_s1108.png` | 77.2 | 2026-12-09T08:32:35-05:00 |
| popup_glass (refs: concept_cover) | 1109 | 1280×1280 | `assets/gen/stills/popup_glass/popup_glass_s1109.png` | 74.1 | 2026-12-09T08:33:49-05:00 |
| popup_glass (refs: concept_cover) | 1110 | 1280×1280 | `assets/gen/stills/popup_glass/popup_glass_s1110.png` | 74.1 | 2026-12-09T08:35:04-05:00 |
| popup_glass (refs: concept_cover) | 1111 | 1280×1280 | `assets/gen/stills/popup_glass/popup_glass_s1111.png` | 73.3 | 2026-12-09T08:36:17-05:00 |
| fig_author (refs: concept_cover) | 1109 | 1024×1536 | `assets/gen/stills/fig_author/fig_author_s1109.png` | 82.1 | 2026-12-09T08:37:42-05:00 |
| fig_author (refs: concept_cover) | 1110 | 1024×1536 | `assets/gen/stills/fig_author/fig_author_s1110.png` | 75.1 | 2026-12-09T08:38:57-05:00 |
| fig_author (refs: concept_cover) | 1111 | 1024×1536 | `assets/gen/stills/fig_author/fig_author_s1111.png` | 76.1 | 2026-12-09T08:40:13-05:00 |
| fig_author_bust (refs: concept_cover) | 1108 | 1280×1280 | `assets/gen/stills/fig_author_bust/fig_author_bust_s1108.png` | 77.2 | 2026-12-09T08:41:31-05:00 |
| fig_author_bust (refs: concept_cover) | 1109 | 1280×1280 | `assets/gen/stills/fig_author_bust/fig_author_bust_s1109.png` | 74.1 | 2026-12-09T08:42:45-05:00 |
| fig_author_bust (refs: concept_cover) | 1110 | 1280×1280 | `assets/gen/stills/fig_author_bust/fig_author_bust_s1110.png` | 74.1 | 2026-12-09T08:43:59-05:00 |
| fig_author_bust (refs: concept_cover) | 1111 | 1280×1280 | `assets/gen/stills/fig_author_bust/fig_author_bust_s1111.png` | 74.1 | 2026-12-09T08:45:13-05:00 |
| fig_author_hand (refs: concept_cover) | 1108 | 1280×1280 | `assets/gen/stills/fig_author_hand/fig_author_hand_s1108.png` | 76.1 | 2026-12-09T08:46:29-05:00 |
| fig_author_hand (refs: concept_cover) | 1109 | 1280×1280 | `assets/gen/stills/fig_author_hand/fig_author_hand_s1109.png` | 74.1 | 2026-12-09T08:47:43-05:00 |
| fig_author_hand (refs: concept_cover) | 1110 | 1280×1280 | `assets/gen/stills/fig_author_hand/fig_author_hand_s1110.png` | 75.4 | 2026-12-09T08:48:59-05:00 |
| fig_author_hand (refs: concept_cover) | 1111 | 1280×1280 | `assets/gen/stills/fig_author_hand/fig_author_hand_s1111.png` | 75.6 | 2026-12-09T08:50:14-05:00 |
| fig_founder (refs: concept_cover) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder/fig_founder_s1108.png` | 80.2 | 2026-12-09T08:51:35-05:00 |
| fig_founder (refs: concept_cover) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder/fig_founder_s1109.png` | 76.4 | 2026-12-09T08:52:51-05:00 |
| fig_founder (refs: concept_cover) | 1110 | 1024×1536 | `assets/gen/stills/fig_founder/fig_founder_s1110.png` | 76.1 | 2026-12-09T08:54:07-05:00 |
| fig_founder (refs: concept_cover) | 1111 | 1024×1536 | `assets/gen/stills/fig_founder/fig_founder_s1111.png` | 76.1 | 2026-12-09T08:55:23-05:00 |
| fig_founder_arms (refs: concept_cover) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_arms/fig_founder_arms_s1108.png` | 81.2 | 2026-12-09T08:56:44-05:00 |
| fig_founder_arms (refs: concept_cover) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_arms/fig_founder_arms_s1109.png` | 76.1 | 2026-12-09T08:58:00-05:00 |
| fig_founder_arms (refs: concept_cover) | 1110 | 1024×1536 | `assets/gen/stills/fig_founder_arms/fig_founder_arms_s1110.png` | 76.1 | 2026-12-09T08:59:17-05:00 |
| fig_founder_arms (refs: concept_cover) | 1111 | 1024×1536 | `assets/gen/stills/fig_founder_arms/fig_founder_arms_s1111.png` | 76.2 | 2026-12-09T09:00:33-05:00 |
| fig_founder_bust (refs: concept_cover) | 1108 | 1280×1280 | `assets/gen/stills/fig_founder_bust/fig_founder_bust_s1108.png` | 83.2 | 2026-12-09T09:01:56-05:00 |
| fig_founder_bust (refs: concept_cover) | 1109 | 1280×1280 | `assets/gen/stills/fig_founder_bust/fig_founder_bust_s1109.png` | 75.2 | 2026-12-09T09:03:11-05:00 |
| fig_founder_bust (refs: concept_cover) | 1110 | 1280×1280 | `assets/gen/stills/fig_founder_bust/fig_founder_bust_s1110.png` | 74.4 | 2026-12-09T09:04:26-05:00 |
| fig_founder_bust (refs: concept_cover) | 1111 | 1280×1280 | `assets/gen/stills/fig_founder_bust/fig_founder_bust_s1111.png` | 75.1 | 2026-12-09T09:05:41-05:00 |
| fig_founder_hand (refs: concept_cover) | 1108 | 1280×1280 | `assets/gen/stills/fig_founder_hand/fig_founder_hand_s1108.png` | 76.3 | 2026-12-09T09:06:57-05:00 |
| fig_founder_hand (refs: concept_cover) | 1109 | 1280×1280 | `assets/gen/stills/fig_founder_hand/fig_founder_hand_s1109.png` | 75.1 | 2026-12-09T09:08:12-05:00 |
| fig_founder_hand (refs: concept_cover) | 1110 | 1280×1280 | `assets/gen/stills/fig_founder_hand/fig_founder_hand_s1110.png` | 75.1 | 2026-12-09T09:09:27-05:00 |
| fig_founder_hand (refs: concept_cover) | 1111 | 1280×1280 | `assets/gen/stills/fig_founder_hand/fig_founder_hand_s1111.png` | 74.5 | 2026-12-09T09:10:42-05:00 |
| fig_engineer (refs: concept_cover) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer/fig_engineer_s1108.png` | 80.2 | 2026-12-09T09:12:02-05:00 |
| fig_engineer (refs: concept_cover) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer/fig_engineer_s1109.png` | 76.1 | 2026-12-09T09:13:18-05:00 |
| fig_engineer (refs: concept_cover) | 1110 | 1024×1536 | `assets/gen/stills/fig_engineer/fig_engineer_s1110.png` | 76.1 | 2026-12-09T09:14:34-05:00 |
| fig_engineer (refs: concept_cover) | 1111 | 1024×1536 | `assets/gen/stills/fig_engineer/fig_engineer_s1111.png` | 76.1 | 2026-12-09T09:15:50-05:00 |
| fig_engineer_shout (refs: concept_cover) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_shout/fig_engineer_shout_s1108.png` | 78.1 | 2026-12-09T09:17:09-05:00 |
| fig_engineer_shout (refs: concept_cover) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_shout/fig_engineer_shout_s1109.png` | 76.1 | 2026-12-09T09:18:25-05:00 |
| fig_engineer_shout (refs: concept_cover) | 1110 | 1024×1536 | `assets/gen/stills/fig_engineer_shout/fig_engineer_shout_s1110.png` | 76.1 | 2026-12-09T09:19:41-05:00 |
| fig_engineer_shout (refs: concept_cover) | 1111 | 1024×1536 | `assets/gen/stills/fig_engineer_shout/fig_engineer_shout_s1111.png` | 76.1 | 2026-12-09T09:20:57-05:00 |
| fig_engineer_salute (refs: concept_cover) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_salute/fig_engineer_salute_s1108.png` | 79.2 | 2026-12-09T09:22:16-05:00 |
| fig_engineer_salute (refs: concept_cover) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_salute/fig_engineer_salute_s1109.png` | 75.4 | 2026-12-09T09:23:32-05:00 |
| fig_engineer_salute (refs: concept_cover) | 1110 | 1024×1536 | `assets/gen/stills/fig_engineer_salute/fig_engineer_salute_s1110.png` | 75.3 | 2026-12-09T09:24:47-05:00 |
| fig_engineer_salute (refs: concept_cover) | 1111 | 1024×1536 | `assets/gen/stills/fig_engineer_salute/fig_engineer_salute_s1111.png` | 75.1 | 2026-12-09T09:26:02-05:00 |
| fig_engineer_candle (refs: concept_cover) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_candle/fig_engineer_candle_s1108.png` | 77.2 | 2026-12-09T09:27:19-05:00 |
| fig_engineer_candle (refs: concept_cover) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_candle/fig_engineer_candle_s1109.png` | 75.1 | 2026-12-09T09:28:34-05:00 |
| fig_engineer_candle (refs: concept_cover) | 1110 | 1024×1536 | `assets/gen/stills/fig_engineer_candle/fig_engineer_candle_s1110.png` | 75.1 | 2026-12-09T09:29:50-05:00 |
| fig_engineer_candle (refs: concept_cover) | 1111 | 1024×1536 | `assets/gen/stills/fig_engineer_candle/fig_engineer_candle_s1111.png` | 75.1 | 2026-12-09T09:31:05-05:00 |
| fig_hire (refs: concept_cover) | 1108 | 1024×1536 | `assets/gen/stills/fig_hire/fig_hire_s1108.png` | 77.2 | 2026-12-09T09:32:22-05:00 |
| fig_hire (refs: concept_cover) | 1109 | 1024×1536 | `assets/gen/stills/fig_hire/fig_hire_s1109.png` | 75.1 | 2026-12-09T09:33:37-05:00 |
| fig_hire (refs: concept_cover) | 1110 | 1024×1536 | `assets/gen/stills/fig_hire/fig_hire_s1110.png` | 75.5 | 2026-12-09T09:34:53-05:00 |
| fig_hire (refs: concept_cover) | 1111 | 1024×1536 | `assets/gen/stills/fig_hire/fig_hire_s1111.png` | 78.6 | 2026-12-09T09:36:11-05:00 |
| fig_founder_bust_v2 (refs: concept_cover) | 1108 | 1280×1280 | `assets/gen/stills/fig_founder_bust/fig_founder_bust_v2_s1108.png` | 81.1 | 2026-12-09T10:02:13-05:00 |
| fig_founder_bust_v2 (refs: concept_cover) | 1109 | 1280×1280 | `assets/gen/stills/fig_founder_bust/fig_founder_bust_v2_s1109.png` | 73.1 | 2026-12-09T10:03:26-05:00 |
| fig_founder_bust_v2 (refs: concept_cover) | 1110 | 1280×1280 | `assets/gen/stills/fig_founder_bust/fig_founder_bust_v2_s1110.png` | 73.1 | 2026-12-09T10:04:39-05:00 |
| fig_founder_bust_v2 (refs: concept_cover) | 1111 | 1280×1280 | `assets/gen/stills/fig_founder_bust/fig_founder_bust_v2_s1111.png` | 73.1 | 2026-12-09T10:05:52-05:00 |
| fig_author_hand_v2 (refs: concept_cover) | 1108 | 1280×1280 | `assets/gen/stills/fig_author_hand/fig_author_hand_v2_s1108.png` | 77.1 | 2026-12-09T10:07:09-05:00 |
| fig_author_hand_v2 (refs: concept_cover) | 1109 | 1280×1280 | `assets/gen/stills/fig_author_hand/fig_author_hand_v2_s1109.png` | 73.1 | 2026-12-09T10:08:22-05:00 |
| fig_author_hand_v2 (refs: concept_cover) | 1110 | 1280×1280 | `assets/gen/stills/fig_author_hand/fig_author_hand_v2_s1110.png` | 73.1 | 2026-12-09T10:09:36-05:00 |
| fig_author_hand_v2 (refs: concept_cover) | 1111 | 1280×1280 | `assets/gen/stills/fig_author_hand/fig_author_hand_v2_s1111.png` | 73.1 | 2026-12-09T10:10:49-05:00 |
| fig_founder_hand_v2 (refs: concept_cover) | 1108 | 1280×1280 | `assets/gen/stills/fig_founder_hand/fig_founder_hand_v2_s1108.png` | 76.2 | 2026-12-09T10:12:05-05:00 |
| fig_founder_hand_v2 (refs: concept_cover) | 1109 | 1280×1280 | `assets/gen/stills/fig_founder_hand/fig_founder_hand_v2_s1109.png` | 73.3 | 2026-12-09T10:13:18-05:00 |
| fig_founder_hand_v2 (refs: concept_cover) | 1110 | 1280×1280 | `assets/gen/stills/fig_founder_hand/fig_founder_hand_v2_s1110.png` | 74.1 | 2026-12-09T10:14:32-05:00 |
| fig_founder_hand_v2 (refs: concept_cover) | 1111 | 1280×1280 | `assets/gen/stills/fig_founder_hand/fig_founder_hand_v2_s1111.png` | 74.1 | 2026-12-09T10:15:47-05:00 |
| fig_engineer_shout_v2 (refs: concept_cover) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_shout/fig_engineer_shout_v2_s1108.png` | 86.2 | 2026-12-09T10:17:30-05:00 |
| fig_engineer_shout_v2 (refs: concept_cover) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_shout/fig_engineer_shout_v2_s1109.png` | 76.1 | 2026-12-09T10:18:46-05:00 |
| fig_engineer_shout_v2 (refs: concept_cover) | 1110 | 1024×1536 | `assets/gen/stills/fig_engineer_shout/fig_engineer_shout_v2_s1110.png` | 76.1 | 2026-12-09T10:20:02-05:00 |
| fig_engineer_shout_v2 (refs: concept_cover) | 1111 | 1024×1536 | `assets/gen/stills/fig_engineer_shout/fig_engineer_shout_v2_s1111.png` | 76.1 | 2026-12-09T10:21:19-05:00 |
| set_stair_v2 (refs: concept_cover) | 1108 | 1088×1920 | `assets/gen/stills/set_stair/set_stair_v2_s1108.png` | 94.2 | 2026-12-09T10:43:48-05:00 |
| set_stair_v2 (refs: concept_cover) | 1109 | 1088×1920 | `assets/gen/stills/set_stair/set_stair_v2_s1109.png` | 86.3 | 2026-12-09T10:45:14-05:00 |
| set_stair_v2 (refs: concept_cover) | 1110 | 1088×1920 | `assets/gen/stills/set_stair/set_stair_v2_s1110.png` | 87.1 | 2026-12-09T10:46:41-05:00 |
| set_stair_v2 (refs: concept_cover) | 1111 | 1088×1920 | `assets/gen/stills/set_stair/set_stair_v2_s1111.png` | 87.1 | 2026-12-09T10:48:08-05:00 |
| concept_cover_v3 (refs: concept_cover) | 1108 | 1440×1440 | `assets/gen/stills/concept_cover/concept_cover_v3_s1108.png` | 93.4 | 2026-12-09T11:17:49-05:00 |
| concept_cover_v3 (refs: concept_cover) | 1109 | 1440×1440 | `assets/gen/stills/concept_cover/concept_cover_v3_s1109.png` | 86.1 | 2026-12-09T11:19:15-05:00 |
| concept_cover_v3 (refs: concept_cover) | 1110 | 1440×1440 | `assets/gen/stills/concept_cover/concept_cover_v3_s1110.png` | 86.1 | 2026-12-09T11:20:41-05:00 |
| concept_cover_v3 (refs: concept_cover) | 1111 | 1440×1440 | `assets/gen/stills/concept_cover/concept_cover_v3_s1111.png` | 86.1 | 2026-12-09T11:22:08-05:00 |
| set_tower_v2 (refs: concept_cover) | 1108 | 1088×1920 | `assets/gen/stills/set_tower/set_tower_v2_s1108.png` | 90.1 | 2026-12-09T11:23:38-05:00 |
| set_tower_v2 (refs: concept_cover) | 1109 | 1088×1920 | `assets/gen/stills/set_tower/set_tower_v2_s1109.png` | 86.1 | 2026-12-09T11:25:04-05:00 |
| set_tower_v2 (refs: concept_cover) | 1110 | 1088×1920 | `assets/gen/stills/set_tower/set_tower_v2_s1110.png` | 86.3 | 2026-12-09T11:26:30-05:00 |
| set_tower_v2 (refs: concept_cover) | 1111 | 1088×1920 | `assets/gen/stills/set_tower/set_tower_v2_s1111.png` | 86.2 | 2026-12-09T11:27:56-05:00 |
| set_library_v2 (refs: concept_cover) | 1108 | 1920×1088 | `assets/gen/stills/set_library/set_library_v2_s1108.png` | 90.1 | 2026-12-09T11:29:26-05:00 |
| set_library_v2 (refs: concept_cover) | 1109 | 1920×1088 | `assets/gen/stills/set_library/set_library_v2_s1109.png` | 86.1 | 2026-12-09T11:30:53-05:00 |
| set_library_v2 (refs: concept_cover) | 1110 | 1920×1088 | `assets/gen/stills/set_library/set_library_v2_s1110.png` | 86.3 | 2026-12-09T11:32:19-05:00 |
| set_library_v2 (refs: concept_cover) | 1111 | 1920×1088 | `assets/gen/stills/set_library/set_library_v2_s1111.png` | 88.1 | 2026-12-09T11:33:47-05:00 |
| set_towertop_v2 (refs: concept_cover) | 1108 | 1920×1088 | `assets/gen/stills/set_towertop/set_towertop_v2_s1108.png` | 94.2 | 2026-12-09T11:35:21-05:00 |
| set_towertop_v2 (refs: concept_cover) | 1109 | 1920×1088 | `assets/gen/stills/set_towertop/set_towertop_v2_s1109.png` | 93.2 | 2026-12-09T11:36:54-05:00 |
| set_towertop_v2 (refs: concept_cover) | 1110 | 1920×1088 | `assets/gen/stills/set_towertop/set_towertop_v2_s1110.png` | 95.2 | 2026-12-09T11:49:19-05:00 |
| set_towertop_v2 (refs: concept_cover) | 1111 | 1920×1088 | `assets/gen/stills/set_towertop/set_towertop_v2_s1111.png` | 87.4 | 2026-12-09T11:50:46-05:00 |
| set_towertop_v3 (refs: concept_cover) | 1108 | 1920×1088 | `assets/gen/stills/set_towertop/set_towertop_v3_s1108.png` | 94.4 | 2026-12-09T12:53:46-05:00 |
| set_towertop_v3 (refs: concept_cover) | 1109 | 1920×1088 | `assets/gen/stills/set_towertop/set_towertop_v3_s1109.png` | 86.3 | 2026-12-09T12:55:12-05:00 |
| set_towertop_v3 (refs: concept_cover) | 1110 | 1920×1088 | `assets/gen/stills/set_towertop/set_towertop_v3_s1110.png` | 86.1 | 2026-12-09T12:56:38-05:00 |
| set_towertop_v3 (refs: concept_cover) | 1111 | 1920×1088 | `assets/gen/stills/set_towertop/set_towertop_v3_s1111.png` | 87.4 | 2026-12-09T12:58:05-05:00 |
| surf_stone_wall (refs: concept_cover, set_library) | 1108 | 1536×1024 | `assets/gen/stills/surf_stone_wall/surf_stone_wall_s1108.png` | 110.2 | 2026-12-09T14:11:43-05:00 |
| surf_stone_wall (refs: concept_cover, set_library) | 1109 | 1536×1024 | `assets/gen/stills/surf_stone_wall/surf_stone_wall_s1109.png` | 103.3 | 2026-12-09T14:13:27-05:00 |
| surf_bookcase (refs: concept_cover, set_library) | 1108 | 1024×1536 | `assets/gen/stills/surf_bookcase/surf_bookcase_s1108.png` | 108.2 | 2026-12-09T14:15:15-05:00 |
| surf_bookcase (refs: concept_cover, set_library) | 1109 | 1024×1536 | `assets/gen/stills/surf_bookcase/surf_bookcase_s1109.png` | 108.1 | 2026-12-09T14:17:03-05:00 |
| surf_floor (refs: concept_cover, set_library) | 1108 | 1536×1536 | `assets/gen/stills/surf_floor/surf_floor_s1108.png` | 145.2 | 2026-12-09T14:19:28-05:00 |
| surf_floor (refs: concept_cover, set_library) | 1109 | 1536×1536 | `assets/gen/stills/surf_floor/surf_floor_s1109.png` | 144.2 | 2026-12-09T14:21:53-05:00 |
| surf_ceiling (refs: concept_cover, set_library) | 1108 | 1536×1536 | `assets/gen/stills/surf_ceiling/surf_ceiling_s1108.png` | 138.2 | 2026-12-09T14:24:11-05:00 |
| surf_ceiling (refs: concept_cover, set_library) | 1109 | 1536×1536 | `assets/gen/stills/surf_ceiling/surf_ceiling_s1109.png` | 135.3 | 2026-12-09T14:26:26-05:00 |
| surf_window (refs: concept_cover, set_library) | 1108 | 1024×1536 | `assets/gen/stills/surf_window/surf_window_s1108.png` | 107.2 | 2026-12-09T14:28:13-05:00 |
| surf_window (refs: concept_cover, set_library) | 1109 | 1024×1536 | `assets/gen/stills/surf_window/surf_window_s1109.png` | 104.1 | 2026-12-09T14:29:57-05:00 |
| surf_lamp (refs: concept_cover, set_library) | 1108 | 1024×1536 | `assets/gen/stills/surf_lamp/surf_lamp_s1108.png` | 105.1 | 2026-12-09T14:31:43-05:00 |
| surf_lamp (refs: concept_cover, set_library) | 1109 | 1024×1536 | `assets/gen/stills/surf_lamp/surf_lamp_s1109.png` | 104.1 | 2026-12-09T14:33:27-05:00 |
| repaint_library_test (refs: renders/m4/library/p4_f0001.png, set_library) | 1108 | 1536×864 | `assets/gen/stills/repaint_library_test/repaint_library_test_s1108.png` | 103.2 | 2026-12-09T17:08:16-05:00 |
| repaint_library_test (refs: renders/m4/library/p4_f0001.png, set_library) | 1109 | 1536×864 | `assets/gen/stills/repaint_library_test/repaint_library_test_s1109.png` | 96.1 | 2026-12-09T17:09:52-05:00 |
| repaint_library_clean (refs: assets/gen/stills/repaint_library_test/repaint_library_test_s1108.png) | 1108 | 1536×864 | `assets/gen/stills/repaint_library_clean/repaint_library_clean_s1108.png` | 87.0 | 2026-12-09T17:17:24-05:00 |
| repaint_library_clean (refs: assets/gen/stills/repaint_library_test/repaint_library_test_s1108.png) | 1109 | 1536×864 | `assets/gen/stills/repaint_library_clean/repaint_library_clean_s1109.png` | 67.5 | 2026-12-09T17:18:32-05:00 |
| repaint_stair_s7 (refs: renders/m4/stair/plate_f0001.png, set_stair) | 1108 | 1536×864 | `assets/gen/stills/repaint_stair_s7/repaint_stair_s7_s1108.png` | 105.2 | 2026-12-09T17:53:04-05:00 |
| repaint_stair_s7 (refs: renders/m4/stair/plate_f0001.png, set_stair) | 1109 | 1536×864 | `assets/gen/stills/repaint_stair_s7/repaint_stair_s7_s1109.png` | 96.1 | 2026-12-09T17:54:40-05:00 |
| repaint_stair_s7_clean (refs: assets/gen/stills/repaint_stair_s7/repaint_stair_s7_s1109.png) | 1108 | 1536×864 | `assets/gen/stills/repaint_stair_s7_clean/repaint_stair_s7_clean_s1108.png` | 81.9 | 2026-12-09T17:56:24-05:00 |
| repaint_stair_s7_clean (refs: assets/gen/stills/repaint_stair_s7/repaint_stair_s7_s1109.png) | 1109 | 1536×864 | `assets/gen/stills/repaint_stair_s7_clean/repaint_stair_s7_clean_s1109.png` | 67.5 | 2026-12-09T17:57:32-05:00 |
| ext_cover_clean (refs: concept_cover) | 1108 | 1440×1440 | `assets/gen/stills/ext_cover_clean/ext_cover_clean_s1108.png` | 93.2 | 2026-12-09T19:45:22-05:00 |
| ext_cover_clean (refs: concept_cover) | 1109 | 1440×1440 | `assets/gen/stills/ext_cover_clean/ext_cover_clean_s1109.png` | 86.4 | 2026-12-09T19:46:49-05:00 |
| repaint_ext_b (refs: renders/m4/exterior/srcB_none_f0150.png, concept_cover) | 1108 | 1440×1440 | `assets/gen/stills/repaint_ext_b/repaint_ext_b_s1108.png` | 129.2 | 2026-12-09T20:07:21-05:00 |
| repaint_ext_b (refs: renders/m4/exterior/srcB_none_f0150.png, concept_cover) | 1109 | 1440×1440 | `assets/gen/stills/repaint_ext_b/repaint_ext_b_s1109.png` | 123.2 | 2026-12-09T20:09:25-05:00 |
| repaint_ext_c (refs: renders/m4/exterior/srcC_none_f0370.png, concept_cover) | 1108 | 1440×1440 | `assets/gen/stills/repaint_ext_c/repaint_ext_c_s1108.png` | 130.5 | 2026-12-09T20:15:45-05:00 |
| repaint_ext_c (refs: renders/m4/exterior/srcC_none_f0370.png, concept_cover) | 1109 | 1440×1440 | `assets/gen/stills/repaint_ext_c/repaint_ext_c_s1109.png` | 124.2 | 2026-12-09T20:17:49-05:00 |
| repaint_ext_s6 (refs: renders/m4/exterior/plate6_f0001.png, concept_cover) | 1108 | 1536×864 | `assets/gen/stills/repaint_ext_s6/repaint_ext_s6_s1108.png` | 107.2 | 2026-12-09T20:37:19-05:00 |
| repaint_ext_s6 (refs: renders/m4/exterior/plate6_f0001.png, concept_cover) | 1109 | 1536×864 | `assets/gen/stills/repaint_ext_s6/repaint_ext_s6_s1109.png` | 97.2 | 2026-12-09T20:38:56-05:00 |
| sprite_cloud | 1108 | 1536×640 | `assets/gen/stills/sprite_cloud/sprite_cloud_s1108.png` | 38.1 | 2026-12-09T20:39:37-05:00 |
| sprite_cloud | 1109 | 1536×640 | `assets/gen/stills/sprite_cloud/sprite_cloud_s1109.png` | 29.4 | 2026-12-09T20:40:06-05:00 |
| sprite_cloud | 1110 | 1536×640 | `assets/gen/stills/sprite_cloud/sprite_cloud_s1110.png` | 29.0 | 2026-12-09T20:40:35-05:00 |
| repaint_towertop (refs: renders/m4/towertop/plate_f0001.png, set_towertop) | 1108 | 1536×864 | `assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png` | 105.2 | 2026-12-09T20:42:24-05:00 |
| repaint_towertop (refs: renders/m4/towertop/plate_f0001.png, set_towertop) | 1109 | 1536×864 | `assets/gen/stills/repaint_towertop/repaint_towertop_s1109.png` | 97.2 | 2026-12-09T20:44:01-05:00 |
| repaint_vault (refs: renders/m4/vault/plate_f0001.png, set_vault) | 1108 | 1536×864 | `assets/gen/stills/repaint_vault/repaint_vault_s1108.png` | 105.2 | 2026-12-09T20:45:49-05:00 |
| repaint_vault (refs: renders/m4/vault/plate_f0001.png, set_vault) | 1109 | 1536×864 | `assets/gen/stills/repaint_vault/repaint_vault_s1109.png` | 97.1 | 2026-12-09T20:47:26-05:00 |
| repaint_mirror (refs: renders/m4/mirror/plate_f0001.png, set_mirror) | 1108 | 1536×864 | `assets/gen/stills/repaint_mirror/repaint_mirror_s1108.png` | 105.2 | 2026-12-09T20:49:15-05:00 |
| repaint_mirror (refs: renders/m4/mirror/plate_f0001.png, set_mirror) | 1109 | 1536×864 | `assets/gen/stills/repaint_mirror/repaint_mirror_s1109.png` | 97.4 | 2026-12-09T20:50:52-05:00 |
| repaint_ext_b (refs: renders/m4/exterior/srcB_none_f0150.png, concept_cover) | 1108 | 1440×1440 | `assets/gen/stills/repaint_ext_b/repaint_ext_b_s1108.png` | 129.2 | 2026-12-09T21:49:20-05:00 |
| repaint_ext_b (refs: renders/m4/exterior/srcB_none_f0150.png, concept_cover) | 1109 | 1440×1440 | `assets/gen/stills/repaint_ext_b/repaint_ext_b_s1109.png` | 123.2 | 2026-12-09T21:51:23-05:00 |
| repaint_ext_s6 (refs: renders/m4/exterior/plate6_f0001.png, concept_cover) | 1108 | 1536×864 | `assets/gen/stills/repaint_ext_s6/repaint_ext_s6_s1108.png` | 104.2 | 2026-12-09T21:53:10-05:00 |
| repaint_ext_s6 (refs: renders/m4/exterior/plate6_f0001.png, concept_cover) | 1109 | 1536×864 | `assets/gen/stills/repaint_ext_s6/repaint_ext_s6_s1109.png` | 96.4 | 2026-12-09T21:54:46-05:00 |
| repaint_door_shut (refs: renders/m4/exterior/plate21_shut_f0001.png, set_tower) | 1108 | 1536×864 | `assets/gen/stills/repaint_door_shut/repaint_door_shut_s1108.png` | 105.2 | 2026-12-09T21:56:35-05:00 |
| repaint_door_shut (refs: renders/m4/exterior/plate21_shut_f0001.png, set_tower) | 1109 | 1536×864 | `assets/gen/stills/repaint_door_shut/repaint_door_shut_s1109.png` | 96.4 | 2026-12-09T21:58:11-05:00 |
| repaint_vault_clean (refs: assets/gen/stills/repaint_vault/repaint_vault_s1108.png) | 1108 | 1536×864 | `assets/gen/stills/repaint_vault_clean/repaint_vault_clean_s1108.png` | 76.1 | 2026-12-09T21:59:30-05:00 |
| repaint_vault_clean (refs: assets/gen/stills/repaint_vault/repaint_vault_s1108.png) | 1109 | 1536×864 | `assets/gen/stills/repaint_vault_clean/repaint_vault_clean_s1109.png` | 68.2 | 2026-12-09T22:00:39-05:00 |
| repaint_ext_b (refs: renders/m4/exterior/srcB_none_f0150.png, concept_cover) | 1108 | 1440×1440 | `assets/gen/stills/repaint_ext_b/repaint_ext_b_s1108.png` | 131.3 | 2026-12-09T22:04:15-05:00 |
| repaint_ext_b (refs: renders/m4/exterior/srcB_none_f0150.png, concept_cover) | 1109 | 1440×1440 | `assets/gen/stills/repaint_ext_b/repaint_ext_b_s1109.png` | 122.3 | 2026-12-09T22:06:17-05:00 |
| repaint_ext_s6 (refs: renders/m4/exterior/plate6_f0001.png, concept_cover) | 1108 | 1536×864 | `assets/gen/stills/repaint_ext_s6/repaint_ext_s6_s1108.png` | 103.4 | 2026-12-09T22:08:04-05:00 |
| repaint_ext_s6 (refs: renders/m4/exterior/plate6_f0001.png, concept_cover) | 1109 | 1536×864 | `assets/gen/stills/repaint_ext_s6/repaint_ext_s6_s1109.png` | 96.1 | 2026-12-09T22:09:40-05:00 |
| repaint_ext_c (refs: renders/m4/exterior/srcC_none_f0370.png, concept_cover) | 1108 | 1440×1440 | `assets/gen/stills/repaint_ext_c/repaint_ext_c_s1108.png` | 130.2 | 2026-12-09T22:13:24-05:00 |
| repaint_ext_c (refs: renders/m4/exterior/srcC_none_f0370.png, concept_cover) | 1109 | 1440×1440 | `assets/gen/stills/repaint_ext_c/repaint_ext_c_s1109.png` | 130.4 | 2026-12-09T22:15:35-05:00 |
| repaint_door_shut (refs: renders/m4/exterior/plate21_shut_f0001.png, set_tower) | 1108 | 1536×864 | `assets/gen/stills/repaint_door_shut/repaint_door_shut_s1108.png` | 109.6 | 2026-12-09T22:17:28-05:00 |
| repaint_door_shut (refs: renders/m4/exterior/plate21_shut_f0001.png, set_tower) | 1109 | 1536×864 | `assets/gen/stills/repaint_door_shut/repaint_door_shut_s1109.png` | 104.4 | 2026-12-09T22:19:12-05:00 |
| repaint_vault_clean (refs: renders/m4/vault/plate_bare_f0001.png, assets/gen/stills/repaint_vault/repaint_vault_s1108.png) | 1108 | 1536×864 | `assets/gen/stills/repaint_vault_clean/repaint_vault_clean_s1108.png` | 113.7 | 2026-12-09T22:21:09-05:00 |
| repaint_vault_clean (refs: renders/m4/vault/plate_bare_f0001.png, assets/gen/stills/repaint_vault/repaint_vault_s1108.png) | 1109 | 1536×864 | `assets/gen/stills/repaint_vault_clean/repaint_vault_clean_s1109.png` | 97.1 | 2026-12-09T22:22:46-05:00 |
| repaint_door_open (refs: renders/m4/exterior/plate21_open_f0001.png, assets/gen/stills/repaint_door_shut/repaint_door_shut_s1109.png) | 1108 | 1536×864 | `assets/gen/stills/repaint_door_open/repaint_door_open_s1108.png` | 104.1 | 2026-12-09T22:25:08-05:00 |
| repaint_door_open (refs: renders/m4/exterior/plate21_open_f0001.png, assets/gen/stills/repaint_door_shut/repaint_door_shut_s1109.png) | 1109 | 1536×864 | `assets/gen/stills/repaint_door_open/repaint_door_open_s1109.png` | 96.1 | 2026-12-09T22:26:44-05:00 |
| repaint_door_shut (refs: renders/m4/exterior/plate21_shut_f0001.png, assets/gen/cutouts/repaint_ext_c_matched.png) | 1108 | 1536×864 | `assets/gen/stills/repaint_door_shut/repaint_door_shut_s1108.png` | 104.2 | 2026-12-09T23:25:53-05:00 |
| repaint_door_shut (refs: renders/m4/exterior/plate21_shut_f0001.png, assets/gen/cutouts/repaint_ext_c_matched.png) | 1109 | 1536×864 | `assets/gen/stills/repaint_door_shut/repaint_door_shut_s1109.png` | 97.1 | 2026-12-09T23:27:31-05:00 |
| repaint_door_shut (refs: renders/m4/exterior/plate21_shut_f0001.png, assets/gen/cutouts/repaint_ext_c_matched.png) | 1110 | 1536×864 | `assets/gen/stills/repaint_door_shut/repaint_door_shut_s1110.png` | 96.1 | 2026-12-09T23:29:07-05:00 |
| repaint_door_open (refs: renders/m4/exterior/plate21_open_f0001.png, assets/gen/stills/repaint_door_shut/repaint_door_shut_s1108.png) | 1108 | 1536×864 | `assets/gen/stills/repaint_door_open/repaint_door_open_s1108.png` | 108.4 | 2026-12-09T23:57:39-05:00 |
| repaint_door_open (refs: renders/m4/exterior/plate21_open_f0001.png, assets/gen/stills/repaint_door_shut/repaint_door_shut_s1108.png) | 1109 | 1536×864 | `assets/gen/stills/repaint_door_open/repaint_door_open_s1109.png` | 103.3 | 2026-12-09T23:59:23-05:00 |
| repaint_door_open (refs: renders/m4/exterior/plate21_open_f0001.png, assets/gen/stills/repaint_door_shut/repaint_door_shut_s1108.png) | 1110 | 1536×864 | `assets/gen/stills/repaint_door_open/repaint_door_open_s1110.png` | 104.5 | 2026-12-10T00:01:07-05:00 |
| fig_founder_walk2 (refs: assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_walk2/fig_founder_walk2_s1108.png` | 82.1 | 2026-12-10T07:25:45-05:00 |
| fig_founder_walk2_v2 (refs: assets/gen/stills/fig_founder/fig_founder_s1109.png, assets/gen/poses/walk2.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_walk2/fig_founder_walk2_v2_s1108.png` | 109.4 | 2026-12-10T07:29:06-05:00 |
| fig_founder_walk3_v2 (refs: assets/gen/stills/fig_founder/fig_founder_s1109.png, assets/gen/poses/walk3.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_walk3/fig_founder_walk3_v2_s1108.png` | 106.4 | 2026-12-10T07:30:53-05:00 |
| fig_founder_walk4_v2 (refs: assets/gen/stills/fig_founder/fig_founder_s1109.png, assets/gen/poses/walk4.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_walk4/fig_founder_walk4_v2_s1108.png` | 105.4 | 2026-12-10T07:32:38-05:00 |
| fig_founder_walk2_v3 (refs: assets/gen/poses/fig_founder_walk2.png, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_walk2/fig_founder_walk2_v3_s1108.png` | 110.2 | 2026-12-10T07:35:45-05:00 |
| fig_founder_walk2_v4 (refs: assets/gen/poses/fig_founder_walk2.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_walk2/fig_founder_walk2_v4_s1108.png` | 82.1 | 2026-12-10T07:37:36-05:00 |
| fig_founder_walk3_v4 (refs: assets/gen/poses/fig_founder_walk3.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_walk3/fig_founder_walk3_v4_s1108.png` | 77.1 | 2026-12-10T07:38:53-05:00 |
| fig_founder_walk4_v4 (refs: assets/gen/poses/fig_founder_walk4.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_walk4/fig_founder_walk4_v4_s1108.png` | 77.2 | 2026-12-10T07:40:10-05:00 |
| fig_engineer_walk2_v4 (refs: assets/gen/poses/fig_engineer_walk2.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_walk2/fig_engineer_walk2_v4_s1108.png` | 77.1 | 2026-12-10T07:41:27-05:00 |
| fig_engineer_walk3_v4 (refs: assets/gen/poses/fig_engineer_walk3.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_walk3/fig_engineer_walk3_v4_s1108.png` | 77.1 | 2026-12-10T07:42:45-05:00 |
| fig_engineer_walk4_v4 (refs: assets/gen/poses/fig_engineer_walk4.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_walk4/fig_engineer_walk4_v4_s1108.png` | 77.1 | 2026-12-10T07:44:02-05:00 |
| fig_founder_walk1_v4 (refs: assets/gen/poses/fig_founder_walk1.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_walk1/fig_founder_walk1_v4_s1108.png` | 80.3 | 2026-12-10T07:49:41-05:00 |
| fig_founder_walk4_v5 (refs: assets/gen/poses/fig_founder_walk4.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_walk4/fig_founder_walk4_v5_s1108.png` | 77.2 | 2026-12-10T07:50:58-05:00 |
| fig_engineer_walk1_v4 (refs: assets/gen/poses/fig_engineer_walk1.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_walk1/fig_engineer_walk1_v4_s1108.png` | 77.1 | 2026-12-10T07:52:15-05:00 |
| fig_engineer_walk4_v5 (refs: assets/gen/poses/fig_engineer_walk4.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_walk4/fig_engineer_walk4_v5_s1108.png` | 76.1 | 2026-12-10T07:53:31-05:00 |
| fig_founder_stride0 (refs: assets/gen/poses/fig_founder_stride0.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_stride0/fig_founder_stride0_s1108.png` | 79.3 | 2026-12-10T09:56:46-05:00 |
| fig_founder_stride1 (refs: assets/gen/poses/fig_founder_stride1.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_stride1/fig_founder_stride1_s1108.png` | 77.1 | 2026-12-10T09:58:04-05:00 |
| fig_founder_stride2 (refs: assets/gen/poses/fig_founder_stride2.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_stride2/fig_founder_stride2_s1108.png` | 76.1 | 2026-12-10T09:59:20-05:00 |
| fig_founder_stride3 (refs: assets/gen/poses/fig_founder_stride3.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_stride3/fig_founder_stride3_s1108.png` | 76.1 | 2026-12-10T10:00:36-05:00 |
| fig_founder_stride4 (refs: assets/gen/poses/fig_founder_stride4.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_stride4/fig_founder_stride4_s1108.png` | 76.1 | 2026-12-10T10:01:52-05:00 |
| fig_founder_stride5 (refs: assets/gen/poses/fig_founder_stride5.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_stride5/fig_founder_stride5_s1108.png` | 77.1 | 2026-12-10T10:03:09-05:00 |
| fig_founder_stride6 (refs: assets/gen/poses/fig_founder_stride6.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_stride6/fig_founder_stride6_s1108.png` | 76.1 | 2026-12-10T10:04:25-05:00 |
| fig_founder_stride7 (refs: assets/gen/poses/fig_founder_stride7.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_stride7/fig_founder_stride7_s1108.png` | 76.1 | 2026-12-10T10:05:41-05:00 |
| fig_founder_climb0 (refs: assets/gen/poses/fig_founder_climb0.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climb0/fig_founder_climb0_s1108.png` | 76.1 | 2026-12-10T10:06:57-05:00 |
| fig_founder_climb1 (refs: assets/gen/poses/fig_founder_climb1.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climb1/fig_founder_climb1_s1108.png` | 75.3 | 2026-12-10T10:08:13-05:00 |
| fig_founder_climb2 (refs: assets/gen/poses/fig_founder_climb2.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climb2/fig_founder_climb2_s1108.png` | 76.1 | 2026-12-10T10:09:29-05:00 |
| fig_founder_climb3 (refs: assets/gen/poses/fig_founder_climb3.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climb3/fig_founder_climb3_s1108.png` | 76.1 | 2026-12-10T10:10:45-05:00 |
| fig_founder_climb4 (refs: assets/gen/poses/fig_founder_climb4.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climb4/fig_founder_climb4_s1108.png` | 84.2 | 2026-12-10T10:12:09-05:00 |
| fig_founder_climb5 (refs: assets/gen/poses/fig_founder_climb5.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climb5/fig_founder_climb5_s1108.png` | 84.7 | 2026-12-10T10:13:34-05:00 |
| fig_founder_climb6 (refs: assets/gen/poses/fig_founder_climb6.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climb6/fig_founder_climb6_s1108.png` | 86.7 | 2026-12-10T10:15:01-05:00 |
| fig_founder_climb7 (refs: assets/gen/poses/fig_founder_climb7.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climb7/fig_founder_climb7_s1108.png` | 86.7 | 2026-12-10T10:16:27-05:00 |
| fig_engineer_stride0 (refs: assets/gen/poses/fig_engineer_stride0.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_stride0/fig_engineer_stride0_s1108.png` | 86.3 | 2026-12-10T10:17:54-05:00 |
| fig_engineer_stride1 (refs: assets/gen/poses/fig_engineer_stride1.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_stride1/fig_engineer_stride1_s1108.png` | 84.3 | 2026-12-10T10:19:18-05:00 |
| fig_engineer_stride2 (refs: assets/gen/poses/fig_engineer_stride2.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_stride2/fig_engineer_stride2_s1108.png` | 85.2 | 2026-12-10T10:20:43-05:00 |
| fig_engineer_stride3 (refs: assets/gen/poses/fig_engineer_stride3.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_stride3/fig_engineer_stride3_s1108.png` | 85.2 | 2026-12-10T10:22:09-05:00 |
| fig_engineer_stride4 (refs: assets/gen/poses/fig_engineer_stride4.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_stride4/fig_engineer_stride4_s1108.png` | 82.2 | 2026-12-10T10:23:31-05:00 |
| fig_engineer_stride5 (refs: assets/gen/poses/fig_engineer_stride5.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_stride5/fig_engineer_stride5_s1108.png` | 77.2 | 2026-12-10T10:24:48-05:00 |
| fig_engineer_stride6 (refs: assets/gen/poses/fig_engineer_stride6.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_stride6/fig_engineer_stride6_s1108.png` | 77.2 | 2026-12-10T10:26:05-05:00 |
| fig_engineer_stride7 (refs: assets/gen/poses/fig_engineer_stride7.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_stride7/fig_engineer_stride7_s1108.png` | 96.6 | 2026-12-10T10:27:42-05:00 |
| fig_engineer_climb0 (refs: assets/gen/poses/fig_engineer_climb0.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climb0/fig_engineer_climb0_s1108.png` | 109.9 | 2026-12-10T10:29:32-05:00 |
| fig_engineer_climb1 (refs: assets/gen/poses/fig_engineer_climb1.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climb1/fig_engineer_climb1_s1108.png` | 109.5 | 2026-12-10T10:31:21-05:00 |
| fig_engineer_climb2 (refs: assets/gen/poses/fig_engineer_climb2.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climb2/fig_engineer_climb2_s1108.png` | 96.3 | 2026-12-10T10:32:58-05:00 |
| fig_engineer_climb3 (refs: assets/gen/poses/fig_engineer_climb3.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climb3/fig_engineer_climb3_s1108.png` | 76.2 | 2026-12-10T10:34:14-05:00 |
| fig_engineer_climb4 (refs: assets/gen/poses/fig_engineer_climb4.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climb4/fig_engineer_climb4_s1108.png` | 76.2 | 2026-12-10T10:35:30-05:00 |
| fig_engineer_climb5 (refs: assets/gen/poses/fig_engineer_climb5.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climb5/fig_engineer_climb5_s1108.png` | 78.2 | 2026-12-10T10:36:48-05:00 |
| fig_engineer_climb6 (refs: assets/gen/poses/fig_engineer_climb6.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climb6/fig_engineer_climb6_s1108.png` | 81.2 | 2026-12-10T10:38:09-05:00 |
| fig_engineer_climb7 (refs: assets/gen/poses/fig_engineer_climb7.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climb7/fig_engineer_climb7_s1108.png` | 81.2 | 2026-12-10T10:39:31-05:00 |
| fig_founder_stage (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_stage/fig_founder_stage_s1108.png` | 110.2 | 2026-12-10T10:54:05-05:00 |
| fig_founder_stage (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_stage/fig_founder_stage_s1109.png` | 104.2 | 2026-12-10T10:55:50-05:00 |
| fig_founder_stage (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1110 | 1024×1536 | `assets/gen/stills/fig_founder_stage/fig_founder_stage_s1110.png` | 104.1 | 2026-12-10T10:57:34-05:00 |
| fig_founder_stage (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1111 | 1024×1536 | `assets/gen/stills/fig_founder_stage/fig_founder_stage_s1111.png` | 103.3 | 2026-12-10T10:59:17-05:00 |
| fig_author_profile (refs: concept_cover, assets/gen/stills/fig_author/fig_author_s1109.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_author_profile/fig_author_profile_s1108.png` | 113.5 | 2026-12-10T11:01:11-05:00 |
| fig_author_profile (refs: concept_cover, assets/gen/stills/fig_author/fig_author_s1109.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_author_profile/fig_author_profile_s1109.png` | 113.9 | 2026-12-10T11:03:05-05:00 |
| fig_author_profile (refs: concept_cover, assets/gen/stills/fig_author/fig_author_s1109.png) | 1110 | 1024×1536 | `assets/gen/stills/fig_author_profile/fig_author_profile_s1110.png` | 113.4 | 2026-12-10T11:04:58-05:00 |
| fig_author_back (refs: concept_cover, assets/gen/stills/fig_author/fig_author_s1109.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_author_back/fig_author_back_s1108.png` | 127.7 | 2026-12-10T11:07:06-05:00 |
| fig_author_back (refs: concept_cover, assets/gen/stills/fig_author/fig_author_s1109.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_author_back/fig_author_back_s1109.png` | 112.6 | 2026-12-10T11:08:58-05:00 |
| fig_author_back (refs: concept_cover, assets/gen/stills/fig_author/fig_author_s1109.png) | 1110 | 1024×1536 | `assets/gen/stills/fig_author_back/fig_author_back_s1110.png` | 105.2 | 2026-12-10T11:10:44-05:00 |
| repaint_book (refs: renders/m4/book/plate_f0001.png, set_library) | 1108 | 1536×864 | `assets/gen/stills/repaint_book/repaint_book_s1108.png` | 109.3 | 2026-12-10T12:14:11-05:00 |
| repaint_book (refs: renders/m4/book/plate_f0001.png, set_library) | 1109 | 1536×864 | `assets/gen/stills/repaint_book/repaint_book_s1109.png` | 96.2 | 2026-12-10T12:15:47-05:00 |
| repaint_book (refs: renders/m4/book/plate_f0001.png, set_library) | 1110 | 1536×864 | `assets/gen/stills/repaint_book/repaint_book_s1110.png` | 96.1 | 2026-12-10T12:17:23-05:00 |
| repaint_book_thin (refs: archive/m4/book_plate_v2/plate_f0001.png, set_library) | 1108 | 1536×864 | `assets/gen/stills/repaint_book_thin/repaint_book_thin_s1108.png` | 112.0 | 2026-12-10T12:23:28-05:00 |
| repaint_book_thin (refs: archive/m4/book_plate_v2/plate_f0001.png, set_library) | 1109 | 1536×864 | `assets/gen/stills/repaint_book_thin/repaint_book_thin_s1109.png` | 96.5 | 2026-12-10T12:25:04-05:00 |
| repaint_book_thin (refs: archive/m4/book_plate_v2/plate_f0001.png, set_library) | 1110 | 1536×864 | `assets/gen/stills/repaint_book_thin/repaint_book_thin_s1110.png` | 96.2 | 2026-12-10T12:26:41-05:00 |
| prop_bell (refs: concept_cover) | 1108 | 1024×1280 | `assets/gen/stills/prop_bell/prop_bell_s1108.png` | 76.1 | 2026-12-10T14:41:57-05:00 |
| prop_bell (refs: concept_cover) | 1109 | 1024×1280 | `assets/gen/stills/prop_bell/prop_bell_s1109.png` | 73.2 | 2026-12-10T14:43:11-05:00 |
| prop_bell (refs: concept_cover) | 1110 | 1024×1280 | `assets/gen/stills/prop_bell/prop_bell_s1110.png` | 66.3 | 2026-12-10T14:44:17-05:00 |
| prop_banner (refs: concept_cover) | 1108 | 768×1536 | `assets/gen/stills/prop_banner/prop_banner_s1108.png` | 63.4 | 2026-12-10T14:45:20-05:00 |
| prop_banner (refs: concept_cover) | 1109 | 768×1536 | `assets/gen/stills/prop_banner/prop_banner_s1109.png` | 60.1 | 2026-12-10T14:46:20-05:00 |
| prop_banner (refs: concept_cover) | 1110 | 768×1536 | `assets/gen/stills/prop_banner/prop_banner_s1110.png` | 60.1 | 2026-12-10T14:47:21-05:00 |
| prop_scaffold (refs: concept_cover) | 1108 | 1280×1280 | `assets/gen/stills/prop_scaffold/prop_scaffold_s1108.png` | 76.1 | 2026-12-10T14:48:37-05:00 |
| prop_scaffold (refs: concept_cover) | 1109 | 1280×1280 | `assets/gen/stills/prop_scaffold/prop_scaffold_s1109.png` | 74.1 | 2026-12-10T14:49:51-05:00 |
| prop_scaffold (refs: concept_cover) | 1110 | 1280×1280 | `assets/gen/stills/prop_scaffold/prop_scaffold_s1110.png` | 74.1 | 2026-12-10T14:51:05-05:00 |
| prop_crane (refs: concept_cover) | 1108 | 1280×1280 | `assets/gen/stills/prop_crane/prop_crane_s1108.png` | 77.1 | 2026-12-10T14:52:22-05:00 |
| prop_crane (refs: concept_cover) | 1109 | 1280×1280 | `assets/gen/stills/prop_crane/prop_crane_s1109.png` | 74.2 | 2026-12-10T14:53:36-05:00 |
| prop_crane (refs: concept_cover) | 1110 | 1280×1280 | `assets/gen/stills/prop_crane/prop_crane_s1110.png` | 74.1 | 2026-12-10T14:54:50-05:00 |
| prop_conveyor (refs: concept_cover) | 1108 | 1536×768 | `assets/gen/stills/prop_conveyor/prop_conveyor_s1108.png` | 68.5 | 2026-12-10T14:55:59-05:00 |
| prop_conveyor (refs: concept_cover) | 1109 | 1536×768 | `assets/gen/stills/prop_conveyor/prop_conveyor_s1109.png` | 66.2 | 2026-12-10T14:57:05-05:00 |
| prop_conveyor (refs: concept_cover) | 1110 | 1536×768 | `assets/gen/stills/prop_conveyor/prop_conveyor_s1110.png` | 65.7 | 2026-12-10T14:58:11-05:00 |
| prop_box (refs: concept_cover) | 1108 | 1024×1024 | `assets/gen/stills/prop_box/prop_box_s1108.png` | 63.3 | 2026-12-10T14:59:14-05:00 |
| prop_box (refs: concept_cover) | 1109 | 1024×1024 | `assets/gen/stills/prop_box/prop_box_s1109.png` | 57.1 | 2026-12-10T15:00:11-05:00 |
| prop_box (refs: concept_cover) | 1110 | 1024×1024 | `assets/gen/stills/prop_box/prop_box_s1110.png` | 57.1 | 2026-12-10T15:01:08-05:00 |
| bin_sleeve_1 | 1108 | 1024×1024 | `assets/gen/stills/bin_sleeve_1/bin_sleeve_1_s1108.png` | 33.1 | 2026-12-10T15:01:41-05:00 |
| bin_sleeve_2 | 1108 | 1024×1024 | `assets/gen/stills/bin_sleeve_2/bin_sleeve_2_s1108.png` | 31.2 | 2026-12-10T15:02:13-05:00 |
| bin_sleeve_3 | 1108 | 1024×1024 | `assets/gen/stills/bin_sleeve_3/bin_sleeve_3_s1108.png` | 31.1 | 2026-12-10T15:02:44-05:00 |
| bin_sleeve_4 | 1108 | 1024×1024 | `assets/gen/stills/bin_sleeve_4/bin_sleeve_4_s1108.png` | 31.1 | 2026-12-10T15:03:15-05:00 |
| bin_sleeve_5 | 1108 | 1024×1024 | `assets/gen/stills/bin_sleeve_5/bin_sleeve_5_s1108.png` | 31.1 | 2026-12-10T15:03:46-05:00 |
| bin_sleeve_6 | 1108 | 1024×1024 | `assets/gen/stills/bin_sleeve_6/bin_sleeve_6_s1108.png` | 31.1 | 2026-12-10T15:04:17-05:00 |
| bin_sleeve_7 | 1108 | 1024×1024 | `assets/gen/stills/bin_sleeve_7/bin_sleeve_7_s1108.png` | 32.1 | 2026-12-10T15:04:49-05:00 |
| bin_sleeve_8 | 1108 | 1024×1024 | `assets/gen/stills/bin_sleeve_8/bin_sleeve_8_s1108.png` | 35.2 | 2026-12-10T15:05:24-05:00 |
| repaint_towertop_clean (refs: assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png) | 1108 | 1536×864 | `assets/gen/stills/repaint_towertop_clean/repaint_towertop_clean_s1108.png` | 76.1 | 2026-12-10T20:04:09-05:00 |
| repaint_towertop_clean (refs: assets/gen/stills/repaint_towertop/repaint_towertop_s1108.png) | 1109 | 1536×864 | `assets/gen/stills/repaint_towertop_clean/repaint_towertop_clean_s1109.png` | 67.2 | 2026-12-10T20:05:16-05:00 |
| prop_box_open (refs: concept_cover, assets/gen/stills/prop_box/prop_box_s1108.png) | 1108 | 1024×1024 | `assets/gen/stills/prop_box_open/prop_box_open_s1108.png` | 90.4 | 2026-12-10T20:06:46-05:00 |
| prop_box_open (refs: concept_cover, assets/gen/stills/prop_box/prop_box_s1108.png) | 1109 | 1024×1024 | `assets/gen/stills/prop_box_open/prop_box_open_s1109.png` | 87.2 | 2026-12-10T20:08:13-05:00 |
| prop_box_open (refs: concept_cover, assets/gen/stills/prop_box/prop_box_s1108.png) | 1110 | 1024×1024 | `assets/gen/stills/prop_box_open/prop_box_open_s1110.png` | 87.2 | 2026-12-10T20:09:41-05:00 |
| prop_box_open (refs: concept_cover, assets/gen/stills/prop_box/prop_box_s1108.png) | 1111 | 1024×1024 | `assets/gen/stills/prop_box_open/prop_box_open_s1111.png` | 87.3 | 2026-12-10T20:11:08-05:00 |
| fig_founder_reach (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1108 | 1536×1024 | `assets/gen/stills/fig_founder_reach/fig_founder_reach_s1108.png` | 106.2 | 2026-12-10T20:12:54-05:00 |
| fig_founder_reach (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1109 | 1536×1024 | `assets/gen/stills/fig_founder_reach/fig_founder_reach_s1109.png` | 106.4 | 2026-12-10T20:14:40-05:00 |
| fig_founder_reach (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1110 | 1536×1024 | `assets/gen/stills/fig_founder_reach/fig_founder_reach_s1110.png` | 105.3 | 2026-12-10T20:16:26-05:00 |
| fig_founder_reach (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1111 | 1536×1024 | `assets/gen/stills/fig_founder_reach/fig_founder_reach_s1111.png` | 104.1 | 2026-12-10T20:18:10-05:00 |
| fig_founder_arm (refs: concept_cover, assets/gen/stills/fig_founder_hand/fig_founder_hand_v2_s1110.png) | 1108 | 1536×768 | `assets/gen/stills/fig_founder_arm/fig_founder_arm_s1108.png` | 96.1 | 2026-12-10T20:19:46-05:00 |
| fig_founder_arm (refs: concept_cover, assets/gen/stills/fig_founder_hand/fig_founder_hand_v2_s1110.png) | 1109 | 1536×768 | `assets/gen/stills/fig_founder_arm/fig_founder_arm_s1109.png` | 93.1 | 2026-12-10T20:21:19-05:00 |
| fig_founder_arm (refs: concept_cover, assets/gen/stills/fig_founder_hand/fig_founder_hand_v2_s1110.png) | 1110 | 1536×768 | `assets/gen/stills/fig_founder_arm/fig_founder_arm_s1110.png` | 107.6 | 2026-12-10T20:23:07-05:00 |
| fig_founder_arm (refs: concept_cover, assets/gen/stills/fig_founder_hand/fig_founder_hand_v2_s1110.png) | 1111 | 1536×768 | `assets/gen/stills/fig_founder_arm/fig_founder_arm_s1111.png` | 109.9 | 2026-12-10T20:24:57-05:00 |
| repaint_stair_s7_treads (refs: assets/gen/stills/repaint_stair_s7/repaint_stair_s7_s1109.png) | 1108 | 1536×864 | `assets/gen/stills/repaint_stair_s7_treads/repaint_stair_s7_treads_s1108.png` | 76.2 | 2026-12-10T21:41:41-05:00 |
| repaint_stair_s7_treads (refs: assets/gen/stills/repaint_stair_s7/repaint_stair_s7_s1109.png) | 1109 | 1536×864 | `assets/gen/stills/repaint_stair_s7_treads/repaint_stair_s7_treads_s1109.png` | 68.1 | 2026-12-10T21:42:49-05:00 |
| repaint_library_close (refs: renders/m4/library/kclose_f0001.png, set_library) | 1108 | 1536×1152 | `assets/gen/stills/repaint_library_close/repaint_library_close_s1108.png` | 116.3 | 2026-12-10T21:44:45-05:00 |
| repaint_library_close (refs: renders/m4/library/kclose_f0001.png, set_library) | 1109 | 1536×1152 | `assets/gen/stills/repaint_library_close/repaint_library_close_s1109.png` | 112.4 | 2026-12-10T21:46:37-05:00 |
| repaint_library_row (refs: renders/m4/library/krow_f0001.png, set_library) | 1108 | 1536×864 | `assets/gen/stills/repaint_library_row/repaint_library_row_s1108.png` | 101.2 | 2026-12-10T21:48:19-05:00 |
| repaint_library_row (refs: renders/m4/library/krow_f0001.png, set_library) | 1109 | 1536×864 | `assets/gen/stills/repaint_library_row/repaint_library_row_s1109.png` | 97.2 | 2026-12-10T21:49:56-05:00 |
| repaint_library_s30 (refs: renders/m4/library/k30_f0001.png, set_library) | 1108 | 1536×864 | `assets/gen/stills/repaint_library_s30/repaint_library_s30_s1108.png` | 100.4 | 2026-12-10T21:51:36-05:00 |
| repaint_library_s30 (refs: renders/m4/library/k30_f0001.png, set_library) | 1109 | 1536×864 | `assets/gen/stills/repaint_library_s30/repaint_library_s30_s1109.png` | 97.1 | 2026-12-10T21:53:13-05:00 |
| repaint_library_s62 (refs: renders/m4/library/k62_f0001.png, set_library) | 1108 | 1536×864 | `assets/gen/stills/repaint_library_s62/repaint_library_s62_s1108.png` | 100.2 | 2026-12-10T21:54:54-05:00 |
| repaint_library_s62 (refs: renders/m4/library/k62_f0001.png, set_library) | 1109 | 1536×864 | `assets/gen/stills/repaint_library_s62/repaint_library_s62_s1109.png` | 97.2 | 2026-12-10T21:56:31-05:00 |
| repaint_library_close_clean (refs: assets/gen/stills/repaint_library_close/repaint_library_close_s1108.png) | 1108 | 1536×1152 | `assets/gen/stills/repaint_library_close_clean/repaint_library_close_clean_s1108.png` | 82.2 | 2026-12-10T21:57:53-05:00 |
| repaint_library_close_clean (refs: assets/gen/stills/repaint_library_close/repaint_library_close_s1108.png) | 1109 | 1536×1152 | `assets/gen/stills/repaint_library_close_clean/repaint_library_close_clean_s1109.png` | 78.1 | 2026-12-10T21:59:11-05:00 |
| repaint_library_close_clean (refs: assets/gen/stills/repaint_library_close/repaint_library_close_s1109.png) | 1108 | 1536×1152 | `assets/gen/stills/repaint_library_close_clean/repaint_library_close_clean_s1108.png` | 95.6 | 2026-12-10T22:34:57-05:00 |
| repaint_library_close_clean (refs: assets/gen/stills/repaint_library_close/repaint_library_close_s1109.png) | 1109 | 1536×1152 | `assets/gen/stills/repaint_library_close_clean/repaint_library_close_clean_s1109.png` | 82.2 | 2026-12-10T22:36:19-05:00 |
| repaint_library_s30b (refs: renders/m4/library/k30_f0001.png, set_library) | 1108 | 1536×864 | `assets/gen/stills/repaint_library_s30b/repaint_library_s30b_s1108.png` | 107.5 | 2026-12-10T22:38:06-05:00 |
| repaint_library_s30b (refs: renders/m4/library/k30_f0001.png, set_library) | 1109 | 1536×864 | `assets/gen/stills/repaint_library_s30b/repaint_library_s30b_s1109.png` | 102.0 | 2026-12-10T22:39:48-05:00 |
| repaint_library_s62_clean (refs: assets/gen/stills/repaint_library_s62/repaint_library_s62_s1109.png) | 1108 | 1536×864 | `assets/gen/stills/repaint_library_s62_clean/repaint_library_s62_clean_s1108.png` | 81.5 | 2026-12-10T22:41:10-05:00 |
| repaint_library_s62_clean (refs: assets/gen/stills/repaint_library_s62/repaint_library_s62_s1109.png) | 1109 | 1536×864 | `assets/gen/stills/repaint_library_s62_clean/repaint_library_s62_clean_s1109.png` | 77.7 | 2026-12-10T22:42:27-05:00 |
| fig_founder_climbx1 (refs: assets/gen/poses/fig_founder_climbx1.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climbx1/fig_founder_climbx1_s1108.png` | 109.9 | 2026-12-11T09:19:09-05:00 |
| fig_founder_climbx1 (refs: assets/gen/poses/fig_founder_climbx1.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_climbx1/fig_founder_climbx1_s1109.png` | 90.4 | 2026-12-11T09:20:39-05:00 |
| fig_founder_climbx3 (refs: assets/gen/poses/fig_founder_climbx3.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climbx3/fig_founder_climbx3_s1108.png` | 98.0 | 2026-12-11T09:22:17-05:00 |
| fig_founder_climbx3 (refs: assets/gen/poses/fig_founder_climbx3.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_climbx3/fig_founder_climbx3_s1109.png` | 87.9 | 2026-12-11T09:23:45-05:00 |
| fig_founder_climbx5 (refs: assets/gen/poses/fig_founder_climbx5.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climbx5/fig_founder_climbx5_s1108.png` | 96.3 | 2026-12-11T09:25:22-05:00 |
| fig_founder_climbx5 (refs: assets/gen/poses/fig_founder_climbx5.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_climbx5/fig_founder_climbx5_s1109.png` | 90.8 | 2026-12-11T09:26:52-05:00 |
| fig_founder_climbx7 (refs: assets/gen/poses/fig_founder_climbx7.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climbx7/fig_founder_climbx7_s1108.png` | 92.3 | 2026-12-11T09:28:25-05:00 |
| fig_founder_climbx7 (refs: assets/gen/poses/fig_founder_climbx7.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_climbx7/fig_founder_climbx7_s1109.png` | 88.3 | 2026-12-11T09:29:53-05:00 |
| fig_founder_climbx9 (refs: assets/gen/poses/fig_founder_climbx9.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climbx9/fig_founder_climbx9_s1108.png` | 97.7 | 2026-12-11T09:31:31-05:00 |
| fig_founder_climbx9 (refs: assets/gen/poses/fig_founder_climbx9.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_climbx9/fig_founder_climbx9_s1109.png` | 91.6 | 2026-12-11T09:33:02-05:00 |
| fig_founder_climbx11 (refs: assets/gen/poses/fig_founder_climbx11.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climbx11/fig_founder_climbx11_s1108.png` | 101.0 | 2026-12-11T09:34:43-05:00 |
| fig_founder_climbx1 (refs: assets/gen/poses/fig_founder_climbx1.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climbx1/fig_founder_climbx1_s1108.png` | 103.9 | 2026-12-11T09:38:59-05:00 |
| fig_founder_climbx1 (refs: assets/gen/poses/fig_founder_climbx1.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_climbx1/fig_founder_climbx1_s1109.png` | 91.8 | 2026-12-11T09:40:31-05:00 |
| fig_founder_climbx5 (refs: assets/gen/poses/fig_founder_climbx5.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climbx5/fig_founder_climbx5_s1108.png` | 97.8 | 2026-12-11T09:42:09-05:00 |
| fig_founder_climbx5 (refs: assets/gen/poses/fig_founder_climbx5.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_climbx5/fig_founder_climbx5_s1109.png` | 89.8 | 2026-12-11T09:43:39-05:00 |
| fig_founder_climbx7 (refs: assets/gen/poses/fig_founder_climbx7.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climbx7/fig_founder_climbx7_s1108.png` | 89.5 | 2026-12-11T09:45:08-05:00 |
| fig_founder_climbx7 (refs: assets/gen/poses/fig_founder_climbx7.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_climbx7/fig_founder_climbx7_s1109.png` | 82.3 | 2026-12-11T09:46:31-05:00 |
| fig_founder_climbx9 (refs: assets/gen/poses/fig_founder_climbx9.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climbx9/fig_founder_climbx9_s1108.png` | 95.5 | 2026-12-11T09:48:06-05:00 |
| fig_founder_climbx9 (refs: assets/gen/poses/fig_founder_climbx9.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_climbx9/fig_founder_climbx9_s1109.png` | 94.1 | 2026-12-11T09:49:40-05:00 |
| fig_founder_climbx11 (refs: assets/gen/poses/fig_founder_climbx11.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_climbx11/fig_founder_climbx11_s1109.png` | 104.7 | 2026-12-11T09:51:25-05:00 |
| fig_founder_climbx13 (refs: assets/gen/poses/fig_founder_climbx13.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climbx13/fig_founder_climbx13_s1108.png` | 107.2 | 2026-12-11T09:53:12-05:00 |
| fig_founder_climbx13 (refs: assets/gen/poses/fig_founder_climbx13.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_climbx13/fig_founder_climbx13_s1109.png` | 98.1 | 2026-12-11T09:54:50-05:00 |
| fig_founder_climbx15 (refs: assets/gen/poses/fig_founder_climbx15.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_climbx15/fig_founder_climbx15_s1108.png` | 101.4 | 2026-12-11T09:56:32-05:00 |
| fig_founder_climbx15 (refs: assets/gen/poses/fig_founder_climbx15.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_climbx15/fig_founder_climbx15_s1109.png` | 93.5 | 2026-12-11T09:58:05-05:00 |
| fig_engineer_climbx1 (refs: assets/gen/poses/fig_engineer_climbx1.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx1/fig_engineer_climbx1_s1108.png` | 100.9 | 2026-12-11T09:59:46-05:00 |
| fig_engineer_climbx1 (refs: assets/gen/poses/fig_engineer_climbx1.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx1/fig_engineer_climbx1_s1109.png` | 91.7 | 2026-12-11T10:01:18-05:00 |
| fig_engineer_climbx3 (refs: assets/gen/poses/fig_engineer_climbx3.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx3/fig_engineer_climbx3_s1108.png` | 98.4 | 2026-12-11T10:02:56-05:00 |
| fig_engineer_climbx3 (refs: assets/gen/poses/fig_engineer_climbx3.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx3/fig_engineer_climbx3_s1109.png` | 93.2 | 2026-12-11T10:04:29-05:00 |
| fig_engineer_climbx5 (refs: assets/gen/poses/fig_engineer_climbx5.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx5/fig_engineer_climbx5_s1108.png` | 99.5 | 2026-12-11T10:06:09-05:00 |
| fig_engineer_climbx5 (refs: assets/gen/poses/fig_engineer_climbx5.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx5/fig_engineer_climbx5_s1109.png` | 93.8 | 2026-12-11T10:07:43-05:00 |
| fig_engineer_climbx7 (refs: assets/gen/poses/fig_engineer_climbx7.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx7/fig_engineer_climbx7_s1108.png` | 102.4 | 2026-12-11T10:09:25-05:00 |
| fig_engineer_climbx7 (refs: assets/gen/poses/fig_engineer_climbx7.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx7/fig_engineer_climbx7_s1109.png` | 93.7 | 2026-12-11T10:10:59-05:00 |
| fig_engineer_climbx9 (refs: assets/gen/poses/fig_engineer_climbx9.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx9/fig_engineer_climbx9_s1108.png` | 102.3 | 2026-12-11T10:12:41-05:00 |
| fig_engineer_climbx9 (refs: assets/gen/poses/fig_engineer_climbx9.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx9/fig_engineer_climbx9_s1109.png` | 93.6 | 2026-12-11T10:14:15-05:00 |
| fig_engineer_climbx11 (refs: assets/gen/poses/fig_engineer_climbx11.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx11/fig_engineer_climbx11_s1108.png` | 95.5 | 2026-12-11T10:15:50-05:00 |
| fig_engineer_climbx11 (refs: assets/gen/poses/fig_engineer_climbx11.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx11/fig_engineer_climbx11_s1109.png` | 85.2 | 2026-12-11T10:17:16-05:00 |
| fig_engineer_climbx13 (refs: assets/gen/poses/fig_engineer_climbx13.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx13/fig_engineer_climbx13_s1108.png` | 86.5 | 2026-12-11T10:18:42-05:00 |
| fig_engineer_climbx13 (refs: assets/gen/poses/fig_engineer_climbx13.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx13/fig_engineer_climbx13_s1109.png` | 87.8 | 2026-12-11T10:20:10-05:00 |
| fig_engineer_climbx15 (refs: assets/gen/poses/fig_engineer_climbx15.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx15/fig_engineer_climbx15_s1108.png` | 95.5 | 2026-12-11T10:21:45-05:00 |
| fig_engineer_climbx15 (refs: assets/gen/poses/fig_engineer_climbx15.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_climbx15/fig_engineer_climbx15_s1109.png` | 82.6 | 2026-12-11T10:23:08-05:00 |
| fig_author_hand_up (refs: concept_cover, assets/gen/stills/fig_author_hand/fig_author_hand_v2_s1109.png) | 1108 | 1280×1280 | `assets/gen/stills/fig_author_hand_up/fig_author_hand_up_s1108.png` | 115.2 | 2026-12-11T10:25:03-05:00 |
| fig_author_hand_up (refs: concept_cover, assets/gen/stills/fig_author_hand/fig_author_hand_v2_s1109.png) | 1109 | 1280×1280 | `assets/gen/stills/fig_author_hand_up/fig_author_hand_up_s1109.png` | 120.9 | 2026-12-11T10:27:04-05:00 |
| fig_author_hand_up (refs: concept_cover, assets/gen/stills/fig_author_hand/fig_author_hand_v2_s1109.png) | 1110 | 1280×1280 | `assets/gen/stills/fig_author_hand_up/fig_author_hand_up_s1110.png` | 120.7 | 2026-12-11T10:29:05-05:00 |
| fig_author_hand_up (refs: concept_cover, assets/gen/stills/fig_author_hand/fig_author_hand_v2_s1109.png) | 1111 | 1280×1280 | `assets/gen/stills/fig_author_hand_up/fig_author_hand_up_s1111.png` | 116.9 | 2026-12-11T10:31:02-05:00 |
| repaint_towertop_close (refs: assets/gen/cutouts/repaint_towertop_k18_src.png, set_towertop) | 1108 | 2048×1152 | `assets/gen/stills/repaint_towertop_close/repaint_towertop_close_s1108.png` | 166.6 | 2026-12-11T10:34:18-05:00 |
| repaint_towertop_close (refs: assets/gen/cutouts/repaint_towertop_k18_src.png, set_towertop) | 1109 | 2048×1152 | `assets/gen/stills/repaint_towertop_close/repaint_towertop_close_s1109.png` | 152.6 | 2026-12-11T10:36:50-05:00 |
| prop_synth_paint (refs: assets/gen/stills/prop_synth/prop_synth_s1110.png, assets/gen/cutouts/repaint_towertop_k18_src.png) | 1108 | 1280×1280 | `assets/gen/stills/prop_synth_paint/prop_synth_paint_s1108.png` | 122.3 | 2026-12-11T10:38:53-05:00 |
| prop_synth_paint (refs: assets/gen/stills/prop_synth/prop_synth_s1110.png, assets/gen/cutouts/repaint_towertop_k18_src.png) | 1109 | 1280×1280 | `assets/gen/stills/prop_synth_paint/prop_synth_paint_s1109.png` | 107.5 | 2026-12-11T10:40:40-05:00 |
| prop_synth_paint (refs: assets/gen/stills/prop_synth/prop_synth_s1110.png, assets/gen/cutouts/repaint_towertop_k18_src.png) | 1110 | 1280×1280 | `assets/gen/stills/prop_synth_paint/prop_synth_paint_s1110.png` | 113.4 | 2026-12-11T10:42:34-05:00 |
| prop_synth_paint (refs: assets/gen/stills/prop_synth/prop_synth_s1110.png, assets/gen/cutouts/repaint_towertop_k18_src.png) | 1111 | 1280×1280 | `assets/gen/stills/prop_synth_paint/prop_synth_paint_s1111.png` | 114.4 | 2026-12-11T10:44:28-05:00 |
| fig_engineer_back (refs: concept_cover, assets/gen/stills/fig_engineer/fig_engineer_s1109.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back/fig_engineer_back_s1108.png` | 111.2 | 2026-12-11T13:46:37-05:00 |
| fig_engineer_back (refs: concept_cover, assets/gen/stills/fig_engineer/fig_engineer_s1109.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_back/fig_engineer_back_s1109.png` | 103.2 | 2026-12-11T13:48:20-05:00 |
| fig_engineer_back (refs: concept_cover, assets/gen/stills/fig_engineer/fig_engineer_s1109.png) | 1110 | 1024×1536 | `assets/gen/stills/fig_engineer_back/fig_engineer_back_s1110.png` | 103.2 | 2026-12-11T13:50:03-05:00 |
| fig_engineer_back (refs: concept_cover, assets/gen/stills/fig_engineer/fig_engineer_s1109.png) | 1111 | 1024×1536 | `assets/gen/stills/fig_engineer_back/fig_engineer_back_s1111.png` | 103.2 | 2026-12-11T13:51:47-05:00 |
| fig_engineer_back34 (refs: concept_cover, assets/gen/stills/fig_engineer/fig_engineer_s1109.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34/fig_engineer_back34_s1108.png` | 107.2 | 2026-12-11T13:53:34-05:00 |
| fig_engineer_back34 (refs: concept_cover, assets/gen/stills/fig_engineer/fig_engineer_s1109.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_back34/fig_engineer_back34_s1109.png` | 104.2 | 2026-12-11T13:55:18-05:00 |
| fig_engineer_back34 (refs: concept_cover, assets/gen/stills/fig_engineer/fig_engineer_s1109.png) | 1110 | 1024×1536 | `assets/gen/stills/fig_engineer_back34/fig_engineer_back34_s1110.png` | 103.2 | 2026-12-11T13:57:01-05:00 |
| fig_engineer_back34 (refs: concept_cover, assets/gen/stills/fig_engineer/fig_engineer_s1109.png) | 1111 | 1024×1536 | `assets/gen/stills/fig_engineer_back34/fig_engineer_back34_s1111.png` | 104.1 | 2026-12-11T13:58:45-05:00 |
| fig_founder_back (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back/fig_founder_back_s1108.png` | 107.2 | 2026-12-11T14:00:33-05:00 |
| fig_founder_back (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_back/fig_founder_back_s1109.png` | 103.4 | 2026-12-11T14:02:16-05:00 |
| fig_founder_back (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1110 | 1024×1536 | `assets/gen/stills/fig_founder_back/fig_founder_back_s1110.png` | 103.4 | 2026-12-11T14:03:59-05:00 |
| fig_founder_back (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1111 | 1024×1536 | `assets/gen/stills/fig_founder_back/fig_founder_back_s1111.png` | 104.1 | 2026-12-11T14:05:44-05:00 |
| fig_founder_back34 (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34/fig_founder_back34_s1108.png` | 105.1 | 2026-12-11T14:07:29-05:00 |
| fig_founder_back34 (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_founder_back34/fig_founder_back34_s1109.png` | 104.1 | 2026-12-11T14:09:13-05:00 |
| fig_founder_back34 (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1110 | 1024×1536 | `assets/gen/stills/fig_founder_back34/fig_founder_back34_s1110.png` | 103.4 | 2026-12-11T14:10:56-05:00 |
| fig_founder_back34 (refs: concept_cover, assets/gen/stills/fig_founder/fig_founder_s1109.png) | 1111 | 1024×1536 | `assets/gen/stills/fig_founder_back34/fig_founder_back34_s1111.png` | 104.2 | 2026-12-11T14:12:40-05:00 |
| fig_engineer_back34_climbx0 (refs: assets/gen/poses/fig_engineer_back34_climbx0.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx0/fig_engineer_back34_climbx0_s1108.png` | 80.9 | 2026-12-11T14:20:15-05:00 |
| fig_engineer_back34_climbx1 (refs: assets/gen/poses/fig_engineer_back34_climbx1.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx1/fig_engineer_back34_climbx1_s1108.png` | 82.2 | 2026-12-11T14:21:37-05:00 |
| fig_engineer_back34_climbx2 (refs: assets/gen/poses/fig_engineer_back34_climbx2.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx2/fig_engineer_back34_climbx2_s1108.png` | 102.3 | 2026-12-11T14:23:20-05:00 |
| fig_engineer_back34_climbx3 (refs: assets/gen/poses/fig_engineer_back34_climbx3.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx3/fig_engineer_back34_climbx3_s1108.png` | 89.3 | 2026-12-11T14:24:49-05:00 |
| fig_engineer_back34_climbx4 (refs: assets/gen/poses/fig_engineer_back34_climbx4.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx4/fig_engineer_back34_climbx4_s1108.png` | 93.4 | 2026-12-11T14:26:22-05:00 |
| fig_engineer_back34_climbx5 (refs: assets/gen/poses/fig_engineer_back34_climbx5.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx5/fig_engineer_back34_climbx5_s1108.png` | 89.2 | 2026-12-11T14:27:52-05:00 |
| fig_engineer_back34_climbx6 (refs: assets/gen/poses/fig_engineer_back34_climbx6.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx6/fig_engineer_back34_climbx6_s1108.png` | 79.3 | 2026-12-11T14:29:11-05:00 |
| fig_engineer_back34_climbx7 (refs: assets/gen/poses/fig_engineer_back34_climbx7.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx7/fig_engineer_back34_climbx7_s1108.png` | 75.1 | 2026-12-11T14:30:26-05:00 |
| fig_engineer_back34_climbx8 (refs: assets/gen/poses/fig_engineer_back34_climbx8.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx8/fig_engineer_back34_climbx8_s1108.png` | 81.2 | 2026-12-11T14:31:47-05:00 |
| fig_engineer_back34_climbx9 (refs: assets/gen/poses/fig_engineer_back34_climbx9.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx9/fig_engineer_back34_climbx9_s1108.png` | 81.2 | 2026-12-11T14:33:08-05:00 |
| fig_engineer_back34_climbx10 (refs: assets/gen/poses/fig_engineer_back34_climbx10.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx10/fig_engineer_back34_climbx10_s1108.png` | 76.1 | 2026-12-11T14:34:25-05:00 |
| fig_engineer_back34_climbx11 (refs: assets/gen/poses/fig_engineer_back34_climbx11.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx11/fig_engineer_back34_climbx11_s1108.png` | 75.3 | 2026-12-11T14:35:40-05:00 |
| fig_engineer_back34_climbx12 (refs: assets/gen/poses/fig_engineer_back34_climbx12.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx12/fig_engineer_back34_climbx12_s1108.png` | 77.2 | 2026-12-11T14:36:57-05:00 |
| fig_engineer_back34_climbx13 (refs: assets/gen/poses/fig_engineer_back34_climbx13.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx13/fig_engineer_back34_climbx13_s1108.png` | 75.1 | 2026-12-11T14:38:12-05:00 |
| fig_engineer_back34_climbx14 (refs: assets/gen/poses/fig_engineer_back34_climbx14.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx14/fig_engineer_back34_climbx14_s1108.png` | 94.2 | 2026-12-11T14:39:46-05:00 |
| fig_engineer_back34_climbx15 (refs: assets/gen/poses/fig_engineer_back34_climbx15.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back34_climbx15/fig_engineer_back34_climbx15_s1108.png` | 82.1 | 2026-12-11T14:41:09-05:00 |
| fig_founder_back34_climbx0 (refs: assets/gen/poses/fig_founder_back34_climbx0.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx0/fig_founder_back34_climbx0_s1108.png` | 99.4 | 2026-12-11T14:42:48-05:00 |
| fig_founder_back34_climbx1 (refs: assets/gen/poses/fig_founder_back34_climbx1.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx1/fig_founder_back34_climbx1_s1108.png` | 85.2 | 2026-12-11T14:44:13-05:00 |
| fig_founder_back34_climbx2 (refs: assets/gen/poses/fig_founder_back34_climbx2.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx2/fig_founder_back34_climbx2_s1108.png` | 98.7 | 2026-12-11T14:45:52-05:00 |
| fig_founder_back34_climbx3 (refs: assets/gen/poses/fig_founder_back34_climbx3.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx3/fig_founder_back34_climbx3_s1108.png` | 84.2 | 2026-12-11T14:47:16-05:00 |
| fig_founder_back34_climbx4 (refs: assets/gen/poses/fig_founder_back34_climbx4.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx4/fig_founder_back34_climbx4_s1108.png` | 79.4 | 2026-12-11T14:48:36-05:00 |
| fig_founder_back34_climbx5 (refs: assets/gen/poses/fig_founder_back34_climbx5.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx5/fig_founder_back34_climbx5_s1108.png` | 96.3 | 2026-12-11T14:50:12-05:00 |
| fig_founder_back34_climbx6 (refs: assets/gen/poses/fig_founder_back34_climbx6.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx6/fig_founder_back34_climbx6_s1108.png` | 101.2 | 2026-12-11T14:51:53-05:00 |
| fig_founder_back34_climbx7 (refs: assets/gen/poses/fig_founder_back34_climbx7.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx7/fig_founder_back34_climbx7_s1108.png` | 82.4 | 2026-12-11T14:53:15-05:00 |
| fig_founder_back34_climbx8 (refs: assets/gen/poses/fig_founder_back34_climbx8.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx8/fig_founder_back34_climbx8_s1108.png` | 95.2 | 2026-12-11T14:54:51-05:00 |
| fig_founder_back34_climbx9 (refs: assets/gen/poses/fig_founder_back34_climbx9.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx9/fig_founder_back34_climbx9_s1108.png` | 75.1 | 2026-12-11T14:56:06-05:00 |
| fig_founder_back34_climbx10 (refs: assets/gen/poses/fig_founder_back34_climbx10.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx10/fig_founder_back34_climbx10_s1108.png` | 79.1 | 2026-12-11T14:57:25-05:00 |
| fig_founder_back34_climbx11 (refs: assets/gen/poses/fig_founder_back34_climbx11.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx11/fig_founder_back34_climbx11_s1108.png` | 79.3 | 2026-12-11T14:58:44-05:00 |
| fig_founder_back34_climbx12 (refs: assets/gen/poses/fig_founder_back34_climbx12.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx12/fig_founder_back34_climbx12_s1108.png` | 79.6 | 2026-12-11T15:00:04-05:00 |
| fig_founder_back34_climbx13 (refs: assets/gen/poses/fig_founder_back34_climbx13.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx13/fig_founder_back34_climbx13_s1108.png` | 79.6 | 2026-12-11T15:01:24-05:00 |
| fig_founder_back34_climbx14 (refs: assets/gen/poses/fig_founder_back34_climbx14.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx14/fig_founder_back34_climbx14_s1108.png` | 79.3 | 2026-12-11T15:02:43-05:00 |
| fig_founder_back34_climbx15 (refs: assets/gen/poses/fig_founder_back34_climbx15.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_founder_back34_climbx15/fig_founder_back34_climbx15_s1108.png` | 76.1 | 2026-12-11T15:03:59-05:00 |
| fig_engineer_back_legs (refs: assets/gen/stills/fig_engineer_back/fig_engineer_back_s1111.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_engineer_back_legs/fig_engineer_back_legs_s1108.png` | 78.3 | 2026-12-11T15:05:17-05:00 |
| fig_engineer_back_legs (refs: assets/gen/stills/fig_engineer_back/fig_engineer_back_s1111.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_engineer_back_legs/fig_engineer_back_legs_s1109.png` | 76.5 | 2026-12-11T15:06:34-05:00 |
| margin_56_vine | 1108 | 832×1248 | `assets/gen/stills/margin_56_vine/margin_56_vine_s1108.png` | 39.3 | 2026-12-11T23:48:11-05:00 |
| margin_56_vine | 1109 | 832×1248 | `assets/gen/stills/margin_56_vine/margin_56_vine_s1109.png` | 29.0 | 2026-12-11T23:48:41-05:00 |
| margin_56_vine | 1110 | 832×1248 | `assets/gen/stills/margin_56_vine/margin_56_vine_s1110.png` | 29.0 | 2026-12-11T23:49:10-05:00 |
| margin_57_author | 1108 | 832×1248 | `assets/gen/stills/margin_57_author/margin_57_author_s1108.png` | 33.3 | 2026-12-11T23:49:43-05:00 |
| margin_57_author | 1109 | 832×1248 | `assets/gen/stills/margin_57_author/margin_57_author_s1109.png` | 29.0 | 2026-12-11T23:50:12-05:00 |
| margin_57_author | 1110 | 832×1248 | `assets/gen/stills/margin_57_author/margin_57_author_s1110.png` | 29.0 | 2026-12-11T23:50:41-05:00 |
| margin_58_founder | 1108 | 832×1248 | `assets/gen/stills/margin_58_founder/margin_58_founder_s1108.png` | 33.0 | 2026-12-11T23:51:14-05:00 |
| margin_58_founder | 1109 | 832×1248 | `assets/gen/stills/margin_58_founder/margin_58_founder_s1109.png` | 29.0 | 2026-12-11T23:51:43-05:00 |
| margin_58_founder | 1110 | 832×1248 | `assets/gen/stills/margin_58_founder/margin_58_founder_s1110.png` | 29.1 | 2026-12-11T23:52:12-05:00 |
| margin_59_probe (refs: assets/ref/probe_80s.png) | 1108 | 832×1248 | `assets/gen/stills/margin_59_probe/margin_59_probe_s1108.png` | 60.1 | 2026-12-11T23:53:12-05:00 |
| margin_59_probe (refs: assets/ref/probe_80s.png) | 1109 | 832×1248 | `assets/gen/stills/margin_59_probe/margin_59_probe_s1109.png` | 56.1 | 2026-12-11T23:54:08-05:00 |
| margin_59_probe (refs: assets/ref/probe_80s.png) | 1110 | 832×1248 | `assets/gen/stills/margin_59_probe/margin_59_probe_s1110.png` | 58.1 | 2026-12-11T23:55:06-05:00 |
| margin_61_mill (refs: concept_cover) | 1108 | 832×1248 | `assets/gen/stills/margin_61_mill/margin_61_mill_s1108.png` | 62.1 | 2026-12-11T23:56:09-05:00 |
| margin_61_mill (refs: concept_cover) | 1109 | 832×1248 | `assets/gen/stills/margin_61_mill/margin_61_mill_s1109.png` | 56.1 | 2026-12-11T23:57:05-05:00 |
| margin_61_mill (refs: concept_cover) | 1110 | 832×1248 | `assets/gen/stills/margin_61_mill/margin_61_mill_s1110.png` | 56.1 | 2026-12-11T23:58:01-05:00 |
| margin_63_roadmap | 1108 | 832×1248 | `assets/gen/stills/margin_63_roadmap/margin_63_roadmap_s1108.png` | 33.1 | 2026-12-11T23:58:34-05:00 |
| margin_63_roadmap | 1109 | 832×1248 | `assets/gen/stills/margin_63_roadmap/margin_63_roadmap_s1109.png` | 29.0 | 2026-12-11T23:59:03-05:00 |
| margin_63_roadmap | 1110 | 832×1248 | `assets/gen/stills/margin_63_roadmap/margin_63_roadmap_s1110.png` | 30.1 | 2026-12-11T23:59:33-05:00 |
| page_two_drawing (refs: concept_cover) | 1108 | 928×1024 | `assets/gen/stills/page_two_drawing/page_two_drawing_s1108.png` | 60.4 | 2026-12-12T00:00:33-05:00 |
| page_two_drawing (refs: concept_cover) | 1109 | 928×1024 | `assets/gen/stills/page_two_drawing/page_two_drawing_s1109.png` | 58.1 | 2026-12-12T00:01:32-05:00 |
| page_two_drawing (refs: concept_cover) | 1110 | 928×1024 | `assets/gen/stills/page_two_drawing/page_two_drawing_s1110.png` | 57.1 | 2026-12-12T00:02:29-05:00 |
| page_two_drawing (refs: concept_cover) | 1111 | 928×1024 | `assets/gen/stills/page_two_drawing/page_two_drawing_s1111.png` | 57.1 | 2026-12-12T00:03:26-05:00 |
| margin_57_author_v2 | 1108 | 832×1248 | `assets/gen/stills/margin_57_author/margin_57_author_v2_s1108.png` | 38.1 | 2026-12-12T00:05:41-05:00 |
| margin_57_author_v2 | 1109 | 832×1248 | `assets/gen/stills/margin_57_author/margin_57_author_v2_s1109.png` | 29.0 | 2026-12-12T00:06:10-05:00 |
| margin_57_author_v2 | 1110 | 832×1248 | `assets/gen/stills/margin_57_author/margin_57_author_v2_s1110.png` | 29.0 | 2026-12-12T00:06:40-05:00 |
| margin_58_founder_v2 | 1108 | 832×1248 | `assets/gen/stills/margin_58_founder/margin_58_founder_v2_s1108.png` | 33.1 | 2026-12-12T00:07:13-05:00 |
| margin_58_founder_v2 | 1109 | 832×1248 | `assets/gen/stills/margin_58_founder/margin_58_founder_v2_s1109.png` | 29.0 | 2026-12-12T00:07:42-05:00 |
| margin_58_founder_v2 | 1110 | 832×1248 | `assets/gen/stills/margin_58_founder/margin_58_founder_v2_s1110.png` | 29.1 | 2026-12-12T00:08:11-05:00 |
| margin_59_probe_v2 (refs: assets/ref/probe_80s.png) | 1108 | 832×1248 | `assets/gen/stills/margin_59_probe/margin_59_probe_v2_s1108.png` | 60.1 | 2026-12-12T00:09:11-05:00 |
| margin_59_probe_v2 (refs: assets/ref/probe_80s.png) | 1109 | 832×1248 | `assets/gen/stills/margin_59_probe/margin_59_probe_v2_s1109.png` | 56.1 | 2026-12-12T00:10:07-05:00 |
| margin_59_probe_v2 (refs: assets/ref/probe_80s.png) | 1110 | 832×1248 | `assets/gen/stills/margin_59_probe/margin_59_probe_v2_s1110.png` | 57.1 | 2026-12-12T00:11:04-05:00 |
| margin_63_roadmap_v2 | 1108 | 832×1248 | `assets/gen/stills/margin_63_roadmap/margin_63_roadmap_v2_s1108.png` | 35.1 | 2026-12-12T00:11:39-05:00 |
| margin_63_roadmap_v2 | 1109 | 832×1248 | `assets/gen/stills/margin_63_roadmap/margin_63_roadmap_v2_s1109.png` | 30.1 | 2026-12-12T00:12:09-05:00 |
| margin_63_roadmap_v2 | 1110 | 832×1248 | `assets/gen/stills/margin_63_roadmap/margin_63_roadmap_v2_s1110.png` | 29.0 | 2026-12-12T00:12:38-05:00 |
| repaint_stair_s46 (refs: renders/m4/stair/out46_f0001.png, assets/gen/stills/repaint_stair_s7_treads/repaint_stair_s7_treads_s1108.png) | 1108 | 1536×864 | `assets/gen/stills/repaint_stair_s46/repaint_stair_s46_s1108.png` | 104.2 | 2026-12-12T07:13:50-05:00 |
| repaint_stair_s46 (refs: renders/m4/stair/out46_f0001.png, assets/gen/stills/repaint_stair_s7_treads/repaint_stair_s7_treads_s1108.png) | 1109 | 1536×864 | `assets/gen/stills/repaint_stair_s46/repaint_stair_s46_s1109.png` | 96.1 | 2026-12-12T07:15:26-05:00 |
| repaint_stair_s46 (refs: renders/m4/stair/out46_f0001.png, assets/gen/stills/repaint_stair_s7_treads/repaint_stair_s7_treads_s1108.png) | 1110 | 1536×864 | `assets/gen/stills/repaint_stair_s46/repaint_stair_s46_s1110.png` | 97.1 | 2026-12-12T07:17:03-05:00 |
| margin_60_probe_side (refs: assets/ref/probe_80s.png) | 1108 | 832×1248 | `assets/gen/stills/margin_60_probe_side/margin_60_probe_side_s1108.png` | 64.1 | 2026-12-12T10:11:07-05:00 |
| margin_60_probe_side (refs: assets/ref/probe_80s.png) | 1109 | 832×1248 | `assets/gen/stills/margin_60_probe_side/margin_60_probe_side_s1109.png` | 55.1 | 2026-12-12T10:12:02-05:00 |
| margin_60_probe_side (refs: assets/ref/probe_80s.png) | 1110 | 832×1248 | `assets/gen/stills/margin_60_probe_side/margin_60_probe_side_s1110.png` | 56.1 | 2026-12-12T10:12:58-05:00 |
| margin_60_probe_back (refs: assets/ref/probe_80s.png) | 1108 | 832×1248 | `assets/gen/stills/margin_60_probe_back/margin_60_probe_back_s1108.png` | 59.1 | 2026-12-12T10:13:57-05:00 |
| margin_60_probe_back (refs: assets/ref/probe_80s.png) | 1109 | 832×1248 | `assets/gen/stills/margin_60_probe_back/margin_60_probe_back_s1109.png` | 56.1 | 2026-12-12T10:14:53-05:00 |
| margin_60_probe_back (refs: assets/ref/probe_80s.png) | 1110 | 832×1248 | `assets/gen/stills/margin_60_probe_back/margin_60_probe_back_s1110.png` | 56.1 | 2026-12-12T10:15:50-05:00 |
| margin_60_probe_above (refs: assets/ref/probe_80s.png) | 1108 | 832×1248 | `assets/gen/stills/margin_60_probe_above/margin_60_probe_above_s1108.png` | 59.1 | 2026-12-12T10:16:49-05:00 |
| margin_60_probe_above (refs: assets/ref/probe_80s.png) | 1109 | 832×1248 | `assets/gen/stills/margin_60_probe_above/margin_60_probe_above_s1109.png` | 56.1 | 2026-12-12T10:17:45-05:00 |
| margin_60_probe_above (refs: assets/ref/probe_80s.png) | 1110 | 832×1248 | `assets/gen/stills/margin_60_probe_above/margin_60_probe_above_s1110.png` | 56.1 | 2026-12-12T10:18:41-05:00 |
| margin_60_probe_reach (refs: assets/ref/probe_80s.png) | 1108 | 832×1248 | `assets/gen/stills/margin_60_probe_reach/margin_60_probe_reach_s1108.png` | 59.3 | 2026-12-12T10:19:40-05:00 |
| margin_60_probe_reach (refs: assets/ref/probe_80s.png) | 1109 | 832×1248 | `assets/gen/stills/margin_60_probe_reach/margin_60_probe_reach_s1109.png` | 56.1 | 2026-12-12T10:20:36-05:00 |
| margin_60_probe_reach (refs: assets/ref/probe_80s.png) | 1110 | 832×1248 | `assets/gen/stills/margin_60_probe_reach/margin_60_probe_reach_s1110.png` | 56.1 | 2026-12-12T10:21:32-05:00 |
| margin_60_probe_up (refs: assets/ref/probe_80s.png) | 1108 | 832×1248 | `assets/gen/stills/margin_60_probe_up/margin_60_probe_up_s1108.png` | 59.1 | 2026-12-12T10:22:32-05:00 |
| margin_60_probe_up (refs: assets/ref/probe_80s.png) | 1109 | 832×1248 | `assets/gen/stills/margin_60_probe_up/margin_60_probe_up_s1109.png` | 56.1 | 2026-12-12T10:23:28-05:00 |
| margin_60_probe_up (refs: assets/ref/probe_80s.png) | 1110 | 832×1248 | `assets/gen/stills/margin_60_probe_up/margin_60_probe_up_s1110.png` | 56.1 | 2026-12-12T10:24:24-05:00 |
| margin_60_probe_peer (refs: assets/ref/probe_80s.png) | 1108 | 832×1248 | `assets/gen/stills/margin_60_probe_peer/margin_60_probe_peer_s1108.png` | 60.1 | 2026-12-12T10:25:24-05:00 |
| margin_60_probe_peer (refs: assets/ref/probe_80s.png) | 1109 | 832×1248 | `assets/gen/stills/margin_60_probe_peer/margin_60_probe_peer_s1109.png` | 56.1 | 2026-12-12T10:26:20-05:00 |
| margin_60_probe_peer (refs: assets/ref/probe_80s.png) | 1110 | 832×1248 | `assets/gen/stills/margin_60_probe_peer/margin_60_probe_peer_s1110.png` | 56.1 | 2026-12-12T10:27:16-05:00 |
| surf_coil_scales (refs: assets/gen/stills/repaint_vault/repaint_vault_s1108.png) | 1108 | 2048×768 | `assets/gen/stills/surf_coil_scales/surf_coil_scales_s1108.png` | 78.1 | 2026-12-12T10:28:34-05:00 |
| surf_coil_scales (refs: assets/gen/stills/repaint_vault/repaint_vault_s1108.png) | 1109 | 2048×768 | `assets/gen/stills/surf_coil_scales/surf_coil_scales_s1109.png` | 74.1 | 2026-12-12T10:29:48-05:00 |
| surf_coil_scales (refs: assets/gen/stills/repaint_vault/repaint_vault_s1108.png) | 1110 | 2048×768 | `assets/gen/stills/surf_coil_scales/surf_coil_scales_s1110.png` | 74.1 | 2026-12-12T10:31:02-05:00 |
| surf_pour_gold (refs: assets/gen/stills/repaint_vault/repaint_vault_s1108.png) | 1108 | 1024×2048 | `assets/gen/stills/surf_pour_gold/surf_pour_gold_s1108.png` | 90.2 | 2026-12-12T10:32:33-05:00 |
| surf_pour_gold (refs: assets/gen/stills/repaint_vault/repaint_vault_s1108.png) | 1109 | 1024×2048 | `assets/gen/stills/surf_pour_gold/surf_pour_gold_s1109.png` | 87.1 | 2026-12-12T10:34:00-05:00 |
| surf_pour_gold (refs: assets/gen/stills/repaint_vault/repaint_vault_s1108.png) | 1110 | 1024×2048 | `assets/gen/stills/surf_pour_gold/surf_pour_gold_s1110.png` | 87.1 | 2026-12-12T10:35:27-05:00 |
| surf_book_back (refs: repaint_book) | 1108 | 1024×1408 | `assets/gen/stills/surf_book_back/surf_book_back_s1108.png` | 73.1 | 2026-12-12T10:36:40-05:00 |
| surf_book_back (refs: repaint_book) | 1109 | 1024×1408 | `assets/gen/stills/surf_book_back/surf_book_back_s1109.png` | 70.1 | 2026-12-12T10:37:50-05:00 |
| surf_book_back (refs: repaint_book) | 1110 | 1024×1408 | `assets/gen/stills/surf_book_back/surf_book_back_s1110.png` | 70.1 | 2026-12-12T10:39:00-05:00 |
| fig_author_back34 (refs: concept_cover, assets/gen/stills/fig_author/fig_author_s1109.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_author_back34/fig_author_back34_s1108.png` | 110.2 | 2026-12-13T23:08:12-05:00 |
| fig_author_back34 (refs: concept_cover, assets/gen/stills/fig_author/fig_author_s1109.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_author_back34/fig_author_back34_s1109.png` | 103.3 | 2026-12-13T23:09:55-05:00 |
| fig_author_back34 (refs: concept_cover, assets/gen/stills/fig_author/fig_author_s1109.png) | 1110 | 1024×1536 | `assets/gen/stills/fig_author_back34/fig_author_back34_s1110.png` | 104.1 | 2026-12-13T23:11:39-05:00 |
| fig_author_back34 (refs: concept_cover, assets/gen/stills/fig_author/fig_author_s1109.png) | 1111 | 1024×1536 | `assets/gen/stills/fig_author_back34/fig_author_back34_s1111.png` | 103.4 | 2026-12-13T23:13:23-05:00 |
| fig_author_front34 (refs: concept_cover, assets/gen/stills/fig_author/fig_author_s1109.png) | 1108 | 1024×1536 | `assets/gen/stills/fig_author_front34/fig_author_front34_s1108.png` | 107.2 | 2026-12-13T23:15:10-05:00 |
| fig_author_front34 (refs: concept_cover, assets/gen/stills/fig_author/fig_author_s1109.png) | 1109 | 1024×1536 | `assets/gen/stills/fig_author_front34/fig_author_front34_s1109.png` | 104.1 | 2026-12-13T23:16:54-05:00 |
| fig_author_front34 (refs: concept_cover, assets/gen/stills/fig_author/fig_author_s1109.png) | 1110 | 1024×1536 | `assets/gen/stills/fig_author_front34/fig_author_front34_s1110.png` | 104.1 | 2026-12-13T23:18:38-05:00 |
| fig_author_front34 (refs: concept_cover, assets/gen/stills/fig_author/fig_author_s1109.png) | 1111 | 1024×1536 | `assets/gen/stills/fig_author_front34/fig_author_front34_s1111.png` | 103.4 | 2026-12-13T23:20:21-05:00 |
