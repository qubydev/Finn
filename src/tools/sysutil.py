"""
Cross-platform helpers (Windows + macOS) for the pipeline tools: where Blender is, low-priority subprocesses,
which ffmpeg encoders to use. Import from any tool in src/tools:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)));  from sysutil import blender, run_low, video_codec
Override Blender's location with the BLENDER environment variable if it isn't found.
"""
import glob, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WIN = os.name == 'nt'
MAC = sys.platform == 'darwin'
PY = sys.executable                     # the Python running this tool (for calling other tools)


def blender():
    """path to the Blender executable: $BLENDER, PATH, then the usual install folders (newest version first)"""
    env = os.environ.get('BLENDER')
    if env and os.path.exists(env):
        return env
    found = shutil.which('blender')
    if found:
        return found
    if WIN:
        pats = [os.path.join(os.environ.get(v, ''), 'Blender Foundation', 'Blender *', 'blender.exe')
                for v in ('ProgramFiles', 'ProgramFiles(x86)', 'LOCALAPPDATA')]
        pats.append(os.path.join(os.environ.get('ProgramFiles(x86)', ''), 'Steam', 'steamapps', 'common', 'Blender', 'blender.exe'))
    elif MAC:
        pats = ['/Applications/Blender*.app/Contents/MacOS/Blender']
    else:
        pats = ['/opt/blender*/blender', '/snap/bin/blender']

    def ver(p):
        import re
        m = re.search(r'(\d+)\.(\d+)', p)
        return (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    hits = sorted((h for p in pats for h in glob.glob(p)), key=ver, reverse=True)
    if hits:
        return hits[0]
    raise SystemExit('Blender not found: install it or set the BLENDER environment variable to blender(.exe)')


def low_priority_kwargs():
    """subprocess kwargs that run the child at low CPU priority (keeps the machine usable during renders)"""
    if WIN:
        return {'creationflags': subprocess.BELOW_NORMAL_PRIORITY_CLASS}
    return {'preexec_fn': lambda: os.nice(15)}


def run_low(cmd, log=None, env=None, **kw):
    """run cmd at low priority; stdout+stderr go to the log file if given. Returns the exit code."""
    kw.update(low_priority_kwargs())
    if log:
        with open(log, 'w', encoding='utf-8', errors='replace') as fh:
            return subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT, env=env, **kw).returncode
    return subprocess.run(cmd, env=env, **kw).returncode


def blender_cmd(*args):
    return [blender(), '-b', '--factory-startup'] + list(args)


_codecs = None
def _encoders():
    global _codecs
    if _codecs is None:
        try:
            _codecs = subprocess.run(['ffmpeg', '-hide_banner', '-encoders'], capture_output=True, text=True).stdout
        except OSError:
            raise SystemExit('ffmpeg not found on PATH')
    return _codecs


def _works(enc):
    """True if ffmpeg can actually open this encoder (an NVENC build without an NVIDIA driver fails here)"""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=black:s=256x256:d=0.1', '-c:v', enc,
                        '-f', 'null', '-'], capture_output=True)
    return r.returncode == 0


def video_codec(bitrate):
    """ffmpeg video encoder args: Apple VideoToolbox on macOS, NVIDIA NVENC if it works, else libx264"""
    e = _encoders()
    if MAC and 'h264_videotoolbox' in e:
        return ['-c:v', 'h264_videotoolbox', '-b:v', bitrate]
    if 'h264_nvenc' in e and _works('h264_nvenc'):
        return ['-c:v', 'h264_nvenc', '-preset', 'p5', '-b:v', bitrate]
    return ['-c:v', 'libx264', '-preset', 'medium', '-b:v', bitrate]


def audio_codec(bitrate='192k'):
    """macOS: aac_at (ffmpeg's native aac hangs on the Mac); elsewhere the native aac encoder is fine"""
    if MAC and 'aac_at' in _encoders():
        return ['-c:a', 'aac_at', '-b:a', bitrate]
    return ['-c:a', 'aac', '-b:a', bitrate]


def shot_frames(shot):
    return max(1, round((shot['t1'] - shot['t0']) * 24))
