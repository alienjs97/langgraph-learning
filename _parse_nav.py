import re, json
d = open('D:/WorkSpace/WorkBuddy/langgraph-learning/_overview.html', encoding='utf-8').read()
# extract the sidebar region
start = d.find('sidebar-nav-group-divider')
end = d.find('</aside>', start)
side = d[start:end if end > 0 else start + 200000]
parts = re.split(r'<div class="sidebar-group-header[^>]*>.*?<h3[^>]*><span>(.*?)</span></h3>', side, flags=re.S)
nav = []
for i in range(1, len(parts), 2):
    group = re.sub(r'<[^>]+>', '', parts[i])
    block = parts[i + 1] if i + 1 < len(parts) else ''
    items = re.findall(r'data-title="([^"]+)"[^>]*>\s*<a href="([^"]+)"', block)
    if not items:
        items = re.findall(r'<a href="([^"]+)"[^>]*>', block)
    nav.append({'group': group, 'items': [{'title': t, 'url': u} for t, u in items]})
print(json.dumps(nav, ensure_ascii=False, indent=1))
open('D:/WorkSpace/WorkBuddy/langgraph-learning/_nav.json', 'w', encoding='utf-8').write(json.dumps(nav, ensure_ascii=False, indent=1))
