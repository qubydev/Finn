# Rules for AI assistants in this workspace

This workspace makes many animated videos with one recurring cast and one visual style. Before doing anything, read **`GUIDE.md`** (pipeline, structure, how to extend) and **`docs/learnings.md`** (known fixes and gotchas).

## The pipeline (follow it)
1. **Script:** you write `projects/<name>/script.md` + `cast.json`, then run `prepare_script.py` (checks quotes).
2. **Voice-over:** ALL voices (narrator + every character) are ElevenLabs, never Fish Audio (retired). You generate it: `voice.py <name>` (`cast.json` `"voiceover": "generated"`, `tts.voices`; narrator `a9ctrj1bOJsjnKNK157G`). Exact word timing comes from the API, no Whisper needed. (Old path, only if the user records audio: `transcribe.py` + `align.py`.)
2a. **Sound effects:** never let the narrator read a sound ("BEEP"): write `[SFX: name]` in the script (assets/sfx/, `make_sfx.py`).
2b. **Script changed later (lines cut / added)?** Copy `audio/timeline.json` aside BEFORE `voice.py`, then `python3 src/tools/retime_shots.py <name>/partN <old timeline copy>`: shots follow the new lines, shots of cut lines are deleted.
3. **Parts:** one part = one chunk of story the user gives, however long. Never split a chunk the user gave into several parts. When the user gives the next chunk, append it to `script.md` after a line `# Part N`, then run `parts.py` (it cuts exactly at those markers). A script with no markers is one single part (the user's full scripts are made as one part).
4. **Each part, in order:**
   - write `partN/shots.py` with times from `C(line)` / `W(line, word)`, never raw seconds
   - check framing with stills (`python src/tools/stills.py <name>/partN`, look at `renders/stills_sheet.jpg`)
   - render the 360p draft (`render_queue.py <name>/partN --draft`) and cut it (`edit.py <name>/partN --draft --out draft`). Drafts render **every other frame** (12 fps look, half the time) and `edit.py` holds each frame twice. Finals always render all 24 fps frames.
   - send the draft and wait for the user's review
   - fix, re-render only the changed shots, re-cut
   - move to the next part only when the user approves
4b. **Render on Colab (the user asks for a "render zip" / "render pack"):** follow `docs/render_pack.md` (or `docs/render_pack_for_agents.md`): `python src/tools/make_render_pack.py <name>/partN --quality draft`, and make sure the repo has the library the shots use (built + pushed).
5. **Hand-off:** `export_part.py <name>/partN` produces render-ready 1080p `.blend` files + `render_final.py`. The **user** renders finals; don't run final renders unless asked.

## Where things go
- Per-video files only in `projects/<name>/`. Start a new one with `cp -R projects/_template projects/<name>`. Never put scripts, audio, renders or videos at the workspace root.
- Reusable things (characters, outfits, sets, props, poses, expressions, look, tools) go in the shared library under `src/`, built with `python build.py`. Never inside a project.
- Reference docs go in `docs/`, retired material in `archive/`.

## Working rules
- Everything is generated. Edit `src/` scripts or a part's `shots.py`, then re-run. Never hand-edit `.blend`, `shots.json`, `timeline.json` or audio.
- Run **one** Blender render at a time (Windows laptop, RTX 3050 4 GB). Run long jobs in the background. Give the user the `python src/tools/watch.py <name>/partN` command, and make any new long-running tool write a progress file with percentages.
- Platform: Windows now (all tools are Python; zsh originals in `archive/mac_shell/`). Use `src/tools/sysutil.py` for Blender's path, low priority and ffmpeg encoders (NVENC + `aac` here, VideoToolbox + `aac_at` on a Mac); never hard-code `blender`, `nice` or encoders. Always pass `encoding='utf-8'` to text `open()`.
- Consistency: same character models, outfit sliders, look (`src/lib/look.py`) and subtitle style (`src/tools/edit.py`) in every video.
- Hair quality matters most: solid locks, nothing sticking straight up.
- Faces are 2D sprites. Expressive faces in every shot matter: pick an `EXPR` per beat and change it within shots (keys), like the reference.
- Every shot needs camera life: an eased `motion` (push / truck / orbit / crane), plus a `punch` on comedic beats.

## Keep the knowledge
- Whenever you fix something, hit a gotcha or learn a user preference, add a dated line to **`docs/learnings.md`** right away.
- After each session, update:
  - the project's `notes.md` (status, parts, fix list)
  - `GUIDE.md` section 5 (library status)
  - `docs/library.md` and `docs/characters.md` for new sets, markers, props and sliders
