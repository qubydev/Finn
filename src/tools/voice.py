"""
Generate the whole voice track with ElevenLabs (narrator + every character), no recording or Whisper needed.
  python src/tools/voice.py <project> [--force]
cast.json:
  "voiceover": "generated",
  "tts": {"provider": "elevenlabs", "model": "eleven_multilingual_v2",
          "voices": {"N": "<narrator voice id>", "F": "...", "R": "..."},
          "settings": {"N": {"stability": 0.5, "similarity_boost": 0.75, "style": 0.2}}}   (settings optional)
How it works:
  - narration is generated per run of narrator sentences inside a paragraph (natural flow); the API's character
    alignment gives exact word times, which are split back into the script's sentence lines
  - each quote is generated on its own with the speaker's voice (the narration around it is sent as context)
  - clips are trimmed, levelled and stitched in script order with fixed pauses (GAPS below)
Cache: audio/tts/NNN_<spk>.wav + .json (text, voice, model, words). Changed lines are regenerated, the rest reused.
Output (same as align.py): audio/vo.wav, audio/timeline.json, audio/lines/NNN_<spk>.wav
Progress: audio/voice_progress.txt
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scriptparse import project_dir, parse, load_cast
from eleven import synth, duration

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
pd = project_dir(ROOT, sys.argv[1])
FORCE = '--force' in sys.argv
ad = os.path.join(pd, 'audio'); td = os.path.join(ad, 'tts'); bd = os.path.join(ad, '_build')
for d in (ad, td, bd):
    os.makedirs(d, exist_ok=True)
lines, used, given = parse(pd)
if used != given:
    raise SystemExit('cast.json "quotes" (%d) does not match the quotes in the script (%d)' % (given, used))
cast = load_cast(pd)
cfg = cast.get('tts', {})
VOICES = cfg.get('voices', {})
MODEL = cfg.get('model', 'eleven_multilingual_v2')
SETTINGS = cfg.get('settings', {})
for l in lines:
    if l['spk'] not in VOICES:
        raise SystemExit('cast.json tts.voices has no voice for speaker %s' % l['spk'])
# pauses (s) after a clip, by what comes next
GAPS = {'same_para': 0.30, 'to_dialogue': 0.28, 'dialogue_dialogue': 0.32, 'to_narration': 0.38,
        'new_para': 0.50, 'scene': 1.0}
PROG = os.path.join(ad, 'voice_progress.txt')

# chunks: runs of narrator lines in one paragraph, or one quote
chunks = []
for i, l in enumerate(lines):
    if l['spk'] == 'N' and chunks and chunks[-1]['spk'] == 'N' and lines[chunks[-1]['ids'][-1]]['para'] == l['para']:
        chunks[-1]['ids'].append(i)
    else:
        chunks.append({'spk': l['spk'], 'ids': [i]})
for c in chunks:
    c['text'] = ' '.join(lines[i]['text'] for i in c['ids'])


def ctx(k, step):
    out = []
    j = k + step
    while 0 <= j < len(chunks) and len(' '.join(out)) < 300:
        out.append(chunks[j]['text']); j += step
    return ' '.join(out[::step] if step < 0 else out)


def level(src, dst):
    """trim to the words and set the mean level to about -20 dB"""
    vd = subprocess.run(['ffmpeg', '-nostdin', '-i', src, '-af', 'volumedetect', '-f', 'null', '-'],
                        capture_output=True, text=True).stderr
    mean = float(vd.split('mean_volume:')[1].split('dB')[0]) if 'mean_volume:' in vd else -20.0
    return -20.0 - mean


done = 0
for k, c in enumerate(chunks):
    first = c['ids'][0]
    base = os.path.join(td, '%03d_%s' % (first, c['spk']))
    key = {'text': c['text'], 'voice': VOICES[c['spk']], 'model': MODEL, 'settings': SETTINGS.get(c['spk'])}
    meta = base + '.json'
    if not FORCE and os.path.exists(base + '.wav') and os.path.exists(meta) and json.load(open(meta, encoding='utf-8')).get('key') == key:
        c['words'] = json.load(open(meta, encoding='utf-8'))['words']
    else:
        print('  eleven %s  %s' % (c['spk'], c['text'][:70]))
        words = synth(c['text'], VOICES[c['spk']], base + '.wav', MODEL, prev=ctx(k, -1), nxt=ctx(k, 1),
                      settings=SETTINGS.get(c['spk']))
        json.dump({'key': key, 'words': words}, open(meta, 'w', encoding='utf-8'))
        c['words'] = words
    done += 1
    open(PROG, 'w', encoding='utf-8').write('voice %d/%d clips  %.0f%%\n' % (done, len(chunks), 100.0 * done / len(chunks)))

# stitch
segs, timeline, t = [], [], 0.0
for k, c in enumerate(chunks):
    src = os.path.join(td, '%03d_%s.wav' % (c['ids'][0], c['spk']))
    ws = c['words']
    a = max(0.0, ws[0][1] - 0.04); b = min(duration(src), ws[-1][2] + 0.14)
    seg = os.path.join(bd, 'c%03d.wav' % k)
    gain = level(src, seg)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', '%.3f' % a, '-to', '%.3f' % b, '-i', src,
                    '-af', 'volume=%.2fdB,afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.05' % (gain, max(0, b - a - 0.05)),
                    '-ar', '48000', '-ac', '1', seg], check=True)
    off = t - a
    wi = 0
    for i in c['ids']:
        l = lines[i]; n = len(l['text'].split())
        lw = [[w, round(x + off, 3), round(y + off, 3)] for w, x, y in ws[wi:wi + n]]; wi += n
        timeline.append({'id': i, 'spk': l['spk'], 'text': l['text'], 'para': l['para'], 'scene': l['scene'],
                         'start': lw[0][1], 'end': lw[-1][2], 'words': lw})
    segs.append(seg); t += b - a
    if k + 1 < len(chunks):
        nx = chunks[k + 1]; L0 = lines[c['ids'][-1]]; L1 = lines[nx['ids'][0]]
        if L1['scene'] != L0['scene']: g = GAPS['scene']
        elif c['spk'] != 'N' and nx['spk'] != 'N': g = GAPS['dialogue_dialogue']
        elif nx['spk'] != 'N': g = GAPS['to_dialogue']
        elif c['spk'] != 'N': g = GAPS['to_narration']
        elif L1['para'] != L0['para']: g = GAPS['new_para']
        else: g = GAPS['same_para']
        sil = os.path.join(bd, 'sil_%d.wav' % int(g * 1000))
        if not os.path.exists(sil):
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono',
                            '-t', str(g), sil], check=True)
        segs.append(sil); t += g
segs.append(os.path.join(bd, 'sil_%d.wav' % int(GAPS['scene'] * 1000)))
if not os.path.exists(segs[-1]):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', '1.0', segs[-1]], check=True)
lst = os.path.join(bd, 'concat.txt')
open(lst, 'w', encoding='utf-8').write(''.join("file '%s'\n" % x for x in segs))
vo = os.path.join(ad, 'vo.wav')
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-ar', '48000', '-ac', '1', vo], check=True)
json.dump(timeline, open(os.path.join(ad, 'timeline.json'), 'w', encoding='utf-8'), indent=1)
# transcript.json stand-in so parts.py (which reads the duration) keeps working
json.dump({'duration': round(duration(vo), 3), 'words': [w for l in timeline for w in l['words']], 'source': 'elevenlabs'},
          open(os.path.join(ad, 'transcript.json'), 'w', encoding='utf-8'))
ld = os.path.join(ad, 'lines'); os.makedirs(ld, exist_ok=True)
for f in os.listdir(ld):
    os.remove(os.path.join(ld, f))
for l in timeline:
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', '%.3f' % l['start'], '-to', '%.3f' % (l['end'] + 0.02),
                    '-i', vo, '-ar', '48000', '-ac', '1', os.path.join(ld, '%03d_%s.wav' % (l['id'], l['spk']))], check=True)
open(PROG, 'w', encoding='utf-8').write('voice done: %d lines, %.1f s\n' % (len(timeline), t))
print('voice: %d chunks, %d lines, %.1f s -> audio/vo.wav + timeline.json' % (len(chunks), len(timeline), t))
