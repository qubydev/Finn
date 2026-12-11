"""
Generate the sounds a project's cue sheet needs, with ElevenLabs, once.
  python3 src/tools/sound_gen.py <project> [--influence 0.45]
- Sound effects and room sounds go to the SHARED library assets/sound_library/sfx/<id>.wav (+ sounds.json, the prompt
  index). An id that is already in the library is reused, never paid for twice: browse sounds.json before inventing a
  new sound. To change a library sound, use a new id (or move the old wav to assets/sound_library/_rejected/).
- Music cues are per video: projects/<p>/soundtrack/music/<id>.wav, generated to the scene's length.
Needs ELEVEN_LABS_API_KEY in .env with the Sound Effects + Music permissions. Progress: projects/<p>/soundtrack/progress.txt
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cuekit, eleven

args = [a for a in sys.argv[1:] if not a.startswith('--')]
if not args:
    raise SystemExit(__doc__)
INF = float(sys.argv[sys.argv.index('--influence') + 1]) if '--influence' in sys.argv else 0.45
d, cues = cuekit.load_project(args[0])
idx = cuekit.library_index()
os.makedirs(os.path.join(cuekit.LIB, 'sfx'), exist_ok=True); os.makedirs(os.path.join(d, 'soundtrack', 'music'), exist_ok=True)

used = [b[0] for b in cues.BEDS] + [h[0] for h in cues.HITS]
jobs = []
for sid in dict.fromkeys(used):
    have = os.path.exists(cuekit.sound_path(sid))
    spec = cues.SOUNDS.get(sid) or (idx[sid]['prompt'], idx[sid]['seconds'], idx[sid]['loop']) if (sid in cues.SOUNDS or sid in idx) else None
    if spec is None and not have:
        raise SystemExit('sound %r is used but has no prompt in cues.SOUNDS and is not in the library' % sid)
    if have and sid in cues.SOUNDS and sid in idx and idx[sid]['prompt'] != cues.SOUNDS[sid][0]:
        print('note: library already has %r (made from a different prompt); reusing it. Use a new id for a new sound.' % sid)
    if not have:
        jobs.append(('sfx', sid, spec))
for m in cues.MUSIC:
    if not os.path.exists(cuekit.music_path(d, m[0])):
        jobs.append(('music', m[0], m))

prog = os.path.join(d, 'soundtrack', 'progress.txt')
def note(i, msg):
    open(prog, 'w').write('%5.1f%%  %d/%d  %s\n' % (100.0 * i / max(1, len(jobs)), i, len(jobs), msg)); print(msg, flush=True)
note(0, 'start: %d to make (%d library sounds and %d music cues already there)' % (
    len(jobs), len(set(used)) - sum(1 for j in jobs if j[0] == 'sfx'), len(cues.MUSIC) - sum(1 for j in jobs if j[0] == 'music')))
for i, (kind, name, spec) in enumerate(jobs):
    t = time.time()
    if kind == 'sfx':
        prompt, sec, loop = spec
        out = cuekit.sound_path(name)
        eleven.sound(prompt, out, seconds=sec, loop=loop, influence=INF)
        idx[name] = {'prompt': prompt, 'seconds': sec, 'loop': bool(loop), 'first_used_in': os.path.basename(d)}
        cuekit.save_library_index(idx)
    else:
        _, t0, t1, prompt, db, fin, fout, hard = spec
        out = cuekit.music_path(d, name)
        eleven.music(prompt, out, max(10.0, (t1 - t0) + (0.5 if hard else fout + 1.0)))
    note(i + 1, '%s/%s done (%.1f s audio, took %.0f s)' % (kind, name, eleven.duration(out), time.time() - t))
for sid in cues.SOUNDS:                       # keep the index complete for sounds made before the library existed
    if sid not in idx and os.path.exists(cuekit.sound_path(sid)):
        p, s, l = cues.SOUNDS[sid]; idx[sid] = {'prompt': p, 'seconds': s, 'loop': bool(l), 'first_used_in': os.path.basename(d)}
cuekit.save_library_index(idx)
note(len(jobs), 'ALL DONE. Next: python3 src/tools/sound_check.py %s' % os.path.basename(d))
