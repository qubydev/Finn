# Notes: crush_roommate

"What If Your Crush Moved Into Your House?" (Finn and Rosie Hart, Finn's one-bedroom apartment + Holloway College).
`script.md` = the user's full script, CUT from 21.8 to 14.8 min on 2026-11-29, then the spicier Mr. Flashlight scene added back (15.9 min) (the user: "remove around 7 min"). 2026-11-29: a cut of the coffee-mug scene was tried and undone by the user ("were good"): keep it. "You hear the front door open." restored before "And then it closes." (lost in the 7-min cut). Only whole
sentences / lines / scenes were removed; kept wording is the user's. Full version: `script.md.bak_full_21min` (+ `cast.json.bak_full_21min`).
Cut: the emoji in class (the Mr. Flashlight scene came back, rewritten so Rosie knowingly teases him), the art-class classmate visit, Jace's college scene (he first appears
at the party), the walk home, the bathroom/wardrobe/pillows montage, "Private art?", the lunchtime montage, party friends/dance line,
truth-or-dare warm-up, and short narration beats. ONE part (the user: "make the full").

## Status: DELIVERED (2026-12-01)
- [x] script + cast.json (168 quotes; speakers N F R L J; SFX lines for the rewind and the alarm)
- [x] **voice: ElevenLabs only**: narrator `a9ctrj1bOJsjnKNK157G`, Finn `BisSY1UaEgMipJLxtUuX`, Rosie `CUvmi6RSy4BQr6vnMyEw`, Leo = Will `bIHbv24MWmeRgasZH58o`, Jace = Eric `cjVigY5qzO86Huf0OWal`. 961 s.
- [x] ONE part, part1: 423 shots (s018 = rewind effect)
- [x] rendered by the user on Colab (720p 12 fps, 4-min chunks), joined in iMovie → ProRes "finn with crush.mov" (23.976 fps)
- [x] review fixes on the finished cut, patched in frame-exact (`src/tools/patch_final.py`)
- [x] soundtrack: 41 music cues + 94 shared effects / room sounds (`soundtrack/cues.py`, `src/tools/sound_mix.py`)
- [x] final file: `video_parts/finn with crush - sound.mov` (6.8 GB, ProRes + 24-bit PCM)
- [x] YouTube title / description / chapters (below)
- Note: the original cut without sound ("finn with crush.mov") is no longer on this Mac (the user removed it from the Desktop). To re-mix or re-patch, get it back from the user first.

## YouTube
Title: **What If Your CRUSH Became Your ROOMMATE?** (alternatives: "What If You Had to SHARE A BED With Your CRUSH?", "Your CRUSH Moved In... But There's Only ONE BED")
Chapters (finished-cut clock): 0:00 There's a Girl in Your Kitchen · 0:37 Leo's Phone Call · 1:12 She Chose YOUR Mug · 1:50 The Sketchbook · 2:47 Only One Bed · 3:17 The Morning After · 4:34 "Babe, You Left These..." · 5:14 "Hey, Husband" · 6:26 Would You Still Like Me If I Was a Worm? · 7:16 I Need a Fake Boyfriend · 7:53 The Green Dress · 8:16 The Party · 9:04 The "Flashlight" · 10:14 The Storm · 11:54 Moving Day · 12:27 The Sketchbook Falls · 13:47 Running After Her · 15:21 Wake Up
Description: see the conversation of 2026-12-01 / `docs/youtube_packaging.md` template.

## Parts
| Part | Time | Lines | Shots | Draft | Approved | Handed off |
|---|---|---|---|---|---|---|
| part1 | 0:00–16:01 | 0–382 | s001–s423 | Colab 720p 12 fps (user) | yes | delivered |

Scenes: opening kitchen (s001–s016) · "You're Finn" + Leo's call (s017–s035) · the counter + Leo's text (s036–s051) · sketchbook rush + bed talk (s052–s079) · night in bed (s080–s094) · the morning after (s095–s106) · mugs + duck tee (s107–s129) · college café ("Babe", Leo, headphones) (s130–s148) · couch, pillow, chase, almost-moment (s149–s173) · Leo with pizza (s174–s184) · the next few days + the dumbest questions (s185–s206) · "I need a boyfriend" (s207–s223) · the green dress (s224–s235) · the party (s236–s255) · Mr. Flashlight (s256–s283) · the storm + the landlord call (s284–s316) · the last night (s317–s322) · moving day + the sketchbook (s323–s364) · the parking lot + the kiss (s365–s400) · it was all a dream (alarm SFX) + CTA (s401–s418).

Sketchbook drawings (`assets/sketches/*.png`) are pencil-filtered renders of real shots (props `Sketch_*`).

## Review fix lists
### part1
Round 1 (all done, re-drafted as `part1/edit/opening_draft_v2.mp4`):
1. Rosie's hair → blonde ✔ (honey blonde, pink clip)
2. Finn was hoodie-shaped but recoloured → real t-shirt geometry ✔
3. Expressions were "dots and a line" → 2D sprite faces in the reference style ✔
4. Camera movement like the reference → eased motion presets, punch zooms, rack focus ✔
5. Narration text for the user's TTS → `narration_tts.txt` ✔ (dialogue via Fish)

Round (2026-11-29, 17 items from the 16:01 Colab render, user times ~8.5 s behind): all fixed, checked with stills (no video render):
storm lean-in heads 0.45 m apart · last night under one purple blanket (no arms out) · "Goodnight, Rosie" fades to black, morning fades up (camera no longer pulls into the ceiling = the white flash) · "Guess you're getting your apartment back" over Finn's shoulder · "She picks it up": kneels, rises hugging the book · "I wish she'd stay." readable close-up (caption above the tilted page) · sketchbook confrontation: Finn 0.7 m from Rosie (the over-shoulder camera went through her head = white flash) · no Leo when she walks out · pink clip (prop + TTS lines 326 / 373) · Finn looks at the clip in his hand · 'determined' face · no reach_up glitch (shrug) · hand-in-hand solved (take_hand) · hug: her hands on his shoulders, his on her waist, kiss from the side · pillow hug on his side, pillow upright in his arms · ending over a toon city (sets/city), bright clear morning, no return to the house.
Render pack is stale (built before these fixes): rebuild + push the library before the next Colab render.

## Library additions this video needed
- `sets/apartment` (new, reference quality)
- Finn: sleep tee / duck print / pyjamas. Rosie: Finn's hoodie / barefoot
- face extras for all characters: happy eyes, half-lidded eyes, brows, sweat, blush
- part 2: `sets/college` (café + hallway), apartment building corridor + wall vent (`L_Vent` / `B_Vent`), Rosie's `dress` slider (the green dress), extras Kai / Max / Mia, props `Keys`, `Acc_Headphones`, `FryingPan`, `Fries`, shot features (item paths, wear, run, rx keys, rot_keys)

## Soundtrack (2026-12-01)
- `soundtrack/cues.py`: 41 music cues (`soundtrack/music/`), 31 room-sound layers and 120 effect placements from the shared `assets/sound_library/` (94 sounds), all in script time; `final_clock.json` maps them onto the finished cut.
- Re-make / re-mix: `python3 src/tools/sound_gen.py crush_roommate` (only what's missing) → `sound_check.py` → `sound_mix.py crush_roommate --final "<finished.mov>" [--picture <patched.mov>]`. Details: `docs/sound_design.md`.
- Levels: music ~-23 dB under the voice while talking, ~-19 dB in pauses, swells capped ~-9 dB; room sound ~-34 dB; effects ~-24 dB typical. Music never pauses for dialogue.
- Review fixes 2026-12-01 (swapped into the finished cut, 846 frames changed in total, the rest bit-identical):
  - Leo's phone at the ear + Finn with both hands on the gamepad (s029-s036)
  - the phone lying ON the sofa cushion (PHONE_SOFA z 0.512; s027, s028, s030, s033, s035)
  - Rosie up on Finn's chest with straight legs in every wide couch shot (s169, s170, s175, s179, s182, s185; close-ups s172 / s174 / s176 / s178 changed in shots.json but kept as rendered)
  - sound: softer cereal, no game clicks on Leo's shots, no TV bed, the ring stops before the pick-up, Leo's footsteps instead of a tape gun, the sketchbook thud on landing
