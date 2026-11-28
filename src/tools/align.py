"""
Align the Whisper transcript to the script so every script line (and word) gets exact times + its speaker.
  python src/tools/align.py <project>
Two modes (cast.json "voiceover"):
  "full"      : the user's file contains everything (narration + dialogue)
  "narration" : the user's file is narration only; dialogue lines are generated with Fish Audio using
                cast.json "voices" {speaker: voice_id} (cached in audio/dialogue/), then everything is stitched in
                script order into audio/vo.wav (the user's original stays in audio/voiceover.*)
Input : script.md + cast.json + audio/transcript.json + audio/vo_source.wav
Output: audio/vo.wav (final voice track: a copy of the source, or narration + dialogue stitched)
        audio/timeline.json   [{id, spk, text, para, scene, start, end, words: [[word, t0, t1], ...]}]  (script spelling)
        audio/lines/NNN_<spk>.wav   one clip per line (drives lip-sync in shot.py)
Prints the match rate and any stretches where the audio and script disagree (check those lines).
"""
import difflib, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scriptparse import project_dir, parse, norm

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
pd = project_dir(ROOT, sys.argv[1])
ad = os.path.join(pd, 'audio')
lines, used, given = parse(pd)
from scriptparse import load_cast
cast = load_cast(pd)
MODE = cast.get('voiceover', 'full')
ALL_LINES = lines
if MODE == 'narration':
    lines = [l for l in lines if l['spk'] == 'N']
if used != given:
    raise SystemExit('cast.json "quotes" (%d) does not match the quotes in the script (%d); run prepare_script.py' % (given, used))
tr = json.load(open(os.path.join(ad, 'transcript.json'), encoding='utf-8'))
tw = [w for w in tr['words'] if norm(w[0])]

# script words with their line index
sw = []
for li, l in enumerate(lines):
    for w in l['text'].split():
        sw.append((li, w))
A = [norm(w) for _, w in sw]
B = [norm(w[0]) for w in tw]
times = [None] * len(sw)
sm = difflib.SequenceMatcher(a=A, b=B, autojunk=False)
for blk in sm.get_matching_blocks():
    for k in range(blk.size):
        times[blk.a + k] = (tw[blk.b + k][1], tw[blk.b + k][2])
matched = sum(t is not None for t in times)
# fill unmatched words by interpolating between matched neighbours (proportional to word length)
i = 0
while i < len(times):
    if times[i] is None:
        j = i
        while j < len(times) and times[j] is None:
            j += 1
        a = times[i - 1][1] if i > 0 else 0.0
        b = times[j][0] if j < len(times) else tr['duration']
        wl = [len(A[k]) + 2 for k in range(i, j)]
        tot = float(sum(wl)); acc = a
        for k, L in zip(range(i, j), wl):
            d = (b - a) * L / tot
            times[k] = (acc, acc + d); acc += d
        i = j
    else:
        i += 1

# unmatched runs worth checking
bad = [op for op in sm.get_opcodes() if op[0] != 'equal' and (op[2] - op[1]) + (op[4] - op[3]) >= 3]


def assemble(nar):
    """narration timeline (times in the user's narration audio) + Fish dialogue -> one stitched vo.wav + timeline"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from fishtts import synth, duration
    src = os.path.join(ad, 'vo_source.wav')
    dd = os.path.join(ad, 'dialogue'); os.makedirs(dd, exist_ok=True)
    bd = os.path.join(ad, '_build'); os.makedirs(bd, exist_ok=True)
    voices = cast.get('voices', {})
    # cut points in the narration audio: middle of the pause between consecutive narration lines
    cuts = [0.0] + [(a['end'] + b['start']) / 2 for a, b in zip(nar, nar[1:])] + [tr['duration']]
    out, segs, t, ni = [], [], 0.0, 0
    GAP_IN, GAP_OUT = 0.28, 0.22
    for li, l in enumerate(ALL_LINES):
        if l['spk'] == 'N':
            n = nar[ni]; a, b = cuts[ni], cuts[ni + 1]
            seg = os.path.join(bd, 'n%03d.wav' % li)
            subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', '%.3f' % a, '-to', '%.3f' % b, '-i', src,
                            '-ar', '48000', '-ac', '1', seg], check=True)
            off = t - a
            out.append(dict(n, id=li, start=round(n['start'] + off, 3), end=round(n['end'] + off, 3),
                            words=[[w, round(x + off, 3), round(y + off, 3)] for w, x, y in n['words']]))
            segs.append(seg); t += b - a; ni += 1
        else:
            if l['spk'] not in voices:
                raise SystemExit('cast.json "voices" has no voice id for speaker %s' % l['spk'])
            clip = os.path.join(dd, '%03d_%s.wav' % (li, l['spk']))
            meta = clip[:-4] + '.txt'
            key = voices[l['spk']] + '|' + l['text']
            if not (os.path.exists(clip) and os.path.exists(meta) and open(meta, encoding='utf-8').read() == key):
                print('  fish', l['spk'], l['text'][:60]); synth(l['text'], voices[l['spk']], clip); open(meta, 'w', encoding='utf-8').write(key)
            d = duration(clip)
            for g in (GAP_IN,):
                sil = os.path.join(bd, 'sil_%d.wav' % int(g * 1000))
                if not os.path.exists(sil):
                    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', str(g), sil], check=True)
                segs.append(sil); t += g
            ws = l['text'].split(); wl = [len(w) + 2 for w in ws]; tot = float(sum(wl)); acc = t
            words = []
            for w, k in zip(ws, wl):
                words.append([w, round(acc, 3), round(acc + d * k / tot, 3)]); acc += d * k / tot
            out.append({'id': li, 'spk': l['spk'], 'text': l['text'], 'para': l['para'], 'scene': l['scene'],
                        'start': round(t, 3), 'end': round(t + d, 3), 'words': words})
            segs.append(clip); t += d
            sil = os.path.join(bd, 'sil_%d.wav' % int(GAP_OUT * 1000))
            if not os.path.exists(sil):
                subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', str(GAP_OUT), sil], check=True)
            segs.append(sil); t += GAP_OUT
    lst = os.path.join(bd, 'concat.txt')
    open(lst, 'w', encoding='utf-8').write(''.join("file '%s'\n" % x for x in segs))
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-ar', '48000', '-ac', '1',
                    os.path.join(ad, 'vo.wav')], check=True)
    json.dump(out, open(os.path.join(ad, 'timeline.json'), 'w', encoding='utf-8'), indent=1)
    print('stitched narration + %d dialogue lines -> audio/vo.wav (%.1f s)' % (sum(1 for l in out if l['spk'] != 'N'), t))
    return out

timeline = []
for li, l in enumerate(lines):
    ws = [(w, times[k][0], times[k][1]) for k, (lj, w) in enumerate(sw) if lj == li]
    timeline.append({'id': li, 'spk': l['spk'], 'text': l['text'], 'para': l['para'], 'scene': l['scene'],
                     'start': round(ws[0][1], 3), 'end': round(ws[-1][2], 3),
                     'words': [[w, round(a, 3), round(b, 3)] for w, a, b in ws]})
json.dump(timeline, open(os.path.join(ad, 'timeline.json'), 'w', encoding='utf-8'), indent=1)

# per-line clips for lip-sync
ld = os.path.join(ad, 'lines'); os.makedirs(ld, exist_ok=True)
for f in os.listdir(ld):
    os.remove(os.path.join(ld, f))
vo = os.path.join(ad, 'vo.wav')
if MODE == 'narration':
    timeline = assemble(timeline)
else:
    import shutil
    shutil.copy(os.path.join(ad, 'vo_source.wav'), vo)
for l in timeline:
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', '%.3f' % l['start'], '-to', '%.3f' % (l['end'] + 0.02),
                    '-i', vo, '-ar', '48000', '-ac', '1', os.path.join(ld, '%03d_%s.wav' % (l['id'], l['spk']))], check=True)
print('aligned %d lines | %d / %d script words matched (%.0f%%) | audio %.1f s'
      % (len(timeline), matched, len(sw), 100.0 * matched / max(1, len(sw)), tr['duration']))
for tag, a1, a2, b1, b2 in bad[:25]:
    print('  check: script "%s"  vs  audio "%s"' % (' '.join(w for _, w in sw[a1:a2])[:70], ' '.join(w[0] for w in tw[b1:b2])[:70]))
