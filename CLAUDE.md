# Chapter One (The Torment Nexus Suite)

A 1970s prog-rock concept album "based on" *Don't Create the Torment Nexus*, the fictional novel from Alex Blechman's
2021 tweet. The sleeve lists five chapters and the band only ever plays Chapter One: the founders didn't skip the
book, they read the first chapter, where the wonders are, and stopped. The video is a library's copy of the LP: a
gatefold with a due-date card whose every stamp is a documented date, and inside the gatefold a painted world built in
3D in Blender that the camera can enter. **Flat when it's an object, deep when you're inside the story.** The record
admits where it came from in its run-out groove (the Suno reveal). The agent does the production; the human approves
at each milestone gate (M1–M7), picks takes, and supplies what the agent can't reach (Suno, the capture of the Suno
page, an optional vocal, audits in other labs' apps).

**Start here:** the brief is the Claude Doc (private to the creator) https://claude.ai/artifact/EXWYnfXsZ7iNfn2zBUwHgR
(doc `6d895347-fb1b-4575-b2e6-8dc7672f4c4e`, one tab, body `ab02f6fb-3eef`): concept, style prompt, lyrics, video,
shot list 1–84 with 78a–78c (87 shots), production plan, liner notes, production notes. Read it with the docs tools,
not a web fetch; `docs/brief.md` is a plain-text mirror (`scripts/mirror_brief.py`). The planning chat is captured in
`docs/planning_chat/`, the Suno take in `docs/suno/`, the milestone status and open questions in `docs/plan.md`. Then
read the latest entries of `log/production_log.md` and `log/human_interventions.md`.

- **Conflict of interest:** Claude drafted the lyrics and the brief and makes the video; Anthropic is one of the
  companies this genre of criticism is about (its CEO's essay title is in the disclosure). The creator worked at
  Microsoft from 2014 to 2017 (Cortana is in the disclosure). M7's audit is by another lab's model; any audit finding
  Claude rejects goes to the human.
- **Guardrails (brief):** the cast is invented archetypes (the Author, the Founder, the Engineers): no CEO named or
  impersonated, no lookalike of a real executive or of Scarlett Johansson, no generated voice resembling her. Real
  names appear only as plain stamp text on the due-date card and in the liner notes, never as logos. **Keep away from
  Middle-earth:** no Tolkien names, wording or imagery, no black spire, lone-mountain silhouette, rings, eye or
  hobbit-like figures, nothing like the films; the crystal is a generic orb on a plinth; the dragon is coils under
  gold, never a head. No real album cover, no cover style tied to one artist, no band logo, and none of the keyboard
  trio's signatures the track resembles (knives in an organ, a stage rug, a gong, an armoured creature). No stills
  from *Her*, *Ready Player One* or *Minority Report*. Real book titles (shots 29, 30) in plain type on original
  covers only. No artist, band or album name in any prompt.
- **No painted text:** every word on screen comes from code and reads from `config/stamps.json` and
  `config/liner.json`; prompt every page, spine, banner, slide and card blank. Reject any generated take with an
  identifiable face, a real logo, malformed hands or any text.
- **The Suno screen** appears nowhere before shot 78b (not in the thumbnail or the vertical cut) and is the only
  element that isn't rendered: a real capture, never a recreated interface. The Suno CEO's quote never appears
  without his walk-back.
- **Audio:** the take is `audio/song/chapter-one-suno.wav` (329.96 s; the brief planned 420 s), with its 12 Suno
  Studio stems. **The master** is `audio/mix/chapter-one-premix-m6f10k-nofallback.wav`: the take with its own
  tubular bells added as the chime at two spots, each note on a pulse: three bells of the percussion stem are a
  sampler (`config/edl.json bell_sampler`), and each spot plays notes that sit in the chords round it (C, A, G at
  shot 34; D, B, G at 64; `scripts/premix.py` prints how each note fits; decisions 50; to hear old and new:
  `scripts/chime_audition.py`), then
  post-filtered with music-deslop M6f 10k without the fallback (`scripts/postfilter.sh`; run music-deslop in place,
  never modify it). Any change to the music is made before the post-filter. `timing/failure_map.json` lists the seven
  passages where the fallback would step in. The music is the whole take, uncut and never stretched: **edit time =
  song time + 8 s** (`config/edl.json`). `timing/map.json` (`scripts/timing_map.py`) is the one timing source: shots,
  lines, words, chimes, added sounds and the grid in edit seconds and 24 fps frames. The lyrics as sung are confirmed;
  the bar lines are estimates. The non-musical sounds are made in code (`scripts/sfx_synth.py`, decisions 6); the
  browsing, the stamp, the page turn and the book slam are noise alone, without a pitch, a take of its own for each
  time one falls (`scripts/sfx_broadband.py final`; picked by the human, human interventions 59, 65). The edit's sound
  (`scripts/audio_edit.py`) is the master: −14.0 LUFS by one gain, no limiter.
- **Licence:** like the rest of the series, MIT code (`LICENSE`) and CC BY-NC-SA 4.0 video and assets
  (`LICENSE-media.md`), confirmed by the human (human interventions 8).
- **Logs:** `log/production_log.md` gets one entry per generation, render or analysis step, with the command and output
  paths. Every human action goes in `log/human_interventions.md`. Anything the generator changed goes in
  `log/ai_changes.md`; deviations from the brief and open choices go in `log/decisions.md`. Every prompt and seed
  verbatim in `log/prompts/`; auditor outputs verbatim in `log/audits/`. Nothing is deleted: rejects go to `archive/`.
  One git commit per logged step. A contact sheet for every render goes to `review/<shot>.jpg`; for every set, its
  repainted key frames and one move per key frame go to `review/m4/` (decisions 25: a projected set can't be orbited).
  A cut sent to the human for notes names each shot under the picture: shot ID, frame within the shot, edit time
  (`scripts/stringout.py ids`; human interventions 34). One shot's move for review: `scripts/review_move.sh <set> <shot> <tag>`.
- **Seeds:** every random process, in Blender and in Remotion, reads its seed from `config/seeds.json`; main 1108.
- **Shot IDs** (1–85, 78a–78c, the insert 77a for the take's coda and 83a, the third liner card: human interventions
  62; 84, the sources card, is retired and 85 is the series' end card: human interventions 48) never change: inserts take a letter suffix,
  removals retire their ID. Types: W the painted world (59: 46, the chant's letters on the stair, is rendered, human
  interventions 43), O outside objects rendered plainly (6), K code in Remotion (23), R the capture (1).
- **Driving Blender:** headless `bpy` scripts in `blender/` (Blender 5.2). After every change to a set, render a
  preview and look at it before moving on: a script that runs without errors isn't proof the shot is right. Use
  Brushstroke Tools or Grease Pencil, not hand-built geometry-node trees. Strokes must follow the painting's lines, not
  blur them: give every stroke layer flow curves (`blender/brush_flow.py` for projected paintings, straight grain
  lines for built objects; decisions 22), and stroke only what the shot's camera sees. An object that stands against the sky gets its outline brushed too: `project_paint(rim=)` adds a narrow flange to the stroked copy along the outline, so the strokes run out over the mesh's ruled edge (the tower's roof from under the eaves; production log 106). Geometry must make sense under the paint (human interventions 22): build
  bookcases, recesses, steps and the wall's foot as real shapes and give each surface its own flat-on painting
  (decisions 23). **The paint on a built set** (decisions 24, human interventions 26): render the shot's key frame from
  the built set, have the image model repaint that render with the layout kept (`config/stills.json` stage `repaint`),
  make a clean plate with the foreground objects painted out, and project both from the key camera onto the same
  geometry; the paint carries the light (flat white world, no lamps); a move stays inside what its key frame saw.
  Check every repaint against its render for drift before use, and split its paint by object with
  `world_common.layers` (decisions 27; human interventions 28): look at each key frame's `_fit.png` and its printed
  shares before rendering a move, so no object carries its neighbour's colours (sky on a roof); look at its `_front.png` close up too (decisions 30:
  the split blurs the edges of a many-coloured object unless called with `inside=False`; openwork, such as an
  arcade, is named in `sure=` so its solid parts are not taken for the background: decisions 41). Fit geometry to the
  picked picture, never to the words of its prompt (the cover's roof has six sides, its prompt said eight: human
  interventions 29): overlay the build on the picture's own lines (hips, edges, courses) and count before repainting,
  and refit the build to the picked repaint before projecting it (decisions 28: `scripts/fit_roof.py`,
  `scripts/fit_arcade.py` with `fit_capitals.py`, `scripts/fit_heap.py`; a fit that reads a colour takes its dark
  end too, as the night is near black at an arch's head (production log 87); a clean plate that paints the background differently is left out).
  Behind an object, each surface carries on with its own paint (`world_common.own_plate`, `rows_fill`), never one
  fill for all (below an opening the key camera never looked down through, its sky goes on with its own grain into one
  haze: `rows_fill(haze=True)`, production log 104); what a mirror or a glass floor shows is built behind it (decisions 29; human interventions 30). An object the camera leaves behind or a shot hides gets a wider hole in
  the paint behind it (`layers(wide=)`, `grow_fg=`), and anything added to a projected set hangs nearer than the
  set's unseen backs, which carry the wrong paint without showing it (decisions 39). Whatever is added to a stroked
  set and is not paint (a backing plane, a catch-all under the land) is seen by the camera only: anything that stands
  between the strokes and the white world shades them, and a bare test (`strokes=0`) cannot show it: render one
  stroked frame before a move (production log 69). **Outside** (decisions 26): the approved cover is the
  exterior's first key frame and is projected as it is, on a set fitted to its camera (`config/exterior_fit.json`);
  the land is one height field, and each key camera gets a relief of what it sees (`world_common.relief`); a long
  move is cut into phases, each re-keyed from a repaint of the phase before and dissolved at the joins
  (`scripts/m4_ext34.sh`). Figures are flat cards: no rigs, no lip sync, and
  no rocking to show singing: a figure moves only when the story moves it (human interventions 43). A walking figure is eight cards, the poses of
  one worked-out walk, shown one at a time, a footfall on the pulse; the card moves on with each change of pose so
  the standing foot stays planted (`world_common.walker`, `step`; decisions 32, 33): each pose is the picked take's
  own body, its own arms turned about the shoulder, over legs repainted from a collage drawn in that pose
  (`scripts/walk_collage.py`, `scripts/m4_walk.sh`; gaits `stride` and, for the stair, `climb` and the sixteen-pose `climbx`, `WALK_N=16`); asked in words or
  with a pose guide, the image model repaints the take's own pose. A figure the camera sees from more than one side has a set of cards for each
  (decisions 45: the stair's `angles=1`; `scripts/climb_views.py`: from behind the take's own legs moved by code, from
  three-quarters behind collages repainted), the same poses in each, and the set shows the side the camera is on. A cut-out's rim comes off before a set uses it
  (the `_bare` picture; `scripts/cutout_edges.py` lists every cut-out's light rim): a wide painted paper border with
  `scripts/derim.py`, which follows its colour inwards, and the few pixels of old ground round a clean cut with
  `scripts/trim_rim.py`, which takes the same off all round and keeps the canvas (derim bites into pale skin: never
  on a hand; `seat=` puts a derimmed picture back on its canvas and fills the pin-holes derim cut). Look at a cleaned
  picture on a dark ground at its full size before a render: flecks of the old paper show there, not on a sheet
  (`white=`; old beside new at true size: `scripts/edges_sheet.py`). A card keeps its picture's own soft edge (`wc.CARD_COVER`, `cover=1` on every job with a card seen
  large: a mesh cut cell by cell at the outline shows in steps at full size; human interventions 64, decisions 56);
  an object whose mesh splits the room's paint (the library's lamp) is cut finer instead (`lamp_n=735`). A figure
  that turns does it in poses a few frames apart, each a view of its own from the image model (shot 8: six cards,
  `turn=`; human interventions 66). **Level of
  detail** (decisions 41; human interventions 35): where a close shot enlarges a wide painting behind sharp cards,
  render the painting bare from the close camera, have it repainted at that size (stage `notes2`) and project it
  from there (`set_library.py key_view= paint= plate_name= sl= sw=`), after giving it the wide painting's broad
  colour (`scripts/match_plate.py`, the clean plate with it); strokes as fine as the cap allows (decisions 42:
  `sl=0.7` on the lectern's key; try one stroked frame per key); a `range=` strokes only what its own frames see;
  a camera that stays where its key camera stood (a zoom) uncovers nothing and needs no clean plate. Where a
  set's shots all look into the middle of its wide key and move, the close painting is set into the enlarged wide
  one (`scripts/crop_key.py`, `key_inset.py`: the tower top, decisions 44), so no move looks past it; a prop that
  stands still there is painted again in the room's hand and brushed finer than the room (`fig_strokes=0.3`). Cuts inside
  one key frame are `views=` (stair) and a zoom and pan `path=` (library). The slide's picture is made by `scripts/slide.py` (`seq=` draws the strike on over frames: `slide_seq=`); the shouting
  Engineer's pumping fist by `scripts/pump.py`.
  **Close-ups** (decisions 35; `blender/set_book.py`): the camera stands on the key camera's own line of sight to
  what it looks at (`along()`), never to one side of it or lower; words from code lie on a bare sheet, never on or
  under a stroked surface (strokes stand over anything laid on their surface, however high, and up to 18 mm proud of
  it: a card that lies level with a stroked surface is crossed by them, so the turned page starts a little open, `lift0=`; decisions 45); the page's heading is
  `scripts/page.py`, the page-turning hand lies palm up, its fingers alone under the page (never the palm: a page's edge across a palm with the thumb on top reads as a page through a hand; decisions 47, human interventions 42), shaded by the page at its edge (`hand_shade`), its thumb a card of its own (decisions 43), the crystal apart from its plinth `scripts/orb.py`.
  **Code-made pieces** (decisions 36): what must be exact, in step with the music or lettered is made by a script
  with a check sheet in `review/m4/`, never asked of the image model: `scripts/orb_windows.py`, `coins.py`, `gold_strip.py`,
  `scales.py`, `covers.py`, `box_parts.py`, `hand_parts.py`, `underdrawing.py`, `constellations.py`, `counter.py`, `box_tag.py`, `unbell.py`, `pullback.py`; a card can show piece by piece from
  a grey `_order.png` beside it (`fill=`); a thing that is built comes in along itself from its foot (`grow_order.py`). A sheet of light or tint meant for the whole picture hangs at the lens,
  not in the scene. A shadow or a line of type on a painted surface is a sheet that darkens the paint behind it, seen by the
  camera only (`world_common.tint_sheet`: the queue's shadows, the heading on the lectern book with `page=`); shadows run
  away from the world's one sun, which stands off the cover's left edge, 50 degrees left of the cover camera's line of
  sight (decisions 48; human interventions 43), and the set prints where it lies across the picture.
  A built prop checks its own clearance from the walls and refuses to render inside one (the tower top's box). Things that move (cards, pours, tumbling books) are bare paint: strokes stay on surfaces at rest. What a moving thing carries is painted by the image model flat-on in its set's hand (stage `notes10`: `surf_pour_gold`, `surf_coil_scales`, `surf_book_back`) and made to fit by code (`scripts/pour_paint.py`: light and colour evened over more than a coin, repeated mirrored off the crest; `coil_paint.py`: a tile that repeats along the body; `book_back.py`), never a stipple or ruled lines made by code (human interventions 52); where it meets what it lies on it thins into single coins (`set_vault.py`: `clear`, each point's height over the gold, set every frame). To see a moving thing's outline apart from its paint: `coil_flat=1`.
  A pamphlet is built as the few sheets it is (`world_common.booklet`, `two_faced`) and held with its fore-edge to the camera.
  **The lectern book's pages** (decisions 52; human interventions 55): each top page is built on its outline as the picked repaint draws it (`scripts/fit_page.py` → `config/book_fit.json`, `review/m4/page_fit.jpg`), on the cross-section the wave of its foot gives it, and the stacks end along the same lines; a page that turns is paper, bent a frame at a time (`set_book.py bent()`, `turns()`; `curl=`, `twist=`, `relief=`): its fore-edge leads while it is lifted and trails as it falls, it lands as the other side's page is drawn, it is in shade where it stands off the light and shades the page under it, and the hand rides its fore-edge (`tip()`, which refuses to render a page through the hand). What lies on a page (words, a drawing, a shade) is a sheet on the page's own grid, each at a height of its own (of two sheets at one height one vanishes); a flat sheet over the book hangs clear of the pages' humps (16 mm). A stroked solid keeps the faces whose middles a camera sees (`facing=True`): a board with a stack on it is cut fine enough that its rim's faces are among them (`SEEN_DEBUG=1` lists them).
  **Outside objects** (decisions 37; `blender/set_objects.py`): the LP bin, the turntable and the gatefold are
  rendered plainly in Eevee, without paint or strokes; their printed faces are code-made (`scripts/sleeve_art.py`,
  `record_art.py`, `gatefold_art.py`); the record's grooves are the master itself, wound at 33⅓ rpm
  (`scripts/record_grooves.py`; human interventions 44) as a stereo cut: a V whose spindle-side wall is moved by the
  left channel and whose edge-side wall by the right, a relief map and a map of the two walls, each lit by the side
  it faces (decisions 51; human interventions 53).
  **A fault in a picked repaint** is mended in the picture by code where the mend is exact, not by asking the image
  model again (decisions 48): a round room's surface takes its own paint from the point that mirrors it
  (`scripts/room_even.py`, the tower top; `set_towertop.py floor_mask=` gives it the masks and the camera), and its
  floor and parapet are one object with a plate of their own, filled the same way wherever a kerb or a post hid them
  from the key camera, so that nothing's paint is projected through it onto them (`ground=1`; decisions 49); rows of
  books painted in two pieces are slid straight (`scripts/straighten_books.py`). A card whose feet a step would cut
  off hangs nearer the camera, scaled about it (`set_stair.py near=`). Shot 46 is the stair from outside its well, the wall's near side left out
  (`set_stair.py out=1`, a key frame of its own): the chant's word goes up the column, a letter over each step, read
  left to right (`letters=46`, `scripts/chant_letters.py`; decisions 49). A cut-out with a part that moves and a part
  that stays is split by code (`scripts/bell_parts.py`: the bell under its beam). The tower throws its own shadow
  by the same sun (`set_exterior.py tower_shadow=`). The deck's arm turns in `XYZ` order (pitch about its own axis); its cradle has a low lip on the record's side, and the set prints the lifted arm's clearance over it and refuses to render without it.
  Fallback for any set that won't come together: a projection-painted plate with a camera move.
- **The edit** (M5 on; decisions 47): `remotion/src/Edit.tsx` puts every shot at its frames from `timing/map.json`. W and O
  shots are their rendered moves, staged by `scripts/m5_stage.py` (`timing/m5_sources.json` says what each shows); a
  run of stamps takes the split layout of `config/split.json` (the picture pushed left and held, the due-date card
  at the right; the dissolves and 78a's gloss are set there too). Check stills: `node scripts/m5_stills.mjs` (any frames of the edit:
  `… frames <composition> <frame,…> [name]` → `scratch/m5/`), then
  `scripts/m5_animatic.sh` renders `review/m5/animatic_ids.mp4` (each shot named under the picture, for notes) and
  `animatic.mp4`. Remotion's bundles are copies of `remotion/public`: the scripts clear theirs, and none may be left
  in `/tmp`, which is memory here (production log 102). A layer that is moved or scaled slowly goes through
  `config.ts smooth()` (a hair of perspective), or Chrome snaps its type to whole pixels and it jumps (production log 103).
  The sticker's words are `config/sleeve.json sticker.lines`, on the sleeve and in the look. Two looks can be on screen at once, so each `Look` carries its own filter ids.
  The sung line lies on a pad of paper at the foot of the frame, its page turning and bending for the next line
  (`components/Captions.tsx`, `config/look.json captions`; off in the shots that carry their own words). The margins
  (55–61, 63) set the lines as the book's text beside ink drawings from the image model, drawn on in pen order
  (`scripts/margin_trace.py`; 59 is the series' probe, `assets/ref/probe_80s.png`; 60's swarm takes its probes from the eight drawings of `config/margins.json`, seven of them the probe from other sides). The mill (61, 63) is the one
  place a video model's frames are shown: the drawing run whole through LTX-2.3, image to video (`config/clips.json`,
  `scripts/clips.py` inside `scripts/comfy_batch.sh`, `scripts/clip_frames.py`; decisions 49). The chant's words (43–45) lie on
  shot 42's last frame. The capture (78b, 78c) is the human's recording cropped to the page (`config/capture.json`,
  `scripts/suno_capture.py`): the browser's and the player's bars, where an account's name stands, are not shown;
  under 78c's two lit phrases a caption says they were asked for and are not in this take (`config/sleeve.json
  caption_78c`; measured by `scripts/key_meter.py`). The liner notes are three cards (82, 83, 83a:
  `config/sleeve.json card_print`, `components/Cards.tsx`): the table, its last two rows with the note on Suno's
  CEO, and the other notes.
- **The finals** (M6; decisions 53): `scripts/m6_renders.sh <job …|all>` holds the command each W and O shot was last
  rendered with (one job a shot; until M6 they lay in scratch scripts) and renders it at 1920×1080 into
  `renders/m6/<set>/` (`dest=m6`; samples 64; `tile=512`, without which a full-size frame's buffers take the heavy
  shots past the cap; a job stopped at the cap runs once more with `persist=0`); a stopped run is taken up with the
  same command. A change to a shot goes into that script. `scripts/m6_compare.py` holds every full-size frame against
  the animatic's frame of the same number.
  `CHECK=1 scripts/m6_renders.sh …` renders one frame of each job at the animatic's size, and `scripts/m6_check.py`
  holds it against the approved frame in `renders/m4`: the same command gives the same pixels, so after a change to a
  set's script every shot it was not meant to change must still come out at 0.00. `scripts/m6_stage.py` stages the
  full-size frames (`m5_stage.py` puts the animatic's back); `scripts/m6_final.sh [tag]` renders the edit →
  `renders/final/` and a labelled half-size copy for notes → `review/m6/`; a change to the sound alone is put on
  the rendered picture with `ffmpeg -c:v copy` (production log 116); `scripts/srt.py` → `subtitles/`; the
  vertical cuts are four Shorts, each one unbroken stretch of the edit (`config/shorts.json`,
  `remotion/src/Shorts.tsx`, compositions `Short-<id>`; decisions 55; never 78a, 78b or 78c in one): the picture
  enlarged per shot (`views`), the card's rows under it where the Short has a `card`, the story named in a row's typed line marked while its
  line is sung (`book`, each stamp's `book` in `config/stamps.json`: never the company's row, which reads as a
  charge; human interventions 62), the sung line on the pad, the series' foot line (`foot_note`); rendered by `scripts/m6_shorts.sh [tag]` (a labelled half-size copy for notes and the
  full-size file of each); the thumbnail is `config/thumbnail.json` `pick`, put in place by `scripts/thumbnail.sh`: G3 of the options (human
  interventions 71; decisions 59), shot 47 rendered again for the thumbnail alone, without added words, the slide's strike drawn and
  the Founder nearer the slide (human interventions 70). The options (human interventions 69; decisions 58): `config/thumbnails.json`,
  `scripts/thumbnail_bait.py` → `renders/thumbnails/`, `review/m6/thumbnail_options.jpg`; A is the bare frame, the slam in 40
  (the due-date card's blurbs name real books, so never the card); a shot rendered again for a thumbnail goes under its
  look with the composition `LookStill`; `device=cpu` on any set's command keeps a
  render off the card when another project has it. A full-size render is written as BT.709 and tagged
  (`--color-space=bt709`): left to itself Remotion writes BT.601 without a tag, which players take for BT.709 at
  this size (production log 114).
- **The audit** (M7): `scripts/audit_prompt.py` writes `docs/audit_prompt.md` from the files the video is made from
  (the shots, the lyric with its stamps, the card, the liner notes with their links, the Shorts, Claude's own choices
  to check first); run it again after any change to them. The human pastes it into another lab's model; the answer
  goes verbatim into `log/audits/`, and any finding Claude rejects goes to the human. The first audit (ChatGPT,
  Gemini, Copilot; 2026-12-13) is triaged in `log/audits/2026-12-13_m7_triage.md`, the human's rulings in human
  interventions 62; a change to a stamp or a liner row is put to the human in its exact words before any render.
- **The release** (human interventions 67; decisions 57): `scripts/release.sh` stages v1.0 in `release/` from the
  approved candidate (`RC=` in the script) and checks every file in its tars against the manifest;
  `scripts/release.sh --create` makes the draft on GitHub, only when the human asks, as with any push. The human's
  screen recording (`assets/capture/`) goes into no tar. A tar carries its files' times: a set rendered again writes its
  plates anew (the same bytes, a new time), and `takes.tar` then differs from the uploaded one until the times are put
  back (production log 131). `docs/release_notes.md` and the README's "Where it stands"
  are written by hand; `METADATA.md` by `scripts/metadata.py`. The order of what is left is in `docs/plan.md`, Release.
- **Large files** (audio, generated assets, renders, the edit) stay out of git; run `scripts/manifest.sh` after adding
  any. Log the command that regenerates them. Check `df -h ~` before big renders (79 GB free at setup).
- **Sibling projects** in `~/Projects` are reference only: read them for method, never modify them.
  `../sitting-on-it` has the latest setup, logging and Remotion conventions and the ComfyUI stills pipeline
  (`scripts/comfy_client.py`, `stills.py`, `contact_sheet.py`: copy them at M3); `../sugar-push`, `../press-create` and
  `../all-systems-operational` the Blender sets and headless render scripts.
- **Tools:** Python steps run on this repo's `.venv` (`uv sync`; torch 2.8 cu128, WhisperX 3.8.6; WhisperX needs
  `NLTK_DATA=$PWD/.venv/nltk_data`). Captures use Puppeteer (`npm ci`; Chrome from `~/.cache/puppeteer`). Blender
  5.2 (`blender`), ComfyUI in `~/ComfyUI` (FLUX.2 [dev]) and WhisperX need the RTX 5090.

## Shared machine: memory plan

One RTX 5090 and 38 GB of RAM serve every project. Check the others are idle (`nvidia-smi`, `ps`, `uptime`;
`scripts/wait_idle.sh`) before anything heavy, and never run two heavy jobs at once. ComfyUI will fill RAM: earlier
projects saw 32–33 GB held at idle and batches stopped for low memory.

1. **Before a batch:** check `free -h`, `nvidia-smi` and `df -h ~`. Nothing else on the GPU, no training run.
2. **Start ComfyUI fresh** for the batch and record its PID.
3. **One process, one job at a time.** Never point a second script at the same ComfyUI queue.
4. **One model at a time.** Free the models (`POST /free`) between stages.
4a. **Cap Blender with `scripts/capped.sh <GB> <command>`** (22 or less): stroke layers can take 36 GB, and
   `systemd-run -p MemoryMax` is not enforced here. Render a move with `bake=1` (the strokes frozen into meshes:
   decisions 34) when its memory comes near the cap, as the library's does. Never start Blender while a ComfyUI batch runs, tests included.
5. **Sample RAM, swap and VRAM every 2 s** to `log/render_logs/`, and log the peak.
6. **Make batches resumable** (skip existing takes), so a stopped batch restarts with the same command.
7. **Afterwards:** free the models and stop the server by its PID. Confirm RAM is back to its idle level.
