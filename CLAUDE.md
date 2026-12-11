# Rules for AI assistants in this workspace

This workspace makes many animated "What If…" videos with one recurring cast and one visual style. One video is finished end to end so far: `projects/crush_roommate` ("What If Your CRUSH Became Your ROOMMATE?", 16 min, with a full soundtrack).

**Before doing anything, read, in this order:**
1. **`docs/PLAYBOOK.md`**: how to make a new video start to finish (format, story recipe, every step and command)
2. **`docs/user_preferences.md`**: the user's taste from every review; what was rejected and why
3. **`GUIDE.md`**: workspace layout, all tools, how to extend the library
4. **`docs/learnings.md`**: dated fixes and gotchas (search it when something looks wrong)

## The pipeline (follow it; details in docs/PLAYBOOK.md)
1. **Script:** write `projects/<name>/script.md` + `cast.json` (copy `projects/_template`), then `prepare_script.py` (checks the quotes). Get the user's approval.
2. **Voice-over:** ALL voices are ElevenLabs, never Fish Audio. `voice.py <name>`: narrator `a9ctrj1bOJsjnKNK157G`, ids in `cast.json` `tts.voices`; exact word timing from the API.
   - **2a. Script sound effects:** never let the narrator read a sound ("BEEP"); write `[SFX: name]` (assets/sfx/, `make_sfx.py`).
   - **2b. Script changed later?** Copy `audio/timeline.json` aside BEFORE `voice.py`, then `retime_shots.py <name>/partN <old copy>`.
3. **Parts:** one part = one chunk of story the user gives. Never split a chunk; a full script with no `# Part N` markers is ONE part. `parts.py`.
4. **Each part:**
   - write `partN/shots.py` with times from `C(line)` / `W(line, word)`, never raw seconds
   - check stills (`stills.sh`)
   - 360p draft (`render_queue.sh --draft` + `edit.py --draft --out draft`; drafts render every other frame)
   - send the draft, wait for review, fix only the changed shots
   - move on only when the user approves
5. **Final render:** the user renders on Colab (720p, 12 fps) from a render pack (`make_render_pack.py`, `docs/render_pack.md`; push library changes first, the user decides on the push), joins the chunks in iMovie and exports a ProRes .mov.
6. **The finished cut** (`docs/final_cut.md`):
   - `fit_clock.py <name> "<finished.mov>"`
   - review fixes: re-render only those shots at `--half-fps --res 1280x720`, then `patch_final.py` swaps them in frame-exact
   - never modify the user's .mov
7. **Sound** (`docs/sound_design.md`): write `soundtrack/cues.py` shot by shot, reusing `assets/sound_library` ids, then `sound_gen.py` → `sound_check.py` → `sound_mix.py`. Real ElevenLabs audio only; music never pauses for dialogue.
8. **Packaging** (`docs/youtube_packaging.md`): title in the "What If Your CRUSH … CAPS?" formula, description template, `chapters.py`.

## Where things go
- **Per-video files only in `projects/<name>/`:**
  - `script.md`, `cast.json`, `audio/`, `partN/`
  - `soundtrack/cues.py` + `music/`
  - `final_clock.json`
  - `video_parts/` (finished videos)
  - `_old/` (backups)
- **Reusable things in the shared library:**
  - characters, outfits, sets, props, poses, expressions, look and tools under `src/` (built with `./build.sh`)
  - shared sound effects in `assets/sound_library/`
  - never inside a project
- Reference docs go in `docs/`, retired material in `archive/`. Nothing at the workspace root.

## Working rules
- Everything is generated. Edit `src/` scripts, a part's `shots.py` or a project's `cues.py`, then re-run. Never hand-edit `.blend`, `shots.json`, `timeline.json` or audio.
- Run **one** Blender render at a time (M3, 8 GB). Run long jobs in the background. Give the user a `watch -n 2 cat …/progress.txt` command, and make every new long-running tool write a progress file with percentages.
- ffmpeg here: `h264_videotoolbox` + `aac_at` (the native `aac` encoder hangs); for a mono voice from stereo use `-af "pan=mono|c0=c0"`, never `-ac 1`.
- Consistency: same character models, outfit sliders, look (`src/lib/look.py`) and subtitle style (`src/tools/edit.py`) in every video.
- Hair quality matters most: solid locks, nothing sticking straight up.
- Faces are 2D sprites. Expressive faces in every shot: pick an `EXPR` per beat and change it within shots (keys). No heart eyes, no crying where annoyance fits.
- Every shot needs camera life: an eased `motion` (push / truck / orbit / crane), plus a `punch` on comedic beats.
- Hands that touch things: solve the pose on the rig (`solve_pose.py`); props sit on measured surfaces (raycast), never floating.
- Never overwrite or delete the user's files; write new files next to theirs and use the Trash. Commit or push only when asked. `.env` keys are private.
- The scratchpad can be wiped between turns: tools go in `src/tools/`, paid outputs (audio) in the project or library.

## Keep the knowledge
- Whenever you fix something, hit a gotcha or learn a user preference, add a dated line to **`docs/learnings.md`** right away. Add preferences to **`docs/user_preferences.md`** too.
- After each session, update:
  - the project's `notes.md` (status, parts, fix list)
  - `GUIDE.md` section 5 (library status)
  - `docs/library.md` and `docs/characters.md` for new sets, markers, props, poses and sliders
  - `docs/PLAYBOOK.md` if the process itself changed
