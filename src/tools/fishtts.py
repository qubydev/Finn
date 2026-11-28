"""
Fish Audio helper (imported by align.py / tts.py). Key: FISH_AUDIO_API_KEY in video1/.env.
Model: FISH_AUDIO_MODEL in .env, default 's2.1-pro-free' (the account has no paid API credit).
synth(text, voice_id, out_wav) -> trimmed 48 kHz mono wav (cached by the caller).
"""
import json, os, subprocess, time, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_envf = os.path.join(ROOT, '.env')
_env = dict(l.strip().split('=', 1) for l in open(_envf, encoding='utf-8') if '=' in l) if os.path.exists(_envf) else {}
_env.update({k: v for k, v in os.environ.items() if k.endswith('_API_KEY') or k.startswith('FISH_AUDIO')})   # env vars win (Colab)
KEY = _env['FISH_AUDIO_API_KEY']
MODEL = _env.get('FISH_AUDIO_MODEL', 's2.1-pro-free')

def synth(text, voice, out):
    raw = out + '.raw.wav'
    body = json.dumps({'text': text, 'reference_id': voice, 'format': 'wav', 'normalize': True, 'latency': 'normal'}).encode()
    req = urllib.request.Request('https://api.fish.audio/v1/tts', data=body, method='POST', headers={
        'Authorization': 'Bearer ' + KEY, 'Content-Type': 'application/json', 'model': MODEL})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                open(raw, 'wb').write(r.read())
            break
        except Exception as e:
            print('  fish retry', attempt, e); time.sleep(3 + attempt * 4)
    else:
        raise SystemExit('Fish TTS failed: ' + text)
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', raw, '-af',
                    'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,'
                    'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse',
                    '-ar', '48000', '-ac', '1', out], check=True)
    os.remove(raw)

def duration(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
