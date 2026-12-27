import os, re, glob, hashlib
base = 'D:/WorkSpace/WorkBuddy/langgraph-learning/_raw_md'
files = sorted(glob.glob(base + '/**/*.md', recursive=True))
tot = totprose = 0
seen = {}
for f in files:
    d = open(f, encoding='utf-8').read()
    h = hashlib.md5(d.encode()).hexdigest()[:8]
    dup = seen.get(h, '')
    seen.setdefault(h, os.path.relpath(f, base))
    prose = re.sub(r'```[\s\S]*?```', '', d)
    prose = re.sub(r'<[^>]+>', '', prose)
    prose_lines = [l for l in prose.splitlines() if l.strip()]
    prose = '\n'.join(prose_lines)
    tot += len(d)
    totprose += len(prose)
    print(f'{len(d):7d} {len(prose):7d}  {"DUP:"+dup if dup else "":16s} {os.path.relpath(f, base)}')
print('TOTAL', tot, 'PROSE', totprose, 'FILES', len(files), 'UNIQUE', len(seen))
