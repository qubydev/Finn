# Sound design: music, room sound and effects

How a finished cut gets its soundtrack. Built for crush_roommate on 2026-12-01 after five rejected attempts (`docs/user_preferences.md`, the sound section). The tools are generic: they take a project name.

## Pieces

| What | Where | In git? |
|---|---|---|
| Cue sheet (all timing, prompts, levels) | `projects/<p>/soundtrack/cues.py` | yes |
| Shared effects and room sounds | `assets/sound_library/sfx/<id>.wav` + `sounds.json` (prompt index) | index yes, wavs no (in the backup zip) |
| Bad takes, kept because they cost credits | `assets/sound_library/_rejected/` | no |
| Music, made to each scene's length | `projects/<p>/soundtrack/music/<id>.wav` | no |
| The finished cut's clock | `projects/<p>/final_clock.json` (`fit_clock.py`) | yes |
| Cue helpers | `src/tools/cuekit.py` (`L`, `LE`, `Wd`, `SH`, `NO`, `I`) | yes |
| Tools | `src/tools/sound_gen.py`, `sound_check.py`, `sound_mix.py` | yes |

**ElevenLabs:** `src/tools/eleven.py` has `sound(prompt, out, seconds, influence, loop)` and `music(prompt, out, seconds)`. The key `ELEVEN_LABS_API_KEY` in `.env` needs the **Sound Effects** and **Music** permissions; a 401 "missing the permission sound_generation / music_generation" means the user must enable them in the dashboard (Developers → API Keys). The key can't read the account balance.

## The cue sheet (`soundtrack/cues.py`, copy `projects/_template/soundtrack/cues.py`)
All times are **script time**: write them with `L('line text')`, `LE(...)`, `Wd('line text', 'word')` and `SH('s123', offset)`. Never write raw seconds. The mixer maps script time onto the finished cut.

```python
from cuekit import L, LE, Wd, SH, NO, I
SOUNDS = {'id': ('prompt' + NO, seconds, loop)}            # NEW effects only; reuse library ids first
MUSIC  = [(id, t0, t1, 'prompt' + I, dB, fade_in, fade_out, hard_end)]
BEDS   = [(sound_id, t0, t1, dB[, fade])]                 # room sound; a short fade (0.08) = cut-synced (on one character's shots only)
HITS   = [(sound_id, t, dB, pan[, max_seconds])]          # effects; max_seconds cuts a sound short (a ring stopping at pick-up)
DIPS   = {'m02': [(t0, t1, -8), (t0, t1, 'ease-6')]}      # music dips inside a cue
SOFTEN = {'cereal_eat': 5000}                              # low-pass a harsh sound (Hz)
ROOM_MUSIC = ['m26_party']                                 # music playing in the scene (party speakers): duller, roomier
```
**dB** is relative to the narration (0 = as loud as the voice), measured above 150 Hz, which is what phone and laptop speakers play.

## Writing the cues: how to plan them
1. **Watch the finished cut shot by shot** with the shot list (`shots.json`: set, light, poses, `keys`, `walk`, held props and item `path`s are all there) and the transcript. Make one row per action that makes a sound:
   - eating, sips, pours
   - footsteps only while someone visibly walks (`walk` times)
   - doors, phones (ring, buzz, chime, answer, hang-up)
   - bed and couch creaks, blankets, pillows thrown and landing
   - pages, things dropped (the item `path` landing time)
   - keys, a pan, matches, thunder
2. **A room sound for every place and time:**
   - kitchen morning hum, quiet night room, a cafeteria murmur
   - a party crowd, rain, a parking lot, a city morning, birds in the morning
   - game sounds only on the gamer's own shots
3. **One music cue per situation** (`MUSIC`). Give its prompt the mood, the instruments, the BPM, and how it ends. Leave music out on purpose for comic silences ("There's a moment of silence", the awkward pause after "Babe", the phone ringing before bad news).
4. Time each effect to the **animation**, not the narration: a book lands at its item path's last key (`SH(shot, 4.655)`), not on the word "floor".

**Levels that the user approved (crush_roommate):**

| Cue | dB |
|---|---|
| Opening theme, chases | −15 / −16 |
| Romantic swells, emotional peaks, run, kiss | −16 / −17 |
| Gentle scenes | −19 to −21 |
| Quiet background (dialogue-heavy, flashlight night) | −22 / −23 |
| Room sounds | −25 (party, rain) to −32 (quiet rooms) |
| Effects | −14 (thunder, door bang, the sketchbook reveal hit) to −26 (cloth) |

**Prompt tips:**
- **Effects:** say what, how close and where: "close and clear: …". Always end with `NO`.
- **Room beds:** make them 30 s with `loop=True`.
- **Music:** "Instrumental only" (`I`), the mood, 3–5 instruments, the BPM, the shape ("builds to a soaring climax at the very end", "fades to almost nothing", "ends with a comedic button").
- **Cue length:** the tool generates the scene's length plus the fade-out (minimum 10 s).
- **Hard ends:** set `hard_end=True` for a music cue that must stop dead (before the first dialogue, on an alarm).

## Making it
```bash
python3 src/tools/sound_gen.py <p>            # only what's missing; library ids are reused for free
python3 src/tools/sound_check.py <p>          # flags: VERY QUIET, CLIPPED, mostly silent, wrong length (noise-like is normal for rain / paper)
```
**Bad take?**
1. Move the wav to `assets/sound_library/_rejected/`.
2. Rewrite the prompt ("close and clear: …").
3. Re-run `sound_gen.py <p> --influence 0.65`.
4. If it still fails (ElevenLabs couldn't do a facepalm slap or a quiet sit on a bed), drop that effect: no sound beats a wrong one.

**Changing a library sound** that other videos may use: give it a new id instead of overwriting.

## Mixing
```bash
python3 src/tools/fit_clock.py <p> "<finished.mov>"               # once per finished cut
python3 src/tools/sound_mix.py <p> --final "<finished.mov>" [--picture patched.mov] [--out new.mov] [--dry]
```
What the mixer does (all in `sound_mix.py`):
- The voice is ONE channel of the finished cut (`pan=mono|c0=c0`; summing two identical channels adds 6 dB).
- Speech detection drives ducking: music −6 dB under any speech, room sound −3 dB. **Music never stops for dialogue.**
- Music is levelled by its median, plus `MUSIC_TRIM` +3 dB, high-passed at 40 Hz, and compressed 3:1 above −9 dB so swells don't blast.
- Effects and beds are levelled by their active part above 150 Hz, capped so low hum can't end up loud.
- A soft limiter at −0.5 dBFS catches only rare peaks; the voice is untouched.
- The output is a NEW .mov: the picture stream-copied (or the `--picture` one), 24-bit PCM, the finished cut's metadata and timecode.

**Check after mixing:**
- `--dry` writes `stem_music/room/fx.wav` to `--work` for level checks.
- The final file's picture md5 equals the source's.
- The voice peak equals the original's.
- Sync offset 0 (cross-correlate the voice envelopes).

## History (why it's like this)
1. Hand-synthesized beds were "trash".
2. Constant piano was rejected; happy piano under a sad ending too.
3. All-guitar was rejected.
4. "Barely audible" at −25 to −32 dB.
5. Then the user's outline (opening theme, emotional arc, happy kiss, sad waking, neutral end) and the switch to real generated audio was accepted, with these follow-up fixes:
   - a TV bed read as leftover crowd noise
   - a ringtone played past the pick-up
   - a tape gun sounded like "fzz footsteps"
   - a book thud landed late
