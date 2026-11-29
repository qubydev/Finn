"""
Re-time a part's shots.py after the script changed (lines cut, added or edited), keeping every shot whose lines survive.
  python3 src/tools/retime_shots.py <project>/<partN> <old_timeline.json>
<old_timeline.json> = a copy of audio/timeline.json made BEFORE voice.py rebuilt it (the numbering shots.py was written for).
What it does:
  1. matches old lines to new lines by speaker + text (difflib); an edited line (same position, new wording) maps 1:1
  2. rewrites every C(n) / W(n, k) in shots.py to the new line numbers. A reference to a line that was cut becomes
     C(first surviving line after it), so neighbouring shots still meet at the same cut point
  3. runs shots.py; shots that became empty (all their lines were cut) are listed, and the top-level statements that only
     made empty shots are deleted from shots.py (with the comment lines right above them)
Check W(n, k) word indices on edited lines afterwards (the tool prints them).
"""
import ast, difflib, json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
part = os.path.join(ROOT, 'projects', sys.argv[1]) if not os.path.isabs(sys.argv[1]) else sys.argv[1]
proj = os.path.dirname(part)
old = json.load(open(sys.argv[2], encoding='utf-8'))
new = json.load(open(os.path.join(proj, 'audio', 'timeline.json'), encoding='utf-8'))
key = lambda l: (l['spk'], l['text'])
sm = difflib.SequenceMatcher(None, [key(l) for l in old], [key(l) for l in new], autojunk=False)
mp, edited = {}, set()
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal':
        for k in range(i2 - i1):
            mp[i1 + k] = j1 + k
    elif tag == 'replace':            # pair edited lines (same speaker, similar text: a sentence cut / added inside a line)
        used = set()
        for i in range(i1, i2):
            best = max(((difflib.SequenceMatcher(None, old[i]['text'], new[j]['text']).ratio(), j) for j in range(j1, j2)
                        if j not in used and new[j]['spk'] == old[i]['spk']), default=(0, None))
            if best[1] is not None and best[0] > 0.6:
                mp[i] = best[1]; used.add(best[1]); edited.add(best[1])
        if i2 - i1 == j2 - j1:          # same size block (e.g. spoken "BEEP." lines -> [SFX] lines): pair the rest by position
            for k in range(i2 - i1):
                if i1 + k not in mp and j1 + k not in used:
                    mp[i1 + k] = j1 + k; used.add(j1 + k); edited.add(j1 + k)
def nxt(n):
    """first surviving new line at or after old line n"""
    while n < len(old) and n not in mp:
        n += 1
    return mp[n] if n < len(old) else len(new)

src_path = os.path.join(part, 'shots.py')
src = open(src_path, encoding='utf-8').read()
warn = []
def rw2(m):
    f, n, k = m.group(1), int(m.group(2)), m.group(3)
    if f == 'C' and k is None:
        return 'C(%d)' % nxt(n)
    if f == 'W' and k is not None:
        k = int(k)
        if n in mp and k >= len(new[mp[n]]['words']):      # that word was cut from an edited line
            return 'C(%d)' % (mp[n] + 1)
        if n in mp:
            if mp[n] in edited:
                warn.append('W(%d, %d) -> line %d was edited: check the word index' % (n, k, mp[n]))
            return 'W(%d, %d)' % (mp[n], k)
        return 'C(%d)' % nxt(n)
    return m.group(0)
src = re.sub(r'\b([CW])\((\d+)(?:, *(\d+))?\)', rw2, src)
open(src_path, 'w', encoding='utf-8').write(src)

# run it, find the empty shots and where they came from
env = dict(os.environ, SHOTS_TRACE='1')
out = subprocess.run([sys.executable, src_path], capture_output=True, text=True, env=env)
print(out.stdout[-400:], out.stderr[-2000:])
trace = json.load(open(os.path.join(part, 'shots_trace.json'), encoding='utf-8'))     # [[src_line, empty], ...]
tree = ast.parse(src)
spans = [(n.lineno, n.end_lineno) for n in tree.body]
def stmt_of(line):
    for a, b in spans:
        if a <= line <= b:
            return (a, b)
by = {}
for line, empty in trace:
    by.setdefault(stmt_of(line), []).append(empty)
kill = sorted([s for s, es in by.items() if s and all(es)], reverse=True)
lines = src.split('\n')
for a, b in kill:
    a0 = a - 1
    while a0 - 1 >= 0 and lines[a0 - 1].lstrip().startswith('#') and not lines[a0 - 1].startswith('# ===') and not lines[a0 - 1].startswith('# ---'):
        a0 -= 1
    del lines[a0:b]
open(src_path, 'w', encoding='utf-8').write('\n'.join(lines))
os.remove(os.path.join(part, 'shots_trace.json'))
out = subprocess.run([sys.executable, src_path], capture_output=True, text=True)
print('removed %d statements that only made cut shots' % len(kill))
print(out.stdout.strip(), out.stderr[-1500:])
for w in warn:
    print('CHECK', w)
