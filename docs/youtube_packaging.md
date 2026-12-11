# Title, description and chapters

## Research (how to refresh it)
The reference channel (the user's model) is `https://www.youtube.com/@zackmils`. Pull every title, view count and description with yt-dlp (no download):
```bash
yt-dlp --flat-playlist --print "%(view_count)s\t%(duration)s\t%(title)s" "https://www.youtube.com/@zackmils/videos" | sort -nr
yt-dlp --skip-download --print "=== %(title)s | %(view_count)s\n%(description)s" "https://www.youtube.com/watch?v=<id>"
```

**Snapshot 2026-12-01** (15 videos):

| Views | Title |
|---|---|
| 1.29M | What If Your CRUSH Moved Into Your HOUSE? |
| 835K | …Was Tokyo's DRIFT QUEEN? |
| 751K | …Become Your TUTOR? |
| 700K | …Became Your STEPSISTER? |
| 689K | What If the Nerd DATED the Head Cheerleader? |
| 77K–139K (lowest) | the titles without "crush": Two Wives, LEVEL 1, TWO Dates To PROM |

## Title formula
- **"What If Your CRUSH [verb] [ONE CAPS TWIST WORD]?"**: the top 4 all use it.
- Six to nine words; exactly one or two shouted words (CRUSH + the twist); a question mark.
- It must differ from the channel's existing titles. For crush_roommate the pick was **"What If Your CRUSH Became Your ROOMMATE?"** (their #1 is "…Moved Into Your HOUSE?").
- Give the user one recommended title + 3 alternatives.

## Description template
```
What if <premise in one line>? <1–2 emojis>

<Setup in 2nd person: who "you" are, the crush's name, how it starts. 2–3 sentences.>

<A list of the funniest moments in one sentence: "She steals ..., calls you ..., ...">

<The emotional turn, without spoiling the ending: "Then her apartment is ready. And she has to leave.">

Watch till the very end, you won't see it coming. 💙

💬 Would YOU have <the key decision>? Tell me in the comments 👇
🔔 Subscribe for more "What If" stories every week!

⏱️ CHAPTERS
0:00 <hooky chapter title>
...

━━━━━━━━━━━━━━━━━━
CREDITS
Music & sound effects: generated with ElevenLabs

#whatif #animation #storytime #crush #romance #<topic>
```

## Chapters
```bash
python3 src/tools/chapters.py <p>            # scene starts on the finished cut's clock (needs final_clock.json)
python3 src/tools/chapters.py <p> --lines    # every paragraph, for finer chapters (--min-gap 20 s by default)
```
- Write short, curiosity-driven titles: a quote ("Hey, Husband"), a hook ("Only One Bed"), an object ("The Sketchbook Falls").
- Don't spoil the twist: "Wake Up" hints at it. Offer a neutral name if the user wants a full surprise.
- YouTube rules: the first chapter at 0:00, at least 3 chapters, each at least 10 s long.

crush_roommate's chapters are in its `notes.md`.
