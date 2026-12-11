"""
Generate every sound in cues.py with ElevenLabs (sound effects + music), once. Existing files are kept, so a
rerun only makes what is missing and never pays twice.
  python3 generate.py            (background-friendly; progress in progress.txt)
"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'src', 'tools'))
import eleven, cues

os.makedirs(os.path.join(HERE, 'sfx'), exist_ok=True); os.makedirs(os.path.join(HERE, 'music'), exist_ok=True)
jobs = [('sfx', k, v) for k, v in cues.SOUNDS.items()] + [('music', m[0], m) for m in cues.MUSIC]
todo = [j for j in jobs if not os.path.exists(os.path.join(HERE, j[0], j[1] + '.wav'))]
prog = os.path.join(HERE, 'progress.txt')
def note(i, msg):
    pct = 100.0 * (len(jobs) - len(todo) + i) / len(jobs)
    open(prog, 'w').write('%5.1f%%  %d/%d  %s\n' % (pct, len(jobs) - len(todo) + i, len(jobs), msg)); print(msg, flush=True)
note(0, 'start: %d to make, %d already there' % (len(todo), len(jobs) - len(todo)))
for i, (kind, name, spec) in enumerate(todo):
    out = os.path.join(HERE, kind, name + '.wav'); t = time.time()
    if kind == 'sfx':
        prompt, sec, loop = spec
        eleven.sound(prompt, out, seconds=sec, loop=loop, influence=float(os.environ.get('INFLUENCE', '0.45')))
    else:
        _, t0, t1, prompt, db, fin, fout, hard = spec
        need = (t1 - t0) + (0.5 if hard else fout + 1.0)
        eleven.music(prompt, out, max(10.0, need))
    note(i + 1, '%s/%s done (%.1f s audio, took %.0f s)' % (kind, name, eleven.duration(out), time.time() - t))
note(len(todo), 'ALL DONE')
