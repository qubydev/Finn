# PLAYBOOK: make a new video, start to finish

This is the one document to follow to make another video like **"What If Your CRUSH Moved Into Your HOUSE?"** (`projects/crush_roommate`, 16 min, delivered 2026-12-01) on any new topic. It says what to do, in order, with the exact commands, and points to the deeper docs.

**Read first, in this order:**
1. this file
2. `docs/user_preferences.md`: the user's taste, gathered from every review (what got called "trash" and why)
3. `GUIDE.md`: workspace layout, every tool, how to extend the library
4. `docs/learnings.md`: dated fixes and gotchas (search it when something looks wrong)

Deeper references:
- `docs/library.md`: cast, sets, markers, props, poses
- `docs/characters.md`: rigs, face and outfit sliders
- `docs/sound_design.md`: music and effects
- `docs/final_cut.md`: after the user's render
- `docs/youtube_packaging.md`: title, description, chapters
- `docs/render_pack.md`: Colab

---

## 0. The format (what "the same type of video" means)

| | |
|---|---|
| **Genre** | Animated "What If…" romantic comedy, told to the viewer: "What if your crush moved into your house?" |
| **Length** | About 15–16 min (crush_roommate: 961 s, 2,400 spoken words, 383 lines, 14 scenes) |
| **Voice** | A narrator in **second person, present tense** ("You look at her.") + short dialogue lines in character voices. All voices are ElevenLabs. |
| **Cast** | Recurring: **Finn** (`blonde_boy`, the "you"), **Rosie Hart** (`girl_lead`, the crush), **Leo** (`leo`, the best friend / comic relief). Others as needed: Jace (`jace`, the rival / ex), Mom, Mrs. Hart, extras Kai / Max / Mia. Add new characters to the library, not to a project. |
| **Look** | Flat outlined toon characters with big chibi heads and **2D sprite faces**, in realistic detailed sets; warm cinematic light, depth of field, dust; 2–3-word bold subtitles burned in. |
| **Pace** | A cut every ~2 s (crush_roommate: 423 shots, mean 2.3 s, median 2.0 s). Hard cuts; black fades between scenes. Every narrated action is shown literally. |
| **Sound** | Real generated music per scene + room sound for every place + an effect for nearly every action (`docs/sound_design.md`). |
| **Ending** | A twist (crush_roommate: "it was all a dream"), then a direct question to the viewer for comments. |

### Story recipe (it worked: the reference channel's top video is the same premise, 1.29M views)
1. **Cold open in the middle of the situation** (0:00–0:35): the most surprising image first ("There's a girl standing in your kitchen, wearing your hoodie…"), a funny exchange, then "Okay, let's go back a little." + `[SFX: rewind]` (the footage rewinds in B&W).
2. **Setup** (~1 min): who "you" are (simple life, one hobby that pays off later: Finn draws comics), how the situation starts (Leo's phone call).
3. **Escalating comedy beats**, one per scene, each 30–90 s: sharing one bed, a public misunderstanding ("Babe"), a pillow fight that turns into a moment, a silly late-night question, a fake-dating request, a dress reveal, a party with the rival.
4. **Interrupted moments**: every time they almost kiss, something interrupts (a knock, a phone, the rival walking away). Each interruption is a laugh and raises the tension.
5. **Emotional turn** (~2/3 in): it must end (her apartment is ready); quiet scenes; a hidden truth comes out (the sketchbook full of drawings of her).
6. **Climax**: run after her, confession, reveals that recontextualise earlier jokes ("And the coffee mugs? I can reach them."), the kiss.
7. **Twist + close** (last ~40 s): the alarm; it was a dream; quiet ending; a question to the viewer.

### Writing rules
- Short punchy narrator sentences, lots of one-line paragraphs; jokes land on the last word of a line.
- Dialogue is short, teasing and natural; the crush is confident and playful, "you" is flustered.
- Light innuendo is allowed when the user asks for "spicy", but nothing explicit (the "flashlight" scene).
- Sound cues are never read aloud: write `[SFX: name]` on its own line (`assets/sfx/`, `make_sfx.py`).
- `***` on its own line = scene break (chapters, black fades). Notes for the AI go above the `---` line.
- Continuity: the apartment has one bedroom and no stairs, and the couch is in the living room. Fix such details and tell the user.
- When the user pastes text, keep their wording; only fix continuity and say what you changed.

---

## 1. Start the project
```bash
cp -R projects/_template projects/<name>        # short_snake_name, e.g. crush_snowstorm
```
Write `projects/<name>/script.md` (notes above `---`, story below) and `cast.json`:
- `speakers`: letter → character id, with `N` for the narrator.
- `quotes`: who says each quoted line, in order.
- `voiceover`: `"generated"`.
- `tts.voices`: the ElevenLabs id per letter:

| Who | Voice id |
|---|---|
| Narrator | `a9ctrj1bOJsjnKNK157G` |
| Finn | `BisSY1UaEgMipJLxtUuX` |
| Rosie | `CUvmi6RSy4BQr6vnMyEw` |
| Leo | `bIHbv24MWmeRgasZH58o` (premade "Will") |
| Jace | `cjVigY5qzO86Huf0OWal` (premade "Eric") |

Copy `projects/crush_roommate/cast.json` for the exact shape.
```bash
python3 src/tools/prepare_script.py <name>       # checks the quote count and speakers
```
Show the script to the user and get approval before spending credits.

## 2. Voice
```bash
python3 src/tools/voice.py <name>                # ElevenLabs, exact word times → audio/vo.wav, audio/timeline.json
python3 src/tools/parts.py <name>                # one part per '# Part N' chunk; no markers = ONE part (the user's choice)
```
Clips are cached by text, voice and settings, so re-runs are free. Spot-check: every line should run at 1.2–5.5 words per second.

**Script changed later?** Copy `audio/timeline.json` aside first, run `voice.py`, then `python3 src/tools/retime_shots.py <name>/partN <old copy>`.

## 3. Shots (`projects/<name>/partN/shots.py`)
Copy the structure of `projects/crush_roommate/part1/shots.py`: the helpers at the top, then one `shot(...)` per cut, with a comment holding the line it covers.

**Timing:** tie every cut to the script, never to raw seconds: `C(i)` is the cut before line *i*, `W(i, k)` is just before word *k* of line *i*. Keys inside a shot use `rel(W(i, k), shot_start)`.

**Camera:**
- Auto framing: `dict(on='rosie', frame='MCU', az=20, lens=45, fstop=2.0, focus='rosie', motion=['push', 'orbit_l'])`.
- Or explicit: `pos` / `target`.
- Every shot needs a `motion`, plus `punch=[t, 1.2]` on jokes.

**Characters:** `ch(BASE, pose=..., expr=..., look=..., speaks='R', hold={'R': 'PROP_X'}, keys=[[t, {...}]], walk=[[t0, t1, [x, y, z]]])`.
- Change `expr` within shots on every beat (the `EXPR` table in `src/tools/shot.py`).
- Poses are in `POSES`; per-rig variants are `pose@model`.

**Props:** `items=[{'prop': 'PROP_X', 'pos': [...], 'path': [[t, pos, rot], ...], 'at': t, 'until': t}]`. Raycast the surface height before laying a prop on soft furniture.

**Scene changes:** `fade_out` on the last shot + `fade_in` on the next.

**Sets:** `set='apartment' | 'college' | 'school' | 'house' | 'gym' | 'street' | 'city'`, `light='day' | 'night'`. Markers and cameras are listed in `docs/library.md`.

Before writing a scene, read the matching learnings:
- sitting, lying and getting up (beats, not a plank flip)
- two characters close together (heads ≥ 0.45 m apart)
- held props (per-rig poses, the `attach()` grips)
- doors (enter on the left half; never close a door on someone)
- blankets (`drape`)

```bash
python3 projects/<name>/partN/shots.py           # → shots.json
src/tools/stills.sh <name>/partN                 # one still per shot → renders/stills_sheet.jpg
```
**Check every still before rendering.** Zoom to 2x on hands, arms, heads and held props. Look for anything inside anything else, a camera inside a head or wall, or floating props. A clean plain pose beats a broken contact pose.

## 4. Draft → review → fix (per part)
```bash
src/tools/render_queue.sh <name>/partN --draft    # 360p, every other frame; ONE Blender at a time, in the background
python3 src/tools/edit.py <name>/partN --draft --out draft
```
Give the user `watch -n 2 cat projects/<name>/partN/renders/progress.txt`.

Then:
1. Send `edit/draft.mp4` and wait for the review (the user lists fixes as timestamps).
2. Fix only those shots: `shots.py`, or the library under `src/` (`./build.sh` after library changes).
3. Re-render only the changed shots and re-cut.
4. Log every fix and preference in `docs/learnings.md` the same day.

**Pose a hand that must touch something:** solve it on the rig with `src/tools/solve_pose.py` (see GUIDE section 3). Don't guess the angles.

## 5. Final render (the user does it, on Colab)
The user renders 4-minute chunks on Google Colab at **720p, 12 fps** (the default quality), then joins them in iMovie and exports one **ProRes .mov** (23.976 fps).

You make the render pack: `python3 src/tools/make_render_pack.py <name>/partN --quality draft`, following `docs/render_pack.md`. The library changes must be committed and pushed first, and the user decides on the push.

## 6. After the user's render: finished cut, review fixes, sound (`docs/final_cut.md`)
Never touch the user's finished .mov. Always write a new file next to it.
```bash
python3 src/tools/fit_clock.py <name> "<finished.mov>"          # its clock vs the script clock → final_clock.json
```
**Review fixes on the finished cut:**
1. Fix `shots.py`.
2. Re-render just those shots at the same quality: `blender -b --factory-startup -P src/tools/shot.py -- <name>/partN <shot> --half-fps --res 1280x720`, one at a time.
3. Swap them in frame-exact (everything else stays bit-identical):
```bash
python3 src/tools/patch_final.py <name>/partN "<finished.mov>" /tmp/patched_picture.mov s029-s036 s169 ...
```

## 7. Sound design (`docs/sound_design.md`)
1. Watch the finished cut shot by shot and write `projects/<name>/soundtrack/cues.py`:
   - music per scene/mood
   - room sound for every place
   - an effect for every action
   - **Reuse ids from `assets/sound_library/sounds.json` before inventing new sounds** (free, already checked).
2. Generate, check and mix:
```bash
python3 src/tools/sound_gen.py <name>          # ElevenLabs effects (shared library) + music (this video); never pays twice
python3 src/tools/sound_check.py <name>        # remake anything flagged
python3 src/tools/sound_mix.py <name> --final "<finished.mov>" [--picture /tmp/patched_picture.mov]
```
   → `"<finished> - sound.mov"`: the picture stream-copied, the voice untouched, the new soundtrack under it.

**Verify before telling the user it's done:**
- frame count and duration equal the original
- the picture md5 equals the original's (or only the patched frames changed)
- the voice peak equals the original's
- the sync offset is 0 at four points
- a few effects land on their words or actions

## 8. Packaging (`docs/youtube_packaging.md`)
- **Title:** "What If Your **CRUSH** [twist in CAPS]?"
- **Description:** hook, setup, joke list, the emotional turn, a comment question, subscribe, chapters, credits, hashtags.
- **Chapter times:** `python3 src/tools/chapters.py <name>`.

## 9. Close the session
- Update `projects/<name>/notes.md` (status, parts, fix list).
- Update GUIDE.md section 5 (library status).
- Add to `docs/library.md` / `docs/characters.md` for anything new in the library.
- Add a dated line in `docs/learnings.md` for every fix or preference.
- Commit only when the user asks: author `ms9851 <ms9851@users.noreply.github.com>`, never `.env`.

---

## Costs and timings (M3 Mac, 8 GB)

| Job | Time / cost |
|---|---|
| Voice (ElevenLabs TTS) | 16 min of voice, cached per line (re-runs free) |
| Still per shot | ~20–30 s |
| 360p draft | ~1.3 s per frame at half fps (16 min ≈ 4 h) |
| 720p 12 fps shot (finished-cut quality) | ~2–4 s per frame (14 shots ≈ 12 min) |
| Colab T4 | a ~2 h session fits ~2–4 min of 720p 12 fps |
| Sound effects | 3–6 s each; 95 effects + 31 beds ≈ 15 min |
| Music | 6–15 s per cue; 41 cues ≈ 8 min |
| `sound_mix.py` | ~1 min for 16 min (writes a 6.8 GB .mov) |
| `patch_final.py` | ~5 min (reads the 7 GB .mov twice to prove nothing else changed) |
