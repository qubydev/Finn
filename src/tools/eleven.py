"""
ElevenLabs helper (imported by voice.py). Key: ELEVEN_LABS_API_KEY in .env (workspace root).
synth(text, voice_id, out_wav, model, prev='', nxt='', settings=None)
  -> 48 kHz mono wav + exact per-word times [[word, t0, t1], ...] from the API's character alignment.
The key has no voices_read permission, so voice ids are set in cast.json (it can't list voices).
"""
import base64, json, os, subprocess, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_env = dict(l.strip().split('=', 1) for l in open(os.path.join(ROOT, '.env')) if '=' in l)
KEY = _env['ELEVEN_LABS_API_KEY'].strip().strip('"')
DEFAULT_MODEL = 'eleven_multilingual_v2'


def _words(text, chars, t0s, t1s):
    """character alignment -> word times for the whitespace-split words of text"""
    out, cur, a, b = [], '', None, None
    for c, x, y in zip(chars, t0s, t1s):
        if c.isspace():
            if cur:
                out.append([cur, a, b]); cur = ''
            continue
        if not cur:
            a = x
        cur += c; b = y
    if cur:
        out.append([cur, a, b])
    want = text.split()
    if len(out) != len(want):      # fall back: spread the audio by word length
        tot = sum(len(w) + 1 for w in want); end = t1s[-1] if t1s else 0; acc = 0.0; res = []
        for w in want:
            d = end * (len(w) + 1) / tot; res.append([w, acc, acc + d]); acc += d
        return res
    return [[w, o[1], o[2]] for w, o in zip(want, out)]


def synth(text, voice, out, model=None, prev='', nxt='', settings=None):
    body = {'text': text, 'model_id': model or DEFAULT_MODEL}
    if prev: body['previous_text'] = prev[-400:]
    if nxt: body['next_text'] = nxt[:400]
    if settings: body['voice_settings'] = settings
    req = urllib.request.Request(
        'https://api.elevenlabs.io/v1/text-to-speech/%s/with-timestamps?output_format=mp3_44100_128' % voice,
        data=json.dumps(body).encode(), method='POST',
        headers={'xi-api-key': KEY, 'Content-Type': 'application/json'})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                d = json.load(r)
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code in (400, 401, 402, 403, 404, 422):
                raise SystemExit('ElevenLabs %d: %s' % (e.code, msg))
            print('  eleven retry', attempt, e.code, msg); time.sleep(4 + attempt * 6)
        except Exception as e:
            print('  eleven retry', attempt, e); time.sleep(4 + attempt * 6)
    else:
        raise SystemExit('ElevenLabs failed: ' + text[:60])
    mp3 = out + '.mp3'
    open(mp3, 'wb').write(base64.b64decode(d['audio_base64']))
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', mp3, '-ar', '48000', '-ac', '1', out], check=True)
    os.remove(mp3)
    al = d.get('alignment') or {}
    words = _words(text, al.get('characters', []), al.get('character_start_times_seconds', []),
                   al.get('character_end_times_seconds', []))
    return [[w, round(a, 3), round(b, 3)] for w, a, b in words]


def duration(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))


def _post_audio(url, body, out, mono=True):
    """POST json, receive mp3 bytes, save as 48 kHz wav (no key or prompt printed beyond a short label)"""
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method='POST',
                                 headers={'xi-api-key': KEY, 'Content-Type': 'application/json'})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                data = r.read()
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:300]
            if e.code in (400, 401, 402, 403, 404, 422):
                raise SystemExit('ElevenLabs %d: %s' % (e.code, msg))
            print('  eleven retry', attempt, e.code, msg); time.sleep(4 + attempt * 6)
        except Exception as e:
            print('  eleven retry', attempt, e); time.sleep(4 + attempt * 6)
    else:
        raise SystemExit('ElevenLabs failed: ' + url)
    mp3 = out + '.mp3'
    open(mp3, 'wb').write(data)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', mp3, '-ar', '48000', '-ac', '1' if mono else '2', out], check=True)
    os.remove(mp3)
    return out


def sound(text, out, seconds=None, influence=0.45, loop=False):
    """sound effect from a text description -> 48 kHz mono wav. seconds: 0.5-30 (None = model picks)"""
    body = {'text': text, 'prompt_influence': influence}
    if seconds: body['duration_seconds'] = max(0.5, min(30.0, float(seconds)))
    if loop: body['loop'] = True
    return _post_audio('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192', body, out, mono=True)


def music(prompt, out, seconds, instrumental=True):
    """instrumental music from a text prompt -> 48 kHz stereo wav, exactly `seconds` long (10-300 s)"""
    body = {'prompt': prompt, 'music_length_ms': int(max(10.0, min(300.0, seconds)) * 1000),
            'model_id': 'music_v1', 'force_instrumental': bool(instrumental)}
    return _post_audio('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192', body, out, mono=False)
