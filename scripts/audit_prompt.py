"""docs/audit_prompt.md: M7's audit prompt for another lab's model (brief: "a fact check of every stamp and
liner-notes claim, plus the conflict-of-interest audit, by another lab's model"; human interventions 58). The human
pastes the whole file into the auditor, in a fresh chat with web access on, with the video attached where the app
takes one; the auditor's answer goes verbatim into log/audits/.

The instructions, the stakes and the list of Claude's own choices are written here; the material is read from the
files the video is made from (timing/map.json: the shots and the lines as sung; config/stamps.json, liner.json,
sleeve.json, capture.json, shorts.json), so the auditor checks what is on screen. Run again after any change to them.
After Sitting On It's scripts/audit_prompt.py (same author, MIT).
Usage: .venv/bin/python -I scripts/audit_prompt.py [as of, default today: "Dec 13, 2026"]
"""
import datetime
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
cfg = lambda p: json.load(open(ROOT / p))  # noqa: E731
MAP, STAMPS, LINER, SLEEVE, CAPTURE, SHORTS = (cfg(p) for p in (
    "timing/map.json", "config/stamps.json", "config/liner.json", "config/sleeve.json", "config/capture.json", "config/shorts.json"))
SHOT = {s["id"]: s for s in MAP["shots"]}
SOUND = {s["id"]: s for s in MAP["sounds"]}
ROWS = {r["id"]: r for r in LINER["rows"]}
NOTES = {n["label"]: n for n in LINER["notes"]}
AS_OF = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().strftime("%b %-d, %Y")


def at(sec):
    return f"{int(sec // 60)}:{sec % 60:04.1f}"


HEAD = f"""You are auditing a satirical music video before release. Be a strict, fair fact-checker and editor. The song is
already recorded, so its words can't change: propose the smallest fix in what can (a stamp's name, year or tier, the
typed line under a stamp, a liner note, the disclosure, a link, which row a Short marks), or say plainly that
something can't stand and why.

STEP 0: STATE YOUR STAKE
Before anything else, say who made you and what stake your maker has in this video. Known stakes:
- Anthropic made Claude, which drafted the lyrics, chose the cases, wrote the stamps and the liner notes and made the
  video. Anthropic is one of the companies this kind of criticism is about. It is not on the video's due-date card:
  it appears only in the disclosure (its CEO's essay title).
- OpenAI has a stamp ("HER", 2024). Meta has two (META, 2021; OCULUS, 2015). Palantir and Erebor have one each.
- Microsoft: the creator worked there from 2014 to 2017, and Cortana is in the disclosure. Microsoft is also a large
  investor in OpenAI, and Microsoft Copilot has offered Suno (the Axios link in section D reports it).
- Suno generated the music; the video says so in its last minute, compares Suno to a machine in a novel, and quotes
  its CEO.
- Black Forest Labs (FLUX.2 [dev]) made the paintings the world is built from; Lightricks (LTX-2.3) moved one ink
  drawing. Blender and Remotion rendered everything else.
- Google, xAI and SpaceX are not in the video. A SpaceX stamp was drafted and cut with its half-verse (section H).
If your maker, its products, its investors or its executives appear anywhere in the video or its sources, say so, and
keep that stake in mind for every finding.

THE PROJECT
- A satirical music-video series about AI and tech ("Derivative Work"). Its rules: claims are sourced and tiered by
  evidence; the makers' conflicts of interest are disclosed; quotation marks mean verbatim words; no real person is
  depicted, named in the lyric or imitated; no logos.
- This video: "Chapter One (The Torment Nexus Suite)", {at(MAP['duration'])} long. A 1970s progressive-rock concept
  album "based on" Don't Create the Torment Nexus, the novel that exists only in Alex Blechman's 2021 tweet. The
  sleeve lists five chapters and the band only ever plays Chapter One. The premise: the founders didn't skip the
  book; they read the first chapter, where the wonders are, and stopped. The video is a library's copy of the LP. Its
  due-date card is the only place real names appear: each stamp is a company, a year and an evidence tier, with one
  typed line under it. The cast is invented and faceless: the Author, the Founder, the Engineers. The record admits
  in its run-out groove that Suno generated it, and the closing cards are its liner notes.
- Authorship: lyrics drafted by Claude (Anthropic) and approved by the creator. Music: Suno v6, one take, post-filtered;
  nobody sang or played. Video: made by Claude (Claude Code) in Blender and Remotion from paintings by FLUX.2 [dev];
  every word on screen is set in code from the files quoted below. The creator approved each step and recorded the
  capture of the Suno page.
- The material is current as of {AS_OF}. If you know of anything later that changes a fact, flag it.

WHAT TO CHECK
1. Facts. Every stamp (name, year, tier, typed line) and every liner-notes row and note, against primary sources:
   who named what after what, who said or posted what and when, what each linked page says. Open the links.
2. Years. Say what event each stamp's year dates, and whether it is the right year for what the stamp and its typed
   line say. The production's own doubts: Erebor (2026 is its national charter; it was announced earlier) and Oculus
   (Ernest Cline said in 2015 that Oculus treated the book as required reading; the handout was reported in 2016).
3. Tiers. NAMED IT, CITED IT (DISPUTED), HANDED IT OUT, COMPARED TO IT. Is any rounded up? Is "disputed" on the right
   rows, and only there? Does a row leave out the company's or the author's own account where one exists?
4. Quotes. Anything in quotation marks must be verbatim and credited to the right speaker: "her"; "It's not really
   enjoyable to make music now." Check that each paraphrase beside a link ("tools for good", "a reminder not to
   misuse it", "says he had no involvement", "wished he had chosen different words", "read both as utopian and as
   ironic") says what its page says. The Suno CEO's quote must never appear without his later remark.
5. The brief's own open facts: Erebor's current status; any legal development in the Johansson and Sky dispute; the
   Oculus year; the tweet's date (Quote Investigator gives both November 8 and November 28; the production uses the
   8th); whether Alex Blechman is credited properly.
6. Fairness, in every direction.
   - The premise is a joke about reading habits, not a finding. Does any stamp, picture or pairing claim more than
     its source supports: that a company did harm, rather than that it took a name, cited a film or handed out a book?
   - "Turn the Page" (section B) sings each wonder going bad. In the full video no stamp lands there. In one Short
     (section F) the due-date card stays under the picture, its four rows at full strength under a head that says
     the lines are how the stories go on, and while each line is sung a marker runs over the story named in one
     row's typed line (not over the company): "the stone looks back on everyone who stares" beside "The Lord of the
     Rings" in PALANTIR's row; "the gold beneath the mountain wakes the dragon from its lair" beside "The Hobbit"
     in the row of EREBOR, a chartered bank; "the mirror-realm is where you hide while the real world burns away"
     beside "Snow Crash (1992)" in META's row; "the voice inside the glass outgrows you and doesn't stay" beside
     "a 2013 film's title" in the row of "HER". (A first audit found that marking the company's row turned the
     novel's warning into a charge.) Does the marking as it is now still read as a statement of fact about the
     company? If so, what is the smallest change that keeps it clear which story each wonder was named from?
   - "The other side" (section D) gives Noah Smith and Charles Stross one sentence each. Is each summary accurate?
     Is a stronger objection to the premise missing?
   - Does anything let a company off: a softer tier or a kinder typed line than the sources support?
7. Conflict of interest. Claude chose which companies get a stamp and wrote every word about them, and its maker is
   in the same business. Is there a tilt in Anthropic's favour: in which cases were chosen, in Anthropic appearing
   only in the disclosure and not as a stamp, in how OpenAI's and Meta's rows are worded against Anthropic's
   sentence? Would a fair card carry an Anthropic row, and what would it say? The same question for Microsoft
   (the creator's former employer; Cortana) and for Suno (the tool the video was made with, and then criticises).
8. Real people. No executive is named in the lyric or shown. If the video or stills are attached, check that no
   figure is a likeness of a real person (the figures have no faces) and that no voice, sung or spoken, resembles
   Scarlett Johansson's. Names of people appear only in the liner notes (section D) and on four book covers.
9. Other people's work. The lyric and the picture must stay clear of Tolkien's names, wording and imagery (no ring,
   eye, dark tower, lone mountain or halfling; the dragon is coils under gold and never shows a head), of any real
   album cover or band's signature look, and of stills from Her, Ready Player One or Minority Report. The stamps'
   typed lines and the liner notes do name The Lord of the Rings, The Hobbit, Snow Crash and Ready Player One, as
   facts; four invented plain covers carry those titles and their authors' names (section E). If the audio is
   attached: no melody, riff or lyric taken from a real progressive-rock song.
10. The Suno reveal (section A, from 78 to 79; section E). Is "Hindi and Urdu: listen." right for the word? Is "A
    critic has compared Suno to the versificator" a fair account of the linked page, and fair to Suno? The two
    phrases the video lights up on the real generation page ("odd time signatures", "key change up a step") are
    there because the take has neither (measured, scripts/key_meter.py: the last chorus is at the pitch of the
    first, and no passage runs in an odd metre; the take does change key between movements), and the caption
    under them reads "Asked for. Not in this take.": is that framed as a fact about this take and not about Suno
    in general?
11. Disclosure (section D, and the sticker in E). Complete and accurate, including your own maker's stake? The
    "Review" note names the models of the first audit and what it was: say whether that wording is fair to what an
    audit like yours can and cannot check, and give the wording you would accept.
12. Anything that could be read as a claim about a company's soundness or as advice to buy, sell or bank anywhere.

OUTPUT FORMAT
- First line: your stake (Step 0), and whether you could open web pages and whether you saw the video. Without web
  access, mark every factual finding "unverified (no web access)" rather than guessing.
- Then numbered findings, most serious first. For each: severity (must fix / should fix / nit), the exact item (a
  stamp by its name, a liner row or note by its label, a shot by its ID, a Short by its ID), the problem, the source
  (a URL, or "none found"), and the smallest fix. Mark each finding as fact or taste.
- Then: claims you could not verify either way.
- Then a stake check: list any finding where your fix would make your maker, its products, its investors or its
  executives look better, or a competitor look worse, and say why it is still warranted.
- Do not write new lyrics or a new version of the song.

=== THE MATERIAL ==="""


def shots():
    out = ["A. WHAT THE VIDEO SHOWS, SHOT BY SHOT (times are the video's; W: the painted world, built in 3D; O: the record,",
           "its sleeve and the turntable, rendered plainly; K: cards and lettering set in code; R: a screen recording.",
           "The descriptions are the production's shot list.)"]
    sec = None
    for s in MAP["shots"]:
        if s["section"] != sec:
            sec = s["section"]
            out.append(f"[{sec}]")
        out.append(f"- {at(s['start'])}  shot {s['id']} ({s['type']}): {s['shot']}")
    out += ["- Shot 84, a card listing every source link, was cut; the links go in the video's description (section G).",
            f"- In shots 48, 49 and 54 the slide behind the Founder shows the book's title with its first word struck out in "
            f"red paint: \"{SLEEVE['album']}\" without \"Don't\"."]
    return out


def lyric():
    landed = {}
    for st in STAMPS["stamps"]:
        landed.setdefault(st["shot"], st)
    out = ["B. THE LYRIC AS SUNG, WITH THE STAMP THAT LANDS AFTER A LINE (the captions print these words; who sings is in",
           "brackets; all three voices are generated)"]
    sec = None
    lands = sorted(((SOUND[f"stamp_{k}"]["edit_start"], st) for k, st in landed.items()), key=lambda x: x[0])
    for ln in MAP["lines"]:
        while lands and lands[0][0] < ln["start"]:
            t, st = lands.pop(0)
            out.append(f"      STAMP at {at(t)}: {STAMPS['separator'].join(st['text'])}")
        if ln["section"] != sec:
            sec = ln["section"]
            out.append(f"[{sec}]")
        out.append(f"  {at(ln['start'])}  [{ln['part']}] {ln['text']}")
    for t, st in lands:
        out.append(f"      STAMP at {at(t)}: {STAMPS['separator'].join(st['text'])}")
    out.append("(The chant \"Disruptio! Synergia! Velocitas! Scala!\" is mock Latin and is lettered on screen. \"Chapter Two...\" is "
               "whispered; nothing follows it.)")
    return out


def card():
    h = SLEEVE["card_heading"]
    out = ["C. THE DUE-DATE CARD (the only place in the video with real companies' names; plain typewriter and rubber-stamp",
           "type, no logos)",
           f"- Typed heading: {h['labels']['author']}: {h['author']}. {h['labels']['title']}: {h['title']}. {h['series']}. "
           f"Call number {' '.join(h['call_number'])}. (All invented: there is no such book or author.)",
           f"- Pocket: \"{SLEEVE['library_stamp']}\" (no real library is named)."]
    for st in STAMPS["stamps"]:
        t = SOUND[f"stamp_{st['shot']}"]["edit_start"]
        line = f"- Stamp, at {at(t)} (shot {st['shot']}): {STAMPS['separator'].join(st['text'])}"
        if st.get("blurb"):
            line += f"\n    Typed under it: {st['blurb']}"
        if st.get("image"):
            line += f"\n    The lyric's image it answers to: {st['image']}. Liner-notes row: {st['liner']}."
        if st.get("verify"):
            line += f"\n    The brief's own doubt: {st['verify']}"
        out.append(line)
    out.append("- The typed lines are Claude's wording, cut down from the liner notes; the creator approved them.")
    return out


def src(sources):
    return "".join(f"\n      [{s['text'].strip()}] {s['url']}" for s in sources)


def liner():
    c1, c2, c3 = (SLEEVE["card_print"][k] for k in ("82", "83", "83a"))
    out = [f"D. THE LINER NOTES (three cards at {at(SHOT['82']['start'])}, {at(SHOT['83']['start'])} and {at(SHOT['83a']['start'])}; "
           "under each item, the link the production relies on, with the words it hangs on)",
           f"- Card 1, a table: {' | '.join(c1['headers'])}"]
    for k in c1["rows"]:
        r = ROWS[k]
        out.append(f"    {r['image']} | {r['case']} | {r['tier']}{src(r['sources'])}")
    out.append("- Card 2, two rows of the same table, then a note:")
    for k in c2["rows"]:
        r = ROWS[k]
        out.append(f"    {r['image']} | {r['case']} | {r['tier']}{src(r['sources'])}")
    for card, name in ((c2, None), (c3, "- Card 3:")):
        if name:
            out.append(name)
        for n in card["notes"]:
            s = NOTES[n["label"]]
            out.append(f"    {n.get('print_label', n['label'])}: {s['text'].replace(n.get('omit', chr(0)), '')}{src(s['sources'])}")
    out.append("  (The cards as they stand after a first audit by ChatGPT, Gemini and Copilot on December 13, 2026: "
               "log/audits/2026-12-13_m7_triage.md. The quote and the later remark of Suno's CEO are one note and are never shown apart.)")
    return out


def words():
    b, e = SLEEVE["back_cover"], SLEEVE["etching_78a"]
    books = "; ".join(f"{x['title']} ({x['author']})" for x in SLEEVE["books_29"])
    return ["E. THE OTHER WORDS ON SCREEN",
            f"- The sleeve: the band \"{SLEEVE['band']}\"; the album \"{SLEEVE['album']}\", \"{SLEEVE['album_subtitle']}\" (band and "
            "record are invented).",
            f"- The sticker on the sleeve, in the opening and wherever the sleeve is the picture: {' / '.join(SLEEVE['sticker']['lines'])}.",
            f"- The back cover ({at(SHOT['80']['start'])}): {b['side_one']['label']}: "
            + ", ".join(f"{t['title']} {t['time']}" for t in b["side_one"]["tracks"]) + f". {b['side_two']['label']}: "
            + ", ".join(f"{t['chapter']}: {t['title']}" for t in b["side_two"]["tracks"]) + f", each marked \"{b['side_two']['mark']}\".",
            f"- The lectern book's page and the hire's single page: \"{SLEEVE['page_5']}\".",
            f"- Shots 29 and 30: four thin books on invented plain covers, each with its real title and author: {books}. Each is "
            "about a pamphlet thick; one is a single folded sheet; the page the hire opens is headed \"CHAPTER ONE\".",
            f"- Shot 25: the wonders boxed, each with a price tag: {SLEEVE['tag_25']['price']} (invented).",
            f"- Shot 47: the slide: the book's cover and \"{SLEEVE['slide_47']}\". The Founder says \"Available today.\" and "
            "\"Inspired by a classic.\"",
            f"- Shot 51: a number on the banner climbing from {SLEEVE['counter_51']['from']:,} to {SLEEVE['counter_51']['to']:,}, with no label.",
            f"- Shot 78a, etched in the record's run-out groove: \"{e['word']}\", then \"{e['track']}\" and \"{e['take']}\" (the track's "
            f"title and the take's ID as Suno gives them). A caption under it: \"{e['caption']}\"",
            "- Shots 78b and 78c: a screen recording of the real Suno page for this track (its lyrics box, its style prompt, its "
            "list of takes), cropped so that no account name, email or payment detail is in the picture. Nothing on it is "
            "redrawn. A marker stroke lights up two phrases: "
            + " and ".join(f"\"{p['phrase']}\" ({p['where']})" for p in CAPTURE["phrases"]) + ".",
            f"- The last card ({at(SHOT['85']['start'])}): {SLEEVE['series']['title']}; {', '.join(SLEEVE['series']['socials'])}.",
            "- The thumbnail: the Founder's hand on the closed book (shot 40); no word and no real name on it."]


def shorts_():
    out = ["F. THE SHORTS (vertical cuts, each one unbroken stretch of the video with its sound; the title above the picture,",
           f"the sung line under it, and the foot line \"{SHORTS['foot']} · {SLEEVE['sticker']['lines'][0]}\")"]
    by = {s["shot"]: s for s in STAMPS["stamps"]}
    for s in SHORTS["shorts"]:
        a, b = SHOT[s["from"]]["start"], SHOT[s["to"]]["end"]
        out.append(f"- Short \"{s['id']}\", titled \"{s['title']}\": {at(a)} to {at(b)} of the video (shots {s['from']} to {s['to']}, "
                   f"{b - a:.0f} s).")
        if not s.get("card"):
            out.append("    No card and no real name in it." + (" The page's own type is left out; the lines are on the pad under the drawing." if s.get("bare_margins") else ""))
            continue
        if s["card"].get("book"):
            out.append(f"    Under the picture: {s['card']['rows']} rows of the due-date card with their typed lines, under the head "
                       f"\"{s['card']['head']}\". No row is marked or dimmed. While a shot is on screen, a yellow marker runs over "
                       "the story named in one row's typed line (given here after the row):")
        else:
            out.append(f"    Under the picture: {s['card']['rows']} rows of the due-date card with their typed lines. While a shot is on "
                       "screen, one row is run over with a yellow marker and the others are dimmed:")
        last = None
        for sh in MAP["shots"]:
            if not (a <= sh["start"] < b):
                continue
            m = s["card"]["mark"].get(sh["id"])
            sung = " ".join(w["w"] for ln in MAP["lines"] for w in ln["words"] if sh["start"] - 0.05 <= w["start"] < sh["end"] - 0.05)  # word by word: a line can run over a cut
            if m != last or sung:
                name = STAMPS["separator"].join(by[m]["text"]) if m else "no row marked"
                if m and s["card"].get("book"):
                    name += f": \"{by[m]['book']}\" marked"
                out.append(f"      {at(sh['start'])} shot {sh['id']}: {name}" + (f"   while: \"{sung}\"" if sung else ""))
            last = m
    out.append("- The Suno page and the etching (78a to 78c) are in no Short and not in the thumbnail.")
    return out


def links():
    out = ["G. THE DESCRIPTION'S LINKS (every source link, in the order the liner notes cite them)"]
    seen = set()
    for r in [ROWS[k] for k in SLEEVE["card_print"]["82"]["rows"] + SLEEVE["card_print"]["83"]["rows"]] + LINER["notes"]:
        for s in r["sources"]:
            if s["url"] not in seen:
                seen.add(s["url"])
                out.append(f"- {s['url']}")
    return out


OWN = """H. CLAUDE'S OWN CHOICES TO CHECK FIRST (its maker is in the same business as the companies on the card)
- Which cases got a stamp: Palantir, Erebor, Meta, OpenAI ("her") and Oculus. Anthropic has a liner row without a
  stamp ("The lyric itself", added after the first audit); Microsoft is in the disclosure only. A sixth stamp, SPACEX · 2015 · NAMED IT (drone ships named after ships in Iain M. Banks's Culture
  novels), was drafted with a half-verse that is not in the take, and is not in the video.
- The tiers' names and which row gets which. Only "her" is marked disputed.
- The typed line under each stamp (section C), and the year on each stamp.
- "A voice inside the glass ... and loves you like a friend" and "the voice inside the glass outgrows you and doesn't
  stay" lean on the plot of the film Her; the stamp says only that OpenAI's CEO posted the word.
- The other side is two sentences, and the choice of Noah Smith and Charles Stross to speak for it.
- The Suno reveal: the gloss "Hindi and Urdu: listen." (the liner note says "in Hindi"); the comparison to the
  versificator, attributed to an artists'-rights blog; the two phrases lit up on Suno's page and their caption.
- The row about Anthropic ("The lyric itself"): is "read both as utopian and as ironic" a fair account of the
  poem's reception, is an essay title the right example of Anthropic doing what the song is about or a mild one,
  and is a liner row without a stamp enough?
- The Short that shows the card beside "Turn the Page" (section F; check 6). At first it marked a company's row
  beside each line; after the first audit it marks the story in the row's typed line instead.
- The authors' names on the four book covers were added by the production (the brief asked for "its real title and
  author").
- Nothing here has been checked by anyone outside the production yet: this audit is the first."""


def main():
    md = [HEAD, ""]
    for part in (shots, lyric, card, liner, words, shorts_, links):
        md += part() + [""]
    md.append(OWN)
    out = ROOT / "docs/audit_prompt.md"
    out.write_text("\n".join(md) + "\n")
    print(f"{out.relative_to(ROOT)}: {len(MAP['shots'])} shots, {len(MAP['lines'])} lines, {len(STAMPS['stamps'])} stamps, "
          f"{len(SHORTS['shorts'])} Shorts, {len(chr(10).join(md))} characters, as of {AS_OF}")


if __name__ == "__main__":
    main()
