# Making a Colab render pack (for AI agents)

> Copied from the GitHub repo (`docs/render_pack_for_agents.md` there) on 2026-11-29, plus the section "In this Mac workspace" at the end.

This document is self-contained. Read it if you made (or are making) a video in this workspace and the user wants it rendered on Google Colab instead of their laptop.

## What it is

Colab rendering is split in two:

- **The GitHub repo** `https://github.com/qubydev/Finn.git` holds only static, reusable things: code, library `.blend` files, faces and fonts. The Colab notebook clones it and runs `%run Finn/colab.py`. That installs Blender and opens a Gradio web app with a public link.
- **The render pack** is one zip holding everything specific to one part of one video. The user uploads it in the Gradio app, picks a quality and clicks Start. The app renders every shot, cuts the video with voice-over and subtitles, and offers the `.mp4` for download.

**Your job is to make the render pack.** You don't touch Colab, and you don't commit project files to the repo.

## Prerequisites (already true if you followed the pipeline)

```
projects/<project>/
  audio/vo.wav            full voice-over (from voice.py)
  audio/timeline.json     word timings
  audio/lines/*.wav       per-line clips
  <partN>/shots.py        the part's shot list (times from C()/W(), never raw seconds)
```

Before you pack, check two things:

- `shots.py` runs without errors.
- Every set, character, prop and pose it uses exists in the shared library under `src/`, and is **pushed to GitHub**. Colab only has what the repo has. If you added or changed anything in `src/` or a library `.blend`, run `./build.sh` (in this Mac workspace; the repo's old Windows port was `python build.py`), then commit and push (the user decides on the push). Otherwise Colab renders with the old library or fails.

## Make the pack

```powershell
python src/tools/make_render_pack.py <project>/<partN> --quality 720p12
```

- `--quality` is one of `720p12` (default: 1280x720, final-quality settings, every other frame = 12 fps look, about 0.4x the 1080p / 24 fps time), `low` (ultra-low 240p preview: 426x240, draft settings), `draft` (360p), `preview` (540p) or `final` (1080p). It is only a default: the user can still pick the quality in the app.
- The output is `projects/<project>/<partN>/render_pack.zip`, about 40 MB for a 4-minute part. It is gitignored. Don't commit it.
- The script re-runs `shots.py` first, so the pack always matches the current shot list.

Give the user the zip's path. They upload it in the Colab app.

## Pack format (if you need to build it another way)

The zip has this layout at its root:

```
render.json            {"project": "<project>", "part": "<partN>", "quality": "720p12|low|draft|preview|final",
                        "shots": [ ...exactly the contents of <partN>/shots.json... ]}
audio/vo.wav
audio/timeline.json
audio/lines/*.wav
```

On Colab, the app extracts `audio/` into `projects/<project>/audio/`. It writes `render.json` to `projects/<project>/<partN>/` and `shots` to `shots.json` there. Then it runs `src/tools/shot.py` per shot and `src/tools/edit.py` to cut.

## The script (`src/tools/make_render_pack.py`)

This file is already in the repo. It is copied here so this document stands alone:

```python
"""
Make a render pack: one zip with everything project-specific a render needs (the repo supplies the library).
  python src/tools/make_render_pack.py <project>/<partN> [--quality 720p12|low|draft|preview|final]
-> projects/<project>/<partN>/render_pack.zip
Contents: render.json {"project", "part", "quality", "shots": [shot specs]}, audio/vo.wav, audio/timeline.json, audio/lines/*.wav
"""
import glob, json, os, subprocess, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sysutil import ROOT, PY

ep = sys.argv[1].replace('\\', '/').strip('/')
quality = sys.argv[sys.argv.index('--quality') + 1] if '--quality' in sys.argv else 'draft'
project, part = ep.split('/')
pd = os.path.join(ROOT, 'projects', project)
subprocess.run([PY, os.path.join(pd, part, 'shots.py')], check=True)
shots = json.load(open(os.path.join(pd, part, 'shots.json'), encoding='utf-8'))
audio = [os.path.join(pd, 'audio', 'vo.wav'), os.path.join(pd, 'audio', 'timeline.json')] + \
        sorted(glob.glob(os.path.join(pd, 'audio', 'lines', '*.wav')))
out = os.path.join(pd, part, 'render_pack.zip')
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('render.json', json.dumps({'project': project, 'part': part, 'quality': quality, 'shots': shots}, indent=1))
    for f in audio:
        z.write(f, os.path.relpath(f, pd).replace(os.sep, '/'))
print('wrote %s (%d shots, %.0f MB)' % (out, len(shots), os.path.getsize(out) / 1e6))
```

If `sysutil` isn't there, set `ROOT` to the workspace folder and `PY` to `sys.executable`.

## Colab side (for reference: the user does this)

Cell 1 (no API keys: rendering needs none):
```python
!rm -rf Finn          # ALWAYS: otherwise git clone skips the old folder and Colab renders with an old library
!git clone https://github.com/qubydev/Finn.git
```
If Colab renders look different from local renders (e.g. Rosie with her old red hair), the runtime still has an old clone: re-run cell 1.

Cell 2:
```python
%run Finn/colab.py
```

Then the user opens the printed `Finn render: https://…` link, uploads `render_pack.zip`, picks the quality (Ultra-low 240p / Draft 360p / Preview 540p / Final 1080p) and, optionally, a **Start / End time** (mm:ss; empty = the whole video). Only the shots overlapping that range are rendered and cut (a rewind effect inside the range also renders the earlier shots it replays). The log is shown live (open by default), printed in the cell, and saved as `projects/<project>/<part>/renders/render_log.txt` (downloadable in the app): range -> shots, each shot's start, Blender output, time per shot, failures with the log tail, the cut, and a summary.

## Checklist

1. `shots.py` runs, and any new library assets are built and pushed.
2. Run `python src/tools/make_render_pack.py <project>/<partN>`.
3. Tell the user the zip's path and size.
4. Don't commit the zip, the audio or API keys. `.env`, `projects/*/audio/` and `render_pack.zip` are gitignored.

## In this Mac workspace (read this too)

Since 2026-11-29 **this folder is the git repo** `qubydev/Finn` (branch `main`, remote `origin`). The user chose this
workspace as the source of truth; the repo's old Windows ports (`build.py`, `render_queue.py`, `stills.py`, `review.py`,
`watch.py`) were removed. Kept for Colab: `colab.py`, `src/tools/colab_app.py`, `src/tools/colab_setup.py`,
`src/tools/make_render_pack.py`, `src/tools/sysutil.py` (ffmpeg encoder per OS: VideoToolbox on the Mac, libx264 on Colab).

**Make the pack:**
```
python3 src/tools/make_render_pack.py crush_roommate/part1 --quality 720p12
```
→ `projects/<project>/<partN>/render_pack.zip` (gitignored). Give the user the path and size.

**Before the user renders:** Colab clones `main`, so everything the shots use (src/, the built `.blend` files, `assets/faces`,
`assets/sketches`, `assets/sfx`) must be committed and pushed. Check with `git status`, then (only when the user asks)
`git add -A && git commit && git push origin main`. Commits are authored as `ms9851 <ms9851@users.noreply.github.com>`
(repo-local git config). The GitHub login is stored in the macOS Keychain after the user enters it once; never type
tokens for the user. Ignored on purpose: `.env`, `.venv/`, `assets/polyhaven/` (Colab downloads it), `references/`,
`projects/*/audio/` (travels in the pack), renders / edits / blends / shots.json / render_pack.zip, `*.bak_*` / `*.cut1` backups.
