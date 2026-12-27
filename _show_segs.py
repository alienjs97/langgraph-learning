import json, sys
s = json.load(open('D:/WorkSpace/WorkBuddy/langgraph-learning/_build/segments.json', encoding='utf-8'))
keys = sys.argv[1:]
if not keys:
    print('\n'.join(f'{k}: {len(v)} segs, {sum(len(x["en"]) for x in v)} chars' for k, v in s.items()))
else:
    for k in keys:
        print(f'=== {k} ===')
        for x in s[k]:
            print(f'{x["id"]}|{x["en"]}')
