import json, glob, os, re

BASE = 'D:/WorkSpace/WorkBuddy/langgraph-learning/_build'
segs = json.load(open(BASE + '/segments.json', encoding='utf-8'))
tr = {}
for f in glob.glob(BASE + '/tr/**/*.json', recursive=True):
    k = os.path.relpath(f, BASE + '/tr').replace('\\', '/')[:-5]
    tr[k] = json.load(open(f, encoding='utf-8'))

problems = []
for k, slist in sorted(segs.items()):
    t = tr.get(k)
    if t is None:
        problems.append(f'MISSING FILE: {k}')
        continue
    ids = [s['id'] for s in slist]
    miss = [i for i in ids if i not in t]
    extra = [i for i in t if i not in ids]
    if miss: problems.append(f'{k}: missing {len(miss)} {miss[:5]}')
    if extra: problems.append(f'{k}: extra {len(extra)} {extra[:5]}')
    for s in slist:
        zh = t.get(s['id'])
        if not zh: continue
        toks = sorted(int(x) for x in re.findall(r'⟦(\d+)⟧', zh))
        want = list(range(len(s['tokens'])))
        if toks != want:
            problems.append(f'{k}:{s["id"]} token mismatch got {toks} want {want}')
        if re.search(r'⟦\d+⟧', re.sub(r'⟦\d+⟧', '', zh)):
            problems.append(f'{k}:{s["id"]} nested token')
print('pages', len(segs), 'tr files', len(tr), 'problems', len(problems))
for p in problems[:40]: print(' ', p)
