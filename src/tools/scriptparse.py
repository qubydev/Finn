"""
Shared script reader (imported by prepare_script.py, align.py, parts.py, tts.py).

script.md format: notes above a line containing only '---', story below it.
  - plain sentences  -> narrator 'N'
  - "double quotes"  -> dialogue; who says each quote, in order, comes from cast.json "quotes"
  - blank line       -> new paragraph (preferred places to cut parts)
  - a line '***'     -> scene break (not spoken)
  - a line '# Part N' -> starts the next PART (one part per chunk of story the user gives; parts.py cuts exactly there)
  - '[SFX: name]'     -> a sound effect (assets/sfx/<name>.wav) at that point, not spoken: speaker 'SFX'. A paragraph of
                         only SFX tags (one per line) plays them one after another (e.g. three alarm beeps)
cast.json: {"speakers": {"N": "narrator", "F": "finn", ...}, "quotes": ["R", "F", ...]}
"""
import json, os, re

def project_dir(root, name):
    p = os.path.join(root, 'projects', name)
    return p if os.path.isdir(p) else os.path.abspath(name)

def story(path):
    txt = open(path, encoding='utf-8').read()
    return txt.split('\n---\n', 1)[1] if '\n---\n' in txt else txt

def load_cast(pd):
    for fn in ('cast.json', 'voices.json'):
        p = os.path.join(pd, fn)
        if os.path.exists(p):
            return json.load(open(p, encoding='utf-8'))
    return {'quotes': []}

def parse(pd, script='script.md'):
    """-> list of {spk, text, para, scene}; narration split into sentences"""
    cast = load_cast(pd)
    quotes = cast.get('quotes', [])
    body = story(os.path.join(pd, cast.get('script', script)))
    lines, qi, para, scene, part = [], 0, 0, 0, 1
    for block in [b.strip() for b in re.split(r'\n\s*\n', body) if b.strip()]:
        if re.fullmatch(r'\*{3,}|-{3,}|#.*', block):
            scene += 1
            if re.match(r'#+\s*part\b', block, re.I) and lines:
                part += 1
            continue
        sfx = re.findall(r'\[SFX:\s*([\w-]+)\]', block)
        if sfx and not re.sub(r'\[SFX:\s*[\w-]+\]', '', block).strip():
            for nm in sfx:
                lines.append({'spk': 'SFX', 'text': nm, 'para': para, 'scene': scene, 'part': part})
            para += 1
            continue
        for k, seg in enumerate(re.split(r'"', block)):
            seg = seg.strip()
            if not seg:
                continue
            if k % 2 == 1:
                spk = quotes[qi] if qi < len(quotes) else '?'
                qi += 1
                lines.append({'spk': spk, 'text': seg, 'para': para, 'scene': scene, 'part': part})
            else:
                for s in re.split(r'(?<=[.!?])\s+(?=[A-Z])', seg):
                    if s.strip():
                        lines.append({'spk': 'N', 'text': s.strip(), 'para': para, 'scene': scene, 'part': part})
        para += 1
    return lines, qi, len(quotes)

def tts_text(pd, script='script.md'):
    """plain story text for the user's TTS (no notes, no scene markers)"""
    cast = load_cast(pd)
    body = story(os.path.join(pd, cast.get('script', script)))
    blocks = [b.strip() for b in re.split(r'\n\s*\n', body) if b.strip() and not re.fullmatch(r'\*{3,}|-{3,}|#.*', b.strip())
              and re.sub(r'\[SFX:\s*[\w-]+\]', '', b).strip()]
    return '\n\n'.join(blocks) + '\n'

def norm(w):
    return re.sub(r"[^a-z0-9']", '', w.lower().replace('’', "'"))
