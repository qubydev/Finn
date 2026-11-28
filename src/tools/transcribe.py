"""
Transcribe the user's voice-over with local Whisper (faster-whisper, offline) to word timestamps.
  .venv/Scripts/python src/tools/transcribe.py <project> [--model small.en]
Input : projects/<project>/audio/voiceover.(wav|mp3|m4a|flac|ogg)   (the user's TTS file, any name starting 'voiceover')
Output: projects/<project>/audio/vo_source.wav     48 kHz mono copy of the user's file (align.py turns it into vo.wav)
        projects/<project>/audio/transcript.json   {"words": [[word, start, end, prob], ...], "segments": [...]}
Models: tiny.en / base.en (fast), small.en (default, good), medium.en (best, slow). Downloaded once to ~/.cache.
"""
import glob, json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scriptparse import project_dir

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
pd = project_dir(ROOT, sys.argv[1])
model_name = sys.argv[sys.argv.index('--model') + 1] if '--model' in sys.argv else 'small.en'
ad = os.path.join(pd, 'audio')
src = sorted(glob.glob(os.path.join(ad, 'voiceover*')))
if not src:
    raise SystemExit('put the voice-over file in %s as voiceover.wav / .mp3 / .m4a' % ad)
src = src[0]
vo = os.path.join(ad, 'vo_source.wav')     # the user's recording, 48 kHz mono (align.py builds vo.wav from it)
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-ar', '48000', '-ac', '1', vo], check=True)
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', vo]))
print('voice-over: %s (%.1f s)' % (os.path.basename(src), dur))

from faster_whisper import WhisperModel
t0 = time.time()
m = WhisperModel(model_name, device='cpu', compute_type='int8')
import numpy as np   # decode with ffmpeg ourselves (faster-whisper's PyAV path breaks with newer av versions)
raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', vo, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'],
                     capture_output=True, check=True).stdout
audio = np.frombuffer(raw, dtype=np.float32)
segs, info = m.transcribe(audio, word_timestamps=True, vad_filter=False, beam_size=5)
words, segments = [], []
prog = os.path.join(pd, 'transcribe_progress.txt')
for s in segs:
    segments.append({'start': s.start, 'end': s.end, 'text': s.text.strip()})
    for w in s.words or []:
        words.append([w.word.strip(), round(w.start, 3), round(w.end, 3), round(w.probability, 3)])
    msg = 'transcribing %.0f / %.0f s (%.0f%%)' % (s.end, dur, 100 * s.end / dur)
    open(prog, 'w', encoding='utf-8').write(msg + '\n')
    if int(100 * s.end / dur) // 10 != getattr(sys, '_last10', -1):
        sys._last10 = int(100 * s.end / dur) // 10; print(msg, flush=True)
json.dump({'model': model_name, 'source': os.path.basename(src), 'duration': dur, 'words': words, 'segments': segments},
          open(os.path.join(ad, 'transcript.json'), 'w', encoding='utf-8'), indent=0)
os.remove(prog)
print('%d words in %.0f s -> audio/transcript.json' % (len(words), time.time() - t0))
