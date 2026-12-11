"""
Helpers for a project's sound cue sheet (projects/<p>/soundtrack/cues.py) and the sound tools.

In cues.py:   from cuekit import L, LE, Wd, SH, NO, I
  L(text, k=0)        start of the k-th script line containing `text` (case-insensitive), script seconds
  LE(text, k=0)       end of that line
  Wd(text, word, k=0) start of the first word containing `word` in that line
  SH(shot, off=0)     start of a shot (shots.json of the project's parts) + off
  NO                  ', no music, no voices'   (append to every sound-effect prompt)
  I                   ' Instrumental only, no vocals.'   (append to every music prompt)
All times are SCRIPT time (audio/timeline.json). Tools map them onto a finished cut with final_clock.json.

For tools:   cuekit.load_project(name) -> (project_dir, cues module)
             cuekit.clock(project_dir)  -> F(t): script time -> final-cut time (identity if no final_clock.json)
             cuekit.LIB                  -> assets/sound_library (shared sound effects, reused by every video)
"""
import glob, importlib.util, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LIB = os.path.join(ROOT, 'assets', 'sound_library')
NO = ', no music, no voices'
I = ' Instrumental only, no vocals.'
_P = {'dir': os.environ.get('CUE_PROJECT_DIR')}


def _project():
    if not _P['dir']:
        raise SystemExit('cuekit: no project loaded (tools call cuekit.load_project first)')
    if 'lines' not in _P:
        _P['lines'] = json.load(open(os.path.join(_P['dir'], 'audio', 'timeline.json')))
        shots = {}
        for f in sorted(glob.glob(os.path.join(_P['dir'], 'part*', 'shots.json'))):
            for s in json.load(open(f)):
                shots.setdefault(s['name'], s)          # first part wins if names repeat across parts
        _P['shots'] = shots
    return _P


def _line(s, k=0):
    hits = [l for l in _project()['lines'] if s.lower() in l['text'].lower()]
    if len(hits) <= k:
        raise KeyError('no line #%d containing %r' % (k, s))
    return hits[k]


def L(s, k=0): return _line(s, k)['start']
def LE(s, k=0): return _line(s, k)['end']
def Wd(s, w, k=0):
    for x in _line(s, k)['words']:
        if w.lower() in x[0].lower():
            return x[1]
    raise KeyError((s, w))
def SH(name, off=0.0): return _project()['shots'][name]['t0'] + off


def project_dir(name):
    d = name if os.path.isabs(name) else os.path.join(ROOT, 'projects', name)
    d = os.path.normpath(d)
    if not os.path.isdir(d):
        raise SystemExit('no project folder: ' + d)
    return d


def load_project(name):
    """point the helpers at a project and import its soundtrack/cues.py"""
    d = project_dir(name)
    _P.clear(); _P['dir'] = d; os.environ['CUE_PROJECT_DIR'] = d
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(d, 'soundtrack', 'cues.py')
    spec = importlib.util.spec_from_file_location('cues', path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    for k, v in (('SOUNDS', {}), ('MUSIC', []), ('BEDS', []), ('HITS', []), ('DIPS', {}), ('SOFTEN', {}), ('ROOM_MUSIC', [])):
        if not hasattr(mod, k):
            setattr(mod, k, v)
    return d, mod


def clock(d):
    """script time -> final-cut time. final_clock.json = [[from_script_t, k, c], ...]: video = t + k*t + c"""
    p = os.path.join(d, 'final_clock.json')
    if not os.path.exists(p):
        return lambda t: t
    fits = json.load(open(p))
    def F(t):
        k, c = fits[0][1], fits[0][2]
        for a0, kk, cc in fits:
            if t >= a0:
                k, c = kk, cc
        return t + k * t + c
    return F


def library_index():
    p = os.path.join(LIB, 'sounds.json')
    return json.load(open(p)) if os.path.exists(p) else {}


def save_library_index(idx):
    os.makedirs(LIB, exist_ok=True)
    json.dump(dict(sorted(idx.items())), open(os.path.join(LIB, 'sounds.json'), 'w'), indent=1)


def sound_path(sid):
    return os.path.join(LIB, 'sfx', sid + '.wav')


def music_path(d, mid):
    return os.path.join(d, 'soundtrack', 'music', mid + '.wav')
