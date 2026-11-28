"""
OPTIONAL placeholder voice-over with Fish Audio. The normal pipeline is: the USER makes the voice-over and
drops it in audio/ as voiceover.*, then transcribe.py + align.py. Use this only for quick temp voices.

Voice-over for a project with Fish Audio (key in video1/.env as FISH_AUDIO_API_KEY).
  python src/tools/tts.py episode1
Reads   episode1/script_part1.md  (everything after the first '---')
        episode1/voices.json      {"N": voice_id, "F": ..., "R": ..., "L": ...} + "quotes": [speaker per quote, in order]
Writes  episode1/audio/lines/NNN_<spk>.mp3   (cached: delete a file to regenerate that line)
        episode1/audio/vo.wav                 full voice-over track
        episode1/audio/timeline.json          [{id, spk, text, start, end, words:[[word, t0, t1], ...]}]
Narration is split into sentences so every sentence can get its own shot.
"""
import json, os, re, subprocess, sys, urllib.request, time

EP = sys.argv[1]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def project_dir(name):
    """a project name (folder in projects/) or a path"""
    p = os.path.join(ROOT, 'projects', name)
    return p if os.path.isdir(p) else os.path.abspath(name)
EPD = project_dir(EP)
_envf = os.path.join(ROOT, '.env')
env = dict(l.strip().split('=', 1) for l in open(_envf, encoding='utf-8') if '=' in l) if os.path.exists(_envf) else {}
env.update({k: v for k, v in os.environ.items() if k.endswith('_API_KEY') or k.startswith('FISH_AUDIO')})   # env vars win (Colab)
KEY = env['FISH_AUDIO_API_KEY']
MODEL = env.get('FISH_AUDIO_MODEL', 's2.1-pro-free')
cfg = json.load(open(os.path.join(EPD, 'voices.json'), encoding='utf-8'))
script = open(os.path.join(EPD, cfg.get('script', 'script.md')), encoding='utf-8').read().split('\n---\n', 1)[1]

# ---- parse into (speaker, text) lines ----------------------------------------------------------
lines = []
qi = 0
for para in [p.strip() for p in script.split('\n\n') if p.strip()]:
    for k, seg in enumerate(re.split(r'"', para)):
        seg = seg.strip()
        if not seg:
            continue
        if k % 2 == 1:
            lines.append((cfg['quotes'][qi], seg)); qi += 1
        else:
            for s in re.split(r'(?<=[.!?])\s+(?=[A-Z])', seg):
                if s.strip():
                    lines.append(('N', s.strip()))
assert qi == len(cfg['quotes']), ('quote count mismatch', qi, len(cfg['quotes']))

# ---- synthesize -------------------------------------------------------------------------------
TD = os.path.join(EPD, 'audio', '_tts'); os.makedirs(TD, exist_ok=True)   # cache + intermediates
LD = os.path.join(TD, 'lines'); os.makedirs(LD, exist_ok=True)
def tts(text, voice, out):
    body = json.dumps({'text': text, 'reference_id': voice, 'format': 'wav', 'normalize': True, 'latency': 'normal'}).encode()
    req = urllib.request.Request('https://api.fish.audio/v1/tts', data=body, method='POST', headers={
        'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json', 'model': MODEL})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                open(out, 'wb').write(r.read()); return
        except Exception as e:
            print('  retry', attempt, e); time.sleep(3 + attempt * 4)
    raise SystemExit('TTS failed: ' + text)

def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

files = []
for i, (spk, text) in enumerate(lines):
    raw = os.path.join(LD, '%03d_%s.raw.wav' % (i, spk))
    out = os.path.join(LD, '%03d_%s.wav' % (i, spk))
    meta = os.path.join(LD, '%03d_%s.txt' % (i, spk))
    if not (os.path.exists(out) and os.path.exists(meta) and open(meta, encoding='utf-8').read() == spk + '|' + cfg[spk] + '|' + text):
        print('TTS', i, spk, text[:60])
        tts(text, cfg[spk], raw)
        # trim leading/trailing silence, 48k mono
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af',
                        'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,'
                        'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse',
                        '-ar', '48000', '-ac', '1', out], check=True)
        os.remove(raw)
        open(meta, 'w', encoding='utf-8').write(spk + '|' + cfg[spk] + '|' + text)
    files.append(out)

# ---- assemble with natural gaps + rough word timings -------------------------------------------
GAP_SAME, GAP_SWITCH, GAP_PARA = 0.18, 0.32, 0.30
timeline, t = [], 0.4
concat = []
for i, ((spk, text), f) in enumerate(zip(lines, files)):
    if i:
        gap = GAP_SAME if lines[i - 1][0] == spk else GAP_SWITCH
        concat.append(('silence', gap)); t += gap
    d = dur(f)
    words = text.split()
    w8 = [len(re.sub(r'[^\w]', '', w)) + 2.5 + (4 if re.search(r'[.,!?…]$', w) else 0) for w in words]
    tot = sum(w8); acc = t
    wt = []
    for w, k in zip(words, w8):
        wt.append([w, round(acc, 3), round(acc + d * k / tot, 3)]); acc += d * k / tot
    timeline.append({'id': i, 'spk': spk, 'text': text, 'start': round(t, 3), 'end': round(t + d, 3), 'words': wt})
    concat.append(('file', f)); t += d
lst = os.path.join(TD, 'concat.txt')
sil = os.path.join(TD, 'sil_%d.wav')
with open(lst, 'w', encoding='utf-8') as fh:
    fh.write("file '%s'\n" % (sil % 400))
    for kind, v in concat:
        if kind == 'silence':
            ms = int(round(v * 1000))
            p = sil % ms
            if not os.path.exists(p):
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', str(v), p], check=True)
            fh.write("file '%s'\n" % p)
        else:
            fh.write("file '%s'\n" % v)
if not os.path.exists(sil % 400):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', '0.4', sil % 400], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-ar', '48000', '-ac', '1',
                os.path.join(EPD, 'audio', 'vo.wav')], check=True)
json.dump(timeline, open(os.path.join(EPD, 'audio', 'timeline.json'), 'w', encoding='utf-8'), indent=1)
# lip-sync clips where shot.py expects them
import shutil
shutil.rmtree(os.path.join(EPD, 'audio', 'lines'), ignore_errors=True)
shutil.copytree(LD, os.path.join(EPD, 'audio', 'lines'), ignore=shutil.ignore_patterns('*.txt'))
print('lines', len(lines), 'duration %.1fs' % t)
