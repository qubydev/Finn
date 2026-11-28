# Notes: crush_roommate

"What If Your Crush Moved Into Your House?" (Finn and Rosie Hart in Finn's one-bedroom apartment, `sets/apartment`).
`script.md` holds part 1 of the story: 114 lines, about 4.6 min.

## Status
- [x] script + cast.json
- [x] **voice: ElevenLabs** (`voice.py`): narrator `a9ctrj1bOJsjnKNK157G`, Finn = Liam `TX3LPaxmHKxFdv7VOQHJ`, Rosie = Jessica `cgSgspJ2msm6clMCkdW9`, Leo = Will `bIHbv24MWmeRgasZH58o`. 5.2 min. (Older Fish / user-recording files in audio/ are unused now.)
- [x] parts: part1 0–223.8 s (lines 0–81, ends "two hours wide awake"), part2 223.8–310 s (lines 82–113)
- [~] part1: 110 shots written (s001–s110); stills → 360p draft → user review
  - 2026-11-28: workspace moved to Windows; `shots.json` regenerated, test stills s001 / s005 / s013 render correctly (renders/stills/). No draft renders exist on this machine yet.
- [ ] part2 shots
- [ ] hand-off

## Parts
| Part | Time | Lines | Shots | Draft | Approved | Handed off |
|---|---|---|---|---|---|---|
| part1 | 0:00–3:44 | 0–81 | s001–s110 | in progress | no | no |
| part2 | 3:44–5:10 | 82–113 | — | — | no | no |

part1 scenes: opening kitchen (s001–s017) · "You're Finn" montage (s018–s025) · last night, Leo's call (s026–s041, Leo shown in tight bokeh shots, set = bedroom corner at night) · the counter + "Would you have said no?" + Leo's text (s042–s057) · bedroom rush + sketchbook + the bed talk (s058–s094) · night in bed (s095–s110).

## Review fix lists
### part1
Round 1 (all done, re-drafted as `part1/edit/opening_draft_v2.mp4`):
1. Rosie's hair → blonde ✔ (honey blonde, pink clip)
2. Finn was hoodie-shaped but recoloured → real t-shirt geometry ✔
3. Expressions were "dots and a line" → 2D sprite faces in the reference style ✔
4. Camera movement like the reference → eased motion presets, punch zooms, rack focus ✔
5. Narration text for the user's TTS → `narration_tts.txt` ✔ (dialogue via Fish)

## Library additions this video needed
- `sets/apartment` (new, reference quality)
- Finn: sleep tee / duck print / pyjamas. Rosie: Finn's hoodie / barefoot
- face extras for all characters: happy eyes, half-lidded eyes, brows, sweat, blush
