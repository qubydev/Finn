# After the user's render: the finished cut

The user renders on Colab in ~4-minute chunks (720p, 12 fps: `shot.py --half-fps --res 1280x720`, held to 24 fps by edit.py), joins them in **iMovie** and exports one **ProRes 422 .mov** (1280x720, 23.976 fps, 24-bit PCM stereo with identical channels, timecode track). Everything after that happens on that file.

## Golden rules
- The finished .mov is **read-only**. Write new files next to it. Ask before overwriting anything of the user's; prefer the Trash to deleting.
- Keep the picture **bit-identical** except the frames you deliberately replace; prove it with `framemd5`.
- The voice must stay untouched: same peak, sync offset 0.

## 1. Fit its clock (once per finished cut)
```bash
python3 src/tools/fit_clock.py <p> "<finished.mov>"       # → projects/<p>/final_clock.json
```
The export runs 0.1% slower than the 24 fps script clock, and every iMovie join trims or adds a few frames. So video time = t + k·t + c, with one c per chunk. The tool cross-correlates the cut's voice with `audio/vo.wav`, splits at the jumps, fits a line per chunk (residuals < 10 ms) and locates each join to about 0.1 s.

crush_roommate result: k = 0.001; c = +0.001, −0.124, −0.081, −0.522 s; joins at 241.4, 482.9 and 721.6 s.

## 2. Review fixes on the finished cut (re-render + frame-exact swap)
1. Find the shots at the user's timestamps. Map video time to script time with the clock (≈ t/1.001 − c), then look the time up in `shots.json`.
2. Grab frames to see the problem: `ffmpeg -ss <t> -i "<finished.mov>" -frames:v 1 x.jpg`.
3. Fix `shots.py` (or the library), run it, and diff `shots.json` before and after to know exactly which shots changed.
4. Check with draft stills: `shot.py ... <shot> --still --draft --at <sec>`.
5. Re-render each changed shot at the cut's quality, **one Blender at a time**, in the background, with a progress file:
   ```bash
   blender -b --factory-startup -P src/tools/shot.py -- <p>/partN <shot> --half-fps --res 1280x720
   ```
   Move the old `renders/<shot>_1280x720/` aside first (`renders/_old_720/`).
   - Include every shot where the change is visible, not just the reported moment. For example, the couch fix also touched four later wide shots, so she didn't jump between shots.
   - Leave out shots where it isn't visible (face close-ups).
6. Swap:
   ```bash
   python3 src/tools/patch_final.py <p>/partN "<finished.mov>" <patched_picture.mov> s027-s036 s169-s170 s175 ...
   ```
   - Contiguous shots form one block (`a-b`).
   - The tool builds each block with `edit.py` (same burned subtitles, same 12 fps holds), finds it in the .mov by matching against the frames it replaces, encodes it to ProRes 422 (BT.709, tv range, the .mov's exact frame rate) and splices by stream copy.
   - It checks that the frame count is the same and that every changed frame is inside a block.
   - **Also check that every block edge sits on a shot cut:** the frame difference into the edge should be large (35–85), with ~0 between its neighbours.
   - Patch from the **original** finished cut each time, with all fix blocks together (not patch-on-patch).
7. Add the sound (`docs/sound_design.md`): `sound_mix.py <p> --final "<finished.mov>" --picture <patched_picture.mov>`.

## 3. Verify and deliver
- **Picture:** `ffmpeg -i out.mov -map 0:v:0 -c copy -f md5 -` equals the patched picture's (or the original's, if no patch).
- **Duration and frames:** `ffprobe ... nb_frames` the same as the original.
- **Audio:** peak equal to the original voice's (`astats`); the sync offset 0 at a few points.
- **Look at the fixed moments** in the final file (grab the frame at the user's timestamp).
- Tell the user exactly where the file is. It's often outside the project folder (Desktop), so give an `open "..."` command.

## Gotchas
- `ffmpeg -ac 1` on identical stereo channels **sums** them (+6 dB) and then everything clips: use `-af "pan=mono|c0=c0"`.
- Converting RGB PNG to ProRes needs `scale=out_color_matrix=bt709:out_range=tv`, or the colours shift (ffmpeg's default matrix is BT.601).
- The edit timeline drifts a few frames from the audio clock (crush_roommate chunk 2: +6 frames), so locate blocks by matching frames; the clock only predicts.
- The session scratchpad can be wiped between turns: keep tools in `src/tools/`, keep paid outputs in the project or library, and keep only throwaway files in the scratchpad.
