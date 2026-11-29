# Notes: crush_roommate

"What If Your Crush Moved Into Your House?" (Finn and Rosie Hart, Finn's one-bedroom apartment + Holloway College).
`script.md` = the user's full script, CUT from 21.8 to 14.8 min on 2026-11-29, then the spicier Mr. Flashlight scene added back (15.9 min) (the user: "remove around 7 min"). 2026-11-29: a cut of the coffee-mug scene was tried and undone by the user ("were good"): keep it. "You hear the front door open." restored before "And then it closes." (lost in the 7-min cut). Only whole
sentences / lines / scenes were removed; kept wording is the user's. Full version: `script.md.bak_full_21min` (+ `cast.json.bak_full_21min`).
Cut: the emoji in class (the Mr. Flashlight scene came back, rewritten so Rosie knowingly teases him), the art-class classmate visit, Jace's college scene (he first appears
at the party), the walk home, the bathroom/wardrobe/pillows montage, "Private art?", the lunchtime montage, party friends/dance line,
truth-or-dare warm-up, and short narration beats. ONE part (the user: "make the full").

## Status
- [x] script + cast.json (168 quotes; speakers N F R L J; SFX lines for the alarm)
- [x] **voice: ElevenLabs only** (`voice.py`; Fish Audio retired, its old clips in `archive/crush_roommate_old_fish_audio/`): narrator `a9ctrj1bOJsjnKNK157G`, Finn = `BisSY1UaEgMipJLxtUuX` (user's choice), Rosie = `CUvmi6RSy4BQr6vnMyEw` (user's choice), Leo = Will `bIHbv24MWmeRgasZH58o`, Jace = Eric `cjVigY5qzO86Huf0OWal`. 15.9 min (954.9 s). After "Okay, let's go back a little." a `[SFX: rewind]` plays: shot s018 is the rewind effect (0:00–0:35 backwards, B&W), s019 fades in. The alarm is a real sound effect (`[SFX: alarm_beep]` ×3), not narration.
- [x] parts: ONE part, part1 = 0–952.2 s (lines 0–376)
- [x] part1 shots: 423 (s001–s423; s018 = rewind effect). 2026-11-29 review fixes (stills checked, not rendered): bowl/spoon/milk/mug grips, Leo-call + 'did not tell me' faces, door path + doorway staging, Rosie on the bed, lying arms, gaming-PC shot, restored "Private stuff? / Art! / Private art? / Normal art!" (s063–s066). Render folders from s063 on are positionally stale (4 shots inserted): re-render before cutting., re-timed with `retime_shots.py`; Mr. Flashlight = 27 shots after the party
- [ ] stills (framing check) → full 360p half-fps draft → user review. **Not started: the user said don't render until asked.**
- [x] Colab render pack: `part1/render_pack.zip` (423 shots, 16:01, 120 MB, default Ultra-low 240p), built 2026-11-29 after all review fixes; library pushed (main afa1d31). The app renders any Start / End time range.
- [ ] hand-off

## Parts
| Part | Time | Lines | Shots | Draft | Approved | Handed off |
|---|---|---|---|---|---|---|
| part1 | 0:00–15:52 | 0–376 | s001–s418 | not rendered | no | no |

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
