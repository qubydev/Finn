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
- Every set, character, prop and pose it uses exists in the shared library under `src/`, and is **pushed to GitHub**. Colab only has what the repo has. If you added or changed anything in `src/` or a library `.blend`, run `python build.py`, then commit and push (the user decides on the push). Otherwise Colab renders with the old library or fails.

## Make the pack

```powershell
python src/tools/make_render_pack.py <project>/<partN> --quality draft
```

- `--quality` is one of `draft`, `preview` or `final`. It is only a default: the user can still pick the quality in the app.
- The output is `projects/<project>/<partN>/render_pack.zip`, about 40 MB for a 4-minute part. It is gitignored. Don't commit it.
- The script re-runs `shots.py` first, so the pack always matches the current shot list.

Give the user the zip's path. They upload it in the Colab app.

## Pack format (if you need to build it another way)

The zip has this layout at its root:

```
render.json            {"project": "<project>", "part": "<partN>", "quality": "draft|preview|final",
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
  python src/tools/make_render_pack.py <project>/<partN> [--quality draft|preview|final]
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

Cell 1:
```python
import os
os.environ['ELEVENLABS_API_KEY'] = '...'
# !rm -rf Finn
!git clone https://github.com/qubydev/Finn.git
```

Cell 2:
```python
%run Finn/colab.py
```

Then the user opens the printed `Finn render: https://…` link, uploads `render_pack.zip`, picks the quality (Draft 360p / Preview 540p / Final 1080p) and clicks Start. Logs stream live in the app and in the cell. When it finishes, the video can be downloaded from the app.

## Checklist

1. `shots.py` runs, and any new library assets are built and pushed.
2. Run `python src/tools/make_render_pack.py <project>/<partN>`.
3. Tell the user the zip's path and size.
4. Don't commit the zip, the audio or API keys. `.env`, `projects/*/audio/` and `render_pack.zip` are gitignored.

## In this Mac workspace (read this too)

This folder is **not** a git clone of `qubydev/Finn`. It's the original workspace; the repo was made from a share zip and has
since had its own changes (Windows / Colab ports: `sysutil.py`, `render_queue.py`, `stills.py`, `colab_app.py`, UTF-8 file
handling, `--res`, …). Only the two files the pack needs were taken from the repo: `src/tools/make_render_pack.py` and
`src/tools/sysutil.py`. Don't pull or merge the whole repo here (the user's choice).

**Make the pack** (one part = the whole story for crush_roommate):
```
python3 src/tools/make_render_pack.py crush_roommate/part1 --quality draft
```
→ `projects/crush_roommate/part1/render_pack.zip` (418 shots, 15.9 min: about 120 MB). Give the user the path and size.

**Before the user renders on Colab, the repo must have this workspace's library.** Colab renders with the repo's `src/`
and library `.blend` files, not with the pack. Anything added or changed here since the repo was last updated must be
pushed first, or Colab renders an old library / fails. Check what differs:

1. Shallow-clone the repo into the scratchpad (never into this workspace): `git clone --depth 1 https://github.com/qubydev/Finn.git`.
2. For every file in `src/`, `docs/`, `GUIDE.md`, `CLAUDE.md` that differs from the clone: if the repo changed it too,
   do a 3-way merge (`git merge-file -p <local> <base> <repo>`; base = the last version both sides shared, e.g. the
   previous update bundle or the share zip `../finn_workspace.zip`), keeping the repo's portability changes (UTF-8 `open`,
   `--res`, `sysutil`) and this workspace's features. New files are copied as they are.
3. Add the built library files that changed (`characters/*/*.blend`, `sets/*/*.blend`, `props/props.blend`) and the
   assets they read by relative path (`assets/sketches/`, `assets/sfx/`, `assets/faces/`). Poly Haven files are NOT pushed
   (Colab downloads them).
4. Prove it works without rendering: build a test root (clone's `src/` + merged files, symlinks to the library) and run
   `shot.py -- <project>/<part> <shot> --save` for shots that use the new features (it builds the scene, renders nothing).
5. Zip it with repo-relative paths as `../finn_repo_update.zip` and tell the user to unzip it into their repo clone,
   commit and push (the user decides on the push). Delete the clone afterwards.

The last update bundle (2026-11-29) is `../finn_repo_update.zip`; its file list is in `docs/repo_update_2026-11-29.txt`.
