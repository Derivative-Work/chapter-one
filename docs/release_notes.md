An AI-made 1970s prog-rock concept album "based on" *Don't Create the Torment Nexus*, the novel that exists only in Alex Blechman's 2021 tweet. The sleeve lists five chapters and the band only ever plays Chapter One: the founders didn't skip the book, they read the first chapter, where the wonders are, and stopped. The video is a library's copy of the LP, with a due-date card whose stamps are documented cases of companies that took a name from dystopian fiction, a painted world inside the gatefold, and in the run-out groove a capture of the Suno page that generated the record.

AI-generated satire. Not investment advice. Every link the card and the liner notes rely on is in [docs/sources.md](https://github.com/Derivative-Work/chapter-one/blob/main/docs/sources.md). Who has a stake: Claude, Anthropic's model, drafted the lyrics, picked the cases and made the video through Claude Code, and Anthropic is one of the companies this genre of criticism is about; it is not on the due-date card, and the liner notes say so. The creator worked at Microsoft from 2014 to 2017. The video was read for facts and bias by ChatGPT (OpenAI), Gemini (Google) and Copilot (Microsoft), whose makers have stakes too; the audits and what was done about each finding are in [log/audits/](https://github.com/Derivative-Work/chapter-one/tree/main/log/audits). Not a certification.

**Watch:** the link is added here once the video is up.

## Files

| File | What |
| --- | --- |
| `chapter-one_1080p.mp4` | The video, 6:51, H.264 1920×1080, 24 fps, AAC: the YouTube upload file itself |
| `chapter-one_short_turn.mp4` | Short 1, "Turn the Page", 33.7 s, 1080×1920: "But turn the page…" to "No spoilers!", the due-date card under the picture, the story each name came from marked as its line is sung |
| `chapter-one_short_margins.mp4` | Short 2, "The Margins", 30.1 s: "The monster in my final chapter…" to "We called it a roadmap.", the ink drawings large |
| `chapter-one_short_reprise.mp4` | Short 3, "Chapter One", 24.6 s: the Grand Reprise's sung part |
| `chapter-one_short_oath.mp4` | Short 4, "The Founders' Oath", 16.9 s: "We'll take the name, we'll take the stone…" to "that's all.", the last stamp landing on the last line |
| `chapter-one.en.srt` | English captions for the video: the lyrics as sung |
| `chapter-one_thumbnail.jpg`, `.png` | The thumbnail, the Founder beside the slide of shot 47 with the title's first word struck, rendered again for it: the 1280×720 JPEG for the upload and the 1920×1080 PNG it is made from |
| `inputs-suno.tar` | Suno's audio, which can't be regenerated: the take ("The Torment Nexus Suite: Chapter One") as downloaded and its twelve Suno Studio stems (13 files) |
| `inputs-mix.tar` | The master, which is the video's music, and what it was made from: the take with three of its own bells added as a chime at two spots, before the post-filter (music-deslop) and after it with and without the fallback; the take post-filtered alone; and the non-musical sounds, made in code, as the creator picked them (23 files) |
| `takes.tar` | Every generated still, cut-out, pose, clip and code-made piece, used or not: the FLUX.2 [dev] paintings and repaints, the figures' cut-outs and walk poses, the LTX-2.3 clips of the mill, and the printed faces, grooves and lettering made by scripts (1,547 files) |
| `SHA256SUMS` | Checksums for every file above |

Every file inside the tars, and every render, test and rejected take, is listed with its SHA-256 hash in [MANIFEST.sha256](https://github.com/Derivative-Work/chapter-one/blob/main/MANIFEST.sha256). The [production log](https://github.com/Derivative-Work/chapter-one/blob/main/log/production_log.md) has the command for each, every prompt and seed is in [log/prompts/](https://github.com/Derivative-Work/chapter-one/tree/main/log/prompts), and [scripts/release.sh](https://github.com/Derivative-Work/chapter-one/blob/main/scripts/release.sh) builds this release.

Not included:
- the creator's screen recording of the Suno page: its browser bars carry what the video crops away, and the part the video shows is in the video;
- the frames of every shot, the edit's sound, the earlier candidates, the tests, the listening clips and the rejects, which regenerate from the logged commands;
- the Claude Code session transcript.

## Licences

Video, music and assets: [CC BY-NC-SA 4.0](https://github.com/Derivative-Work/chapter-one/blob/main/LICENSE-media.md) · Code: [MIT](https://github.com/Derivative-Work/chapter-one/blob/main/LICENSE). "Don't Create the Torment Nexus" is Alex Blechman's joke, credited in the liner notes. Satire; the band, the album and the novel are fictional, and no company or person named endorses this video. Part of the series **Derivative Work**: [youtube.com/@DerivativeWork](https://youtube.com/@DerivativeWork) · [github.com/Derivative-Work](https://github.com/Derivative-Work).
