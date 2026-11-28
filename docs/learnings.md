# Learnings (append-only knowledge base)

Every fix, gotcha or user preference discovered while working goes here, so it is never re-learned. **AI assistants: read this before working, and add an entry whenever you learn or fix something.** Add new entries at the top of the matching section, each starting with the date.

Format: `- YYYY-MM-DD: what happened → what to do instead (where it's handled)`

## User preferences and review feedback
- 2026-11-28: The user switched all TTS to **ElevenLabs** (key `ELEVEN_LABS_API_KEY` in `.env`), narrator voice `a9ctrj1bOJsjnKNK157G`; the AI makes the whole voice track itself (`voice.py`). Character voices are premade ElevenLabs voices (Finn = Liam, Rosie = Jessica, Leo = Will) until the user picks others.
- 2026-11-28: "why half body inside furniture": sitting characters must sit **on** the seat with legs forward; always check sit / lie shots in stills before drafting.
- 2026-11-28: Reference pacing measured: median shot 1.4 s, mean 1.6 s, hard cuts only (no transitions). Each narrated action gets a literal insert (the knee, the money, the screwdriver), singles cut on every speaker change, slow drift or push inside every shot.
- 2026-11-28 (review 1): The 3D dot-and-line faces were rejected ("so bad… just some dots and a line") → 2D drawn sprite faces copied from the reference's visual language (lid strokes, highlights, ^^ / >< / o o eyes, open mouths with tongue / teeth, wavy mouths, hatch blush, dread lines, sweat drops, nose stroke). Change expressions within shots.
- 2026-11-28 (review 1): Finn looked "hoodie-shaped with no hoodie colour" when the hoodie material was recoloured as a tee → an outfit change needs **its own geometry** (slim tee torso, short sleeves, bare arms), not just a recolour.
- 2026-11-28 (review 1): Rosie's hair should be **blonde** (honey blonde). Her gold clip disappeared against blonde hair, so it's pink now.
- 2026-11-28 (review 1): Camera needs life like the reference: slow eased dolly / truck with parallax, push-ins, slight orbits, crane, and punch zooms on jokes; no jitter. The default `motion` is chosen per framing.
- 2026-11-28 (review 1): The user records the **narration only** in their own TTS; dialogue uses Fish Audio voices. Give them `narration_tts.txt` first.
- 2026-11-28: The user makes the voice-over themselves from the script. The AI handles transcribing, aligning, cutting into parts, shots and 360p drafts. The user does the final 1080p render (`export_part.py`).
- 2026-11-28: Each part is about 4 min, cut at natural places, and gets a 360p draft for review before moving on.
- 2026-11-28: Reference style is `references/`:
  - flat outlined toon characters with expressive drawn faces (^^ eyes, sweat drops, blush, half-lidded eyes)
  - realistic detailed sets
  - warm cinematic light, depth of field, dust
  - a cut every 1.5–3 s; mostly medium close-ups and over-the-shoulder shots
  - 2–3-word bold subtitles
- 2026-11-28: The first apartment renders were called "lifeless". The fix was realistic textured sets (Poly Haven), AgX + bloom + haze + vignette, and depth of field. Flat sets with emission materials look dead.
- 2026-11-28: Hair matters most: solid locks, no upward antenna tufts. Jace's first quiff was called "weird"; the fix was downward and sideways locks with buried roots.
- 2026-11-28: The user wants live per-frame percentage progress plus a command to watch it (`watch -n 2 cat …/renders/progress.txt`).

## Machine / tools (now Windows 11, RTX 3050 Laptop 4 GB, Blender 5.3; earlier M3 Mac)
- 2026-11-29: First Colab run was on a CPU-only runtime: nvidia-smi empty, Blender fell back to llvmpipe (163 s for a 320x180 test). colab_setup.py now stops at step 1 when there is no GPU.
- 2026-11-29: The gradio share link failed on Colab ("login to server failed: session shutdown") → launch like working Colab notebooks do: in the notebook kernel (`%run Finn/colab.py`) with `share=True, debug=True, ssr_mode=False` (Gradio 5 SSR starts an extra Node server). The share server still refused ("session shutdown"), and the Colab proxy link opens a blank page (browser security) → colab.py falls back to a Cloudflare quick tunnel (cloudflared, no account) and prints the trycloudflare.com link. The GPU render test is removed (first EEVEE render on the T4 took 120 s, mostly shader compilation); step 1 still stops on no GPU.
- 2026-11-29: trycloudflare quick tunnels buffer Gradio's streamed (SSE) updates until the event ends (measured: 6 ticks 1 s apart all arrived at 6.5 s; not fixed by HTTP/2, no compression, or an exact text/event-stream header) → the app runs renders in a background thread and the page polls every 2 s with gr.Timer + queue=False events (plain requests). Verified live through a tunnel. Log lines also print to the Colab cell.
- 2026-11-29: Gradio share links failed because the share server's TLS certificate expired (x509 "certificate has expired", 2026-11-28 09:01 UTC); not our bug, the Cloudflare fallback covers it. Through Cloudflare, uploads reach the app only once fully received, so gradio's get_upload_progress times out (3 s) and logs a traceback; harmless, filtered in colab.py.
- 2026-11-29: `%run` reuses the notebook kernel, so re-running colab.py after a re-clone silently kept the OLD colab_app module (sys.modules), old gradio servers and old tunnels → colab.py now drops those modules, calls gr.close_all() and kills old cloudflared before launching. The full flow (upload 38 MB pack → Start → live progress → video) was verified through a trycloudflare tunnel with the real colab.py.
- 2026-11-29: Colab rendered with every Poly Haven texture missing: colab.py skipped setup because Blender was installed, but `rm -rf Finn` had deleted assets/polyhaven (fetched inside the clone) → colab.py re-fetches when assets/polyhaven/textures is missing, and the app refuses to render without it. The new live logs showed it at once.
- 2026-11-29: User priority #1 for the render app: visible logging at all times. colab_app tails every running shot's Blender log into the Colab cell + page Log (saved frames as "frame 0003 saved", 15 s heartbeat), runs Blender via `stdbuf -oL` + PYTHONUNBUFFERED on Linux so lines arrive immediately. First shots on a fresh T4 take minutes (EEVEE shader compilation), which looked like a hang without logs.
- 2026-11-29: User rule for Colab: the repo holds only static, reusable things (code, library .blends); everything project-specific (shots, voice track) goes in the uploaded render pack (`make_render_pack.py`). Project audio is untracked from git. Keep Colab instructions as plain cells in chat, no .ipynb, no comments, no Google Drive.
- 2026-11-28: The user rejected a pack-a-zip-and-upload Colab flow ("nothing retains in colab") → the workspace is a GitHub repo (qubydev/Finn); Colab clones it, `colab_setup.py` installs everything, `colab_app.py` renders from the clone with Drive for persistence. Built library .blend files are committed so a clone renders without rebuilding (apartment.blend is 90 MB, near GitHub's 100 MB file limit). Colab itself (Linux, T4, EEVEE via headless EGL) is untested.
- 2026-11-28: edit.py `--preview` looked for `renders/<shot>` and `_draft` frames before `_preview` ones, so a preview cut could use old draft frames → the quality's own folder is checked first now.
- 2026-11-28: **Moved to Windows.** The zsh scripts (`build.sh`, `stills.sh`, `render_queue.sh`, `review.sh`, the generated `render_final.sh`) are now Python (`build.py`, `stills.py`, `render_queue.py`, `review.py`, `render_final.py`); originals in `archive/mac_shell/`. `src/tools/sysutil.py` finds Blender (PATH → `BLENDER` env → Program Files, newest version), runs children at BELOW_NORMAL priority (`nice` on Mac) and picks encoders. `watch.py` replaces `watch -n 2 cat`.
- 2026-11-28: Windows Python opens text files as cp1252 by default → every text `open()` in src/ and shots.py now passes `encoding='utf-8'`. Blender's own Python already runs in UTF-8 mode on Windows.
- 2026-11-28: On Windows, edit.py uses `h264_nvenc` (tested working on the RTX 3050) + native `aac`; falls back to libx264 if NVENC can't open. The Mac-only `aac_at` / `videotoolbox` are kept for macOS.
- 2026-11-28: With `.venv` activated, `python` is the venv, which lacked Pillow → edit.py failed (No module named PIL). The venv now has pillow too, so every tool runs with or without it active.
- 2026-11-28: The Mac `.venv` doesn't run on Windows (bin/ vs Scripts/) → rebuilt with `python -m venv .venv` + faster-whisper; run tools as `.venv/Scripts/python`. `small.en` is cached in `~/.cache/huggingface`.
- 2026-11-28: Windows draft speed (RTX 3050): about 10 s load per shot + 0.35 s per rendered frame (s002: 12 frames in 14 s, s004: 44 frames in 25 s), about 4x faster per frame than the M3. Part1 (110 shots, 2712 draft frames) estimate: about 35-50 min.
- 2026-11-28: The Mac-built `.blend` files work on Windows as-is: textures and face sprites use relative paths (`//..\..ssets\…`), 0 missing images. A still of part1 s001 took about 50 s (load + render).
- 2026-11-28: Sharing the workspace: zip only sources (`src/ docs/ projects/` scripts + `audio/tts/` cache, `assets/faces`, `assets/fonts`). Leave out `.env` (keys), `.venv`, `assets/polyhaven`, the built `characters/ sets/ props/`, `references/`, renders and edits: 27 MB instead of 2.6 GB. New-device steps are in GUIDE.md, "Setting up on a new device".
- 2026-11-28: **Drafts render every other frame** (user's choice): `--draft` sets `frame_step = 2` (files 0001, 0003, …), and edit.py holds each frame twice, so the draft plays at full length with a 12 fps look. This halves draft render time. Finals (`--save` / export) are always all 24 fps frames.
- 2026-11-28: A full-part draft took about 2 h (1.3 s/frame) mostly from fixed per-frame costs (shadows, compositor, rigs, textures) plus about 15–20 s of set and character loading per shot; 360p barely helps. With 5.4 GB of swap in use (Blender GUI, VS Code and Chrome open) one shot ran 4× slower → ask the user to close the Blender GUI and other heavy apps during renders.
- 2026-11-28: The ElevenLabs key has no `voices_read` permission (can't list voices or read the subscription) but TTS works → put voice ids in cast.json; premade ids work. `/with-timestamps` returns character times → word times without Whisper (`eleven.py`).
- 2026-11-28: ffmpeg 8 removed `-vsync` → use `-fps_mode vfr` (scene-cut detection on the reference).
- 2026-11-28: A `&` inside a `run_in_background` command detaches the job, so the "done" notice comes at once → don't add `&`.
- 2026-11-28: Narration-only Whisper alignment got 98% of words. Names come out phonetically ("Rosie Hart" → "rosy heart"), so the difflib alignment absorbs them and the script spelling is kept.
- 2026-11-28: Running several Blender renders at once makes the Mac lag and isn't faster → run **one** at a time with `nice` (`render_queue.sh`).
- 2026-11-28: ffmpeg's native `aac` encoder hangs forever here (a 48-byte mp4) → use `-c:a aac_at` and `-c:v h264_videotoolbox` (`edit.py`).
- 2026-11-28: This ffmpeg has no `drawtext`, `subtitles` or `ass` filters → burn subtitles with PIL onto frames (`edit.py`).
- 2026-11-28: faster-whisper's own audio loading breaks with new PyAV (`metadata_errors` TypeError) → decode with ffmpeg to float32 16 kHz and pass the array (`transcribe.py`).
- 2026-11-28: Whisper `small.en` transcribes 4.6 min in about 55 s on CPU int8. Alignment to the script by difflib matched 99% of words, with line starts about 0.08 s off on average.
- 2026-11-28: The Fish Audio account has 0 API credit → the paid models return 402; `s2.1-pro-free` works (only for placeholder voices).

## Rendering / look
- 2026-11-28: Render cost at 1080p is mostly shadows → 16 samples, ray tracing at half resolution, `shadow_resolution_scale` 0.5 and 1 shadow ray take about 3 s per frame with no visible loss. Draft (640×360, 6 samples) takes about 1.3 s per frame.
- 2026-11-28: An EEVEE **world volume** (even density 0.001) turned the whole scene black → do atmospheric haze in the compositor from the mist pass (`look.py`).
- 2026-11-28: Toon characters use emission, so they ignore scene light → `relight_toon()` multiplies by the light colour and a softened intensity. `LIGHT_REF` 1.0 with clamp minimum 0.45 keeps faces bright; higher values made faces grey.
- 2026-11-28: Faces still read grey or dim in interiors → shot.py adds a soft, shadowless area "CamKey" light that rides with the camera.
- 2026-11-28: The `M_white` palette key is flat (emissive) in core.py because it's used for eyes → sets override it with a lit material, or doors and beds glow.
- 2026-11-28: Set cameras were made in room-local coordinates but placed in world space, so every camera showed the kitchen → parent cameras to their room group (`cam(..., parent=room)`).
- 2026-11-28: Closed interiors: walls must cast shadows (`WALL_SHADOW = True`), and the sun must point in through the windows. Check the sign of the sun direction: `rot=(-62, 0, -20)` goes from +Y toward −Y.
- 2026-11-28: An HDRI world floods interiors with light → Light Path "Is Camera Ray" mix: the background is visible at full strength while its lighting strength is about 0.18.

## Shots / animation
- 2026-11-29: Quick tests: `render_queue.py <p>/partN --draft --res 256x144 --seconds 10` renders a tiny clip into `<shot>_draft_256x144` folders (never overwrites the 360p draft) and prints the `edit.py ... --res 256x144` command to cut it. Subtitles scale with the height, so they are tiny at 144p.
- 2026-11-28: Singles in two-character scenes often had the other character's head filling the frame → auto_frame now casts rays from the camera across the frame (centre, sides, top) and swings `az` by ±15…80° until no other character is in front. A single centre ray from the subject wasn't enough: it hits the subject's own hair first, and blockers sit off-centre.
- 2026-11-28: Over-the-shoulder (`over=`) pushed further back went behind walls (the wall clamp is skipped for over shots) → keep the original distance; prefer an angled single (`az` ±30–40) when the near head is too big.
- 2026-11-28: Rigify leg FK on these rigs: **+X on `thigh_fk` swings the leg backward** → `LEG_X = -1` in shot.py. With the wrong sign, sitting characters sank into the furniture.
- 2026-11-28: Sitting: `legs='sit'` (or `sit_swing` / `sit_wide` / `sit_cross`), `pos` = the seat surface; shot.py lowers the root by the hip height (also before auto-framing). `sit_swing` must have its own thigh pose (it had none, so the legs went into the counter).
- 2026-11-28: Set objects held as drinks (`K_FinnMug`) came out sideways → attach() keeps anything named Mug / Cup / Glass upright.
- 2026-11-28: New shot features: `walk` [[t0, t1, [x,y,z]]] (+ `walk_turn`), keys `pos` / `rz` / `legs`, `hide` / `show_at`, camera `roll` (dutch), `follow` / `follow_track`, items `buzz` (phone vibrating). Props: `Phone_Call` (Leo calling), `Phone_Text`, `Gamepad`, `Pillow`.
- 2026-11-28: Small props between camera and subject aren't caught by the wall ray cast (a cereal box filled a frame) → check stills, move the camera or `hide` the prop.
- 2026-11-28: Shot times in raw seconds broke as soon as the audio changed (a new narration shifted everything by ~1.5 s) → shots.py uses `C(line)` / `W(line, word)` from `audio/timeline.json`.
- 2026-11-28: The sprite-cell drivers use `floor()` in a simple driver expression; this works headless without auto-run Python.
- 2026-11-28: Hand-placed close-up cameras were too tight, and some were inside walls → auto framing (`on`/`frame`/`az`) with spans CU 0.70, MCU 0.95 and MS 1.30 m. A ray cast pulls the camera in front of walls and widens the lens.
- 2026-11-28: A close-up of A while A faces B puts the camera behind B's head → use `az` of about 30–40°, or `over='B'` for over-the-shoulder.
- 2026-11-28: Lying in bed is `rx=-90` with `rz=0`, so the head points to +Y (the headboard). With `rz=180` the character was off the bed.
- 2026-11-28: Characters standing on a counter or bench was wrong → a sit pose is needed (still missing). For now, avoid seat-height markers for standing characters.
- 2026-11-28: Lip-sync at 12 mouth poses per second with constant interpolation looks hand-drawn, like the reference.

## Library building
- 2026-11-28: Poly Haven model packs can contain several variants side by side (bananas, plants, tea_set, trash cans) → `ph(..., pick='name')` or scale; check `preview_sheet.jpg`.
- 2026-11-28: Some Poly Haven textures carry their own colour (waffle cotton came out yellow, velvet red) → use `plain_mat` for specific fabric colours.
- 2026-11-28: The industrial pendant lamp model is 1.36 m tall including the cord → scale 0.6 and hang it from about H − 0.82.
