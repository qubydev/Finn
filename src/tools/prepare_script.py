"""
Check a project's script + cast and write the plain text the user feeds to their TTS.
  python src/tools/prepare_script.py <project>
-> projects/<project>/narration_tts.txt  (cast.json voiceover "narration": narration only; dialogue is made with Fish)
   or projects/<project>/script_tts.txt     (voiceover "full": the whole story)
Prints every quote with its speaker so the cast.json "quotes" list can be checked.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scriptparse import project_dir, parse, tts_text

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
pd = project_dir(ROOT, sys.argv[1])
lines, used, given = parse(pd)
for i, l in enumerate(lines):
    if l['spk'] != 'N':
        print('%3d %s  %s' % (i, l['spk'], l['text'][:80]))
words = sum(len(l['text'].split()) for l in lines)
print('\nlines %d | quotes in script %d | speakers listed in cast.json %d | %d words, about %.1f min at 165 wpm'
      % (len(lines), used, given, words, words / 165))
if used != given:
    print('!! cast.json "quotes" has %d entries but the script has %d quotes; fix before aligning' % (given, used))
from scriptparse import load_cast
if load_cast(pd).get('voiceover', 'full') == 'narration':
    paras, cur = [], None          # narration only, one paragraph per script paragraph
    for l in lines:
        if l['spk'] != 'N':
            cur = None; continue
        if cur is None or cur[0] != l['para']:
            cur = [l['para'], []]; paras.append(cur)
        cur[1].append(l['text'])
    out = os.path.join(pd, 'narration_tts.txt')
    open(out, 'w', encoding='utf-8').write('\n\n'.join(' '.join(p[1]) for p in paras) + '\n')
    print('voiceover mode: narration only (dialogue via Fish Audio). Give the user', out)
else:
    out = os.path.join(pd, 'script_tts.txt')
    open(out, 'w', encoding='utf-8').write(tts_text(pd))
    print('voiceover mode: full. Give the user', out)
