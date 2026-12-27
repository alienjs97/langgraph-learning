import os, re, json, html, glob, sys
sys.path.insert(0, 'D:/WorkSpace/WorkBuddy/langgraph-learning')
from _pipeline import assemble, BASE, SITE

BUILD = BASE + '/_build'
TR = BUILD + '/tr'
ASSET = SITE + '/assets'
os.makedirs(ASSET, exist_ok=True)

pages = json.load(open(BUILD + '/pages.json', encoding='utf-8'))
segments = json.load(open(BUILD + '/segments.json', encoding='utf-8'))
translations = {}
for f in glob.glob(TR + '/**/*.json', recursive=True):
    k = os.path.relpath(f, TR).replace('\\', '/')[:-5]
    translations[k] = json.load(open(f, encoding='utf-8'))

# page key -> href from the site root
PAGE_FILES = {k: k + '.html' for k in pages}

GROUP_ZH = {
    'Get started': '快速开始',
    'Capabilities': '核心能力',
    'Patterns': '模式与实践',
    'Build with the Graph API': '使用 Graph API 构建',
    'Deployment': '部署',
    'Frontend': '前端',
    'Advanced': '高级主题',
}

EXTRA_GROUP = '更多参考与错误码'

nav = json.load(open(BASE + '/_nav.json', encoding='utf-8'))

def nav_key(url):
    u = url.strip()
    if u.startswith('https://docs.langchain.com/oss/python/langgraph/'):
        rel = u[len('https://docs.langchain.com/oss/python/langgraph/'):]
        rel = rel.split('#')[0].rstrip('/')
        if rel.endswith('.md'):
            rel = rel[:-3]
        return rel or None
    if u.startswith('/oss/python/langgraph/'):
        rel = u[len('/oss/python/langgraph/'):]
        rel = rel.split('#')[0].rstrip('/')
        return rel or None
    return None

# build ordered nav groups with local keys
nav_groups = []
used = set()
for g in nav:
    items = []
    for it in g['items']:
        k = nav_key(it['url'])
        if k and k in PAGE_FILES and k not in used:
            used.add(k)
            items.append((k, it['title']))
        elif 'releases/changelog' in it['url'] and 'changelog' in PAGE_FILES and 'changelog' not in used:
            used.add('changelog')
            items.append(('changelog', 'Changelog'))
    if items:
        nav_groups.append((GROUP_ZH.get(g['group'], g['group']), items))

extra = sorted(k for k in PAGE_FILES if k not in used)
if extra:
    nav_groups.append((EXTRA_GROUP, [(k, k) for k in extra]))

# ---------- markdown post-processing ----------

def local_href(md, key):
    """Rewrite links to pages we bundled into relative local .html links."""
    depth = key.count('/')
    prefix = '../' * depth if depth else ''
    def repl(m):
        label, url = m.group(1), m.group(2)
        # anchor-only
        if url.startswith('#'):
            return m.group(0)
        # strip .md and query
        clean = url.split('#')[0].split('?')[0]
        anchor = '#' + url.split('#', 1)[1] if '#' in url else ''
        target = None
        m_same = re.match(r'^https?://docs\.langchain\.com/oss/python/langgraph/(.+?)(?:\.md)?$', clean)
        if m_same:
            cand = m_same.group(1).rstrip('/')
            if cand in PAGE_FILES:
                target = PAGE_FILES[cand]
        else:
            cand = clean.rstrip('/').split('/')[-1]
            if cand.endswith('.md'):
                cand = cand[:-3]
            if cand in PAGE_FILES:
                target = PAGE_FILES[cand]
        if target:
            return f'[{label}]({prefix}{target}{anchor})'
        return m.group(0)
    return re.sub(r'\[([^\]]*)\]\(([^)]+)\)', repl, md)

LABEL_ZH = {
 'memory': '记忆', 'Memory': '记忆', 'short-term memory': '短期记忆', 'long-term memory': '长期记忆',
 'Add short-term memory': '添加短期记忆', 'Add long-term memory': '添加长期记忆',
 'state': '状态', 'State': '状态', 'persistence': '持久化', 'Persistence': '持久化',
 'Checkpointers': '检查点保存器', 'checkpointer': '检查点保存器', 'Checkpointer': '检查点保存器',
 'Stores': '存储', 'store': '存储', 'Store': '存储',
 'Streaming': '流式输出', 'streaming': '流式输出', 'Interrupts': '中断', 'interrupt': '中断',
 'Time travel': '时光回溯', 'Subgraphs': '子图', 'subgraphs': '子图', 'subgraph': '子图',
 'Graph API': '图 API', 'Functional API': '函数式 API', 'overview': '概览', 'Overview': '概览',
 'Quickstart': '快速入门', 'Deploy': '部署', 'Deployment': '部署', 'Local server': '本地服务器',
 'Test': '测试', 'Nodes': '节点', 'Edges': '边', 'Reducers': '归约器', 'reducer': '归约器',
 'MessagesState': 'MessagesState', 'Trim messages': '裁剪消息', 'Delete messages': '删除消息',
 'Summarize messages': '摘要消息', 'Manage checkpoints': '管理检查点',
 'Use in production': '在生产环境中使用', 'Use in subgraphs': '在子图中使用',
 'Use semantic search': '使用语义搜索', 'Setup': '环境准备', 'Sync': '同步', 'Async': '异步',
 'Features': '功能特性', 'Breaking changes': '破坏性变更', 'Migrating': '迁移',
 'Custom data': '自定义数据', 'Event streaming': '事件流式输出',
 'Fault tolerance': '容错', 'Graceful shutdown': '优雅关闭', 'Timeouts': '超时',
 'Node-level error handlers': '节点级错误处理器', 'Human-in-the-loop': '人在回路',
 'LangSmith Studio': 'LangSmith Studio', 'LangSmith Observability': 'LangSmith 可观测性',
 'Build a chat UI': '构建聊天 UI', 'Backward compatibility': '向后兼容性',
 'Application structure': '应用结构', 'Build checklist': '构建清单',
 'Define and update state': '定义与更新状态', 'Control flow': '控制流',
 'Send and Command': 'Send 与 Command', 'Configure nodes': '配置节点',
 'Visualize your graph': '图可视化', 'Runtime': '运行时',
 'Workflows and agents': '工作流与智能体', 'Case studies': '案例研究',
 'Graph execution': '图执行', 'Custom stream channels': '自定义流通道',
 'Determinism': '确定性', 'Elicitation': '信息请求（elicitation）', 'Authentication': '认证',
 'Tool metadata': '工具元数据', 'Type inference': '类型推断',
 'Read the response schema': '读取响应 schema', 'Correct an invalid answer': '更正无效应答',
 'Pause once per tool call': '每次工具调用暂停一次', 'human-in-the-loop overview': '人在回路概览',
 'MCP overview': 'MCP 概览', 'Related': '相关',
}

def translate_link_labels(md):
    def repl(m):
        label, url = m.group(1), m.group(2)
        if label in LABEL_ZH and not label.startswith('`'):
            return f'[{LABEL_ZH[label]}]({url})'
        return m.group(0)
    return re.sub(r'\[([^\]]+)\]\(([^)]+)\)', repl, md)

def make_anchor(title, used):
    a = re.sub(r'[^\w\u4e00-\u9fff\- ]', '', title.lower()).strip().replace(' ', '-')
    if not a: a = 'section'
    if a in used:
        used[a] += 1
        a = f'{a}-{used[a]}'
    else:
        used[a] = 0
    return a

def build_anchor_map(en_md, zh_md):
    en_h = re.findall(r'^#{1,6}\s+(.+)$', en_md, re.M)
    zh_h = re.findall(r'^#{1,6}\s+(.+)$', zh_md, re.M)
    if len(en_h) != len(zh_h):
        return {}
    u_en, u_zh = {}, {}
    mapping = {}
    for e, z in zip(en_h, zh_h):
        ea = make_anchor(e.strip(), u_en)
        za = make_anchor(z.strip(), u_zh)
        mapping[ea] = za
    return mapping

ANCHOR_FIX = {
    'configuration-file-concepts': '配置文件',
    'pending-writes': '检查点checkpoints',
    'async': '自定义数据',
}

def fix_anchors(md, amap):
    if not amap: return md
    def repl(m):
        a = m.group(1)
        a = amap.get(a, ANCHOR_FIX.get(a, a))
        return '](#' + a + ')'
    return re.sub(r'\]\(#([^)]+)\)', repl, md)

def clean_inline(s):
    s = s.replace('\\&', '&').replace('\\[', '[').replace('\\]', ']').replace('\\_', '_')
    return s

def inline_html(s):
    s = clean_inline(s)
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', s)
    s = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)',
               lambda m: f'<img src="{html.escape(m.group(2), quote=True)}" alt="{html.escape(m.group(1), quote=True)}" loading="lazy">', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: render_link(m.group(1), m.group(2)), s)
    return s

def render_link(label, url):
    ext = url.startswith(('http://', 'https://'))
    attrs = ' target="_blank" rel="noopener noreferrer"' if ext else ''
    return f'<a href="{html.escape(url, quote=True)}"{attrs}>{label}</a>'

def code_block(lang, code_lines):
    code = html.escape('\n'.join(code_lines))
    return (f'<div class="code-wrap"><div class="code-head"><span>{html.escape(lang)}</span>'
            f'<button class="copy-btn" type="button">复制</button></div>'
            f'<pre><code class="language-{html.escape(lang)}">{code}</code></pre></div>')

def render_md(md):
    lines = md.split('\n')
    out = []
    i = 0
    in_code = False
    code_lang = ''
    code_lines = []
    in_ul = in_ol = False
    in_table = False
    used_ids = {}
    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul: out.append('</ul>'); in_ul = False
        if in_ol: out.append('</ol>'); in_ol = False
    def close_table():
        nonlocal in_table
        if in_table: out.append('</tbody></table></div>'); in_table = False
    def anchor_id(title):
        a = re.sub(r'[^\w\u4e00-\u9fff\- ]', '', title.lower()).strip().replace(' ', '-')
        if not a: a = 'section'
        if a in used_ids:
            used_ids[a] += 1
            a = f'{a}-{used_ids[a]}'
        else:
            used_ids[a] = 0
        return a

    def render_quote(block):
        """Render a contiguous block of '>' lines, supporting accordions, tabs, callouts and nested code fences."""
        # strip single leading '> '
        body = []
        for ln in block:
            body.append(re.sub(r'^(?:\s*>\s*)+', '', ln))
        acc_open = False
        callout_open = False
        buf = []
        def flush_buf():
            nonlocal buf
            txt = '<br>'.join(inline_html(x.strip()) for x in buf if x.strip())
            if txt:
                if acc_open:
                    out.append(f'<div class="accordion-body">{txt}</div>')
                elif callout_open:
                    out.append(f'<div class="callout-body">{txt}</div>')
                else:
                    out.append(f'<div class="callout callout-note"><div class="callout-body">{txt}</div></div>')
            buf = []
        j = 0
        while j < len(body):
            ln = body[j]
            st = ln.strip()
            m_acc = re.match(r'^\[accordion\]\s*(.*)$', st)
            if m_acc:
                flush_buf()
                if acc_open: out.append('</details>')
                if callout_open: out.append('</div>'); callout_open = False
                out.append(f'<details class="accordion" open><summary>{inline_html(m_acc.group(1))}</summary>')
                acc_open = True
                j += 1
                continue
            m_tab = re.match(r'^\[tab\]\s*(.*)$', st)
            if m_tab:
                flush_buf()
                out.append(f'<div class="tab-label">{inline_html(m_tab.group(1))}</div>')
                j += 1
                continue
            m_call = re.match(r'^\[!(\w+)\]\s*(.*)$', st)
            if m_call:
                flush_buf()
                typ = m_call.group(1).lower()
                out.append(f'<div class="callout callout-{typ}"><div class="callout-title">{typ.upper()}</div>')
                callout_open = True
                j += 1
                continue
            if st.startswith('```'):
                flush_buf()
                lang = st[3:].strip().split(' ')[0] or 'text'
                cl = []
                j += 1
                while j < len(body) and not body[j].strip().startswith('```'):
                    cl.append(body[j]); j += 1
                j += 1
                out.append(code_block(lang, cl))
                continue
            buf.append(ln)
            j += 1
        flush_buf()
        if callout_open: out.append('</div>')
        if acc_open: out.append('</details>')

    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith('```'):
            close_lists(); close_table()
            if not in_code:
                in_code = True
                code_lang = line.strip()[3:].strip().split(' ')[0] or 'text'
                code_lines = []
            else:
                in_code = False
                out.append(code_block(code_lang, code_lines))
            i += 1; continue
        if in_code:
            code_lines.append(line); i += 1; continue
        if line.lstrip().startswith('>'):
            close_lists(); close_table()
            q = []
            while i < len(lines) and lines[i].lstrip().startswith('>'):
                q.append(lines[i]); i += 1
            render_quote(q)
            continue
        if not line.strip():
            close_lists(); close_table(); i += 1; continue
        st = line.strip()
        if st.startswith('|') and st.endswith('|'):
            close_lists()
            cells = [c.strip() for c in st.strip('|').split('|')]
            if not in_table:
                out.append('<div class="table-wrap"><table><thead><tr>' + ''.join(f'<th>{inline_html(c)}</th>' for c in cells) + '</tr></thead><tbody>')
                in_table = True
            elif not re.fullmatch(r'[\s:|\-]+', st):
                out.append('<tr>' + ''.join(f'<td>{inline_html(c)}</td>' for c in cells) + '</tr>')
            i += 1; continue
        else:
            close_table()
        m = re.match(r'^(#{1,6})\s+(.*)$', line)
        if m:
            close_lists()
            lvl = len(m.group(1))
            title = m.group(2).strip()
            out.append(f'<h{lvl} id="{anchor_id(title)}">{inline_html(title)}</h{lvl}>')
            i += 1; continue
        m = re.match(r'^\s*[-*+]\s+(.*)$', line)
        if m:
            if in_ol: out.append('</ol>'); in_ol = False
            if not in_ul: out.append('<ul>'); in_ul = True
            out.append(f'<li>{inline_html(m.group(1))}</li>')
            i += 1; continue
        m = re.match(r'^\s*\d+\.\s+(.*)$', line)
        if m:
            if in_ul: out.append('</ul>'); in_ul = False
            if not in_ol: out.append('<ol>'); in_ol = True
            out.append(f'<li>{inline_html(m.group(1))}</li>')
            i += 1; continue
        close_lists()
        para = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(('```', '>', '#', '|', '- ', '* ', '+ ')) and not re.match(r'^\s*\d+\.\s+', lines[i]):
            para.append(lines[i].strip()); i += 1
        out.append('<p>' + inline_html(' '.join(para)) + '</p>')
    close_lists(); close_table()
    if in_code:
        out.append('<pre><code>' + html.escape('\n'.join(code_lines)) + '</code></pre>')
    return '\n'.join(out), used_ids

# ---------- page chrome ----------

def sidebar_html(active_key, depth):
    prefix = '../' * depth if depth else ''
    parts = ['<nav class="sidebar" aria-label="文档目录">', '<div class="sidebar-brand"><a href="' + prefix + 'index.html">LangGraph 中文文档</a><span class="brand-sub">官方文档翻译版</span></div>']
    for gname, items in nav_groups:
        parts.append(f'<div class="nav-group"><div class="nav-group-title">{html.escape(gname)}</div><ul>')
        for k, title in items:
            cls = ' class="active"' if k == active_key else ''
            parts.append(f'<li><a{cls} href="{prefix}{PAGE_FILES[k]}">{html.escape(title)}</a></li>')
        parts.append('</ul></div>')
    parts.append('</nav>')
    return '\n'.join(parts)

def extract_toc(body):
    return [(int(m.group(1)), m.group(2), m.group(3)) for m in re.finditer(r'<h([1-6]) id="([^"]+)">(.*?)</h\1>', body)]

def page_shell(title, body, active_key, key, toc):
    depth = key.count('/')
    prefix = '../' * depth if depth else ''
    # prev / next
    flat = [k for _, items in nav_groups for k, _ in items]
    idx = flat.index(key) if key in flat else -1
    prev_link = next_link = ''
    if idx > 0:
        pk = flat[idx - 1]
        ptitle = next(t for _, items in nav_groups for k, t in items if k == pk)
        prev_link = f'<a class="pager-link" href="{prefix}{PAGE_FILES[pk]}"><span>← 上一篇</span><strong>{html.escape(ptitle)}</strong></a>'
    if 0 <= idx < len(flat) - 1:
        nk = flat[idx + 1]
        ntitle = next(t for _, items in nav_groups for k, t in items if k == nk)
        next_link = f'<a class="pager-link next" href="{prefix}{PAGE_FILES[nk]}"><span>下一篇 →</span><strong>{html.escape(ntitle)}</strong></a>'
    toc_html = ''
    if toc:
        toc_items = ''.join(f'<li class="toc-l{lvl}"><a href="#{hid}">{label}</a></li>' for lvl, hid, label in toc if lvl in (2, 3))
        if toc_items:
            toc_html = f'<aside class="toc"><div class="toc-title">本页目录</div><ul>{toc_items}</ul></aside>'
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · LangGraph 中文文档</title>
<link rel="stylesheet" href="{prefix}assets/style.css">
</head>
<body>
<div class="layout">
{sidebar_html(active_key, depth)}
<div class="main-col">
<header class="topbar">
<button class="menu-btn" id="menu-btn" type="button" aria-label="打开目录">☰</button>
<div class="search-box"><input id="search-input" type="search" placeholder="搜索文档（按 / 聚焦）" autocomplete="off"><div id="search-results" class="search-results"></div></div>
<a class="topbar-link" href="{prefix}index.html">首页</a>
</header>
<div class="content-row">
<main class="content">
<div class="breadcrumb"><a href="{prefix}index.html">首页</a> / <span>{html.escape(title)}</span></div>
<article>{body}</article>
<div class="pager">{prev_link}{next_link}</div>
</main>
{toc_html}
</div>
</div>
</div>
<script src="{prefix}assets/site.js" defer></script>
</body>
</html>'''

# ---------- build ----------

def build():
    rendered = {}
    search_docs = []
    for key in sorted(pages):
        tr = {f'{key}:{sid}': val for sid, val in translations.get(key, {}).items()}
        en_md = assemble(key, pages, segments, {})
        md = assemble(key, pages, segments, tr)
        md = translate_link_labels(md)
        md = fix_anchors(md, build_anchor_map(en_md, md))
        md = local_href(md, key)
        body, ids = render_md(md)
        m = re.search(r'<h1[^>]*>(.*?)</h1>', body)
        title = re.sub(r'<[^>]+>', '', m.group(1)) if m else key
        rendered[key] = (title, body)
        plain = re.sub(r'<[^>]+>', ' ', body)
        plain = html.unescape(plain)
        plain = re.sub(r'\s+', ' ', plain).strip()
        search_docs.append({'title': title, 'url': PAGE_FILES[key], 'text': plain[:1200]})
        toc = extract_toc(body)
        outpath = os.path.join(SITE, key + '.html')
        os.makedirs(os.path.dirname(outpath), exist_ok=True)
        open(outpath, 'w', encoding='utf-8').write(page_shell(title, body, key, key, toc))
    json.dump(search_docs, open(ASSET + '/search-index.json', 'w', encoding='utf-8'), ensure_ascii=False)
    write_index()
    write_assets()
    print('generated', len(rendered), 'pages + index.html')

def write_index():
    cards = []
    for gname, items in nav_groups:
        lis = ''.join(f'<li><a href="{PAGE_FILES[k]}">{html.escape(t)}</a></li>' for k, t in items)
        cards.append(f'<section class="home-group"><h2>{html.escape(gname)}</h2><ul>{lis}</ul></section>')
    index_body = f'''
<div class="home-hero">
<div class="hero-tag">LangGraph · 官方文档中文版</div>
<h1>从零开始学习 LangGraph</h1>
<p>本站点基于 LangChain 官方文档最新版本的 Python 版 LangGraph 文档完整翻译生成，共 {len(pages)} 篇页面，可离线浏览。内容覆盖快速开始、持久化与记忆、流式输出、人在回路、子图、Graph API、部署、前端与错误码。</p>
<div class="hero-actions"><a class="btn primary" href="{PAGE_FILES.get('quickstart','overview.html')}">快速开始</a><a class="btn" href="{PAGE_FILES.get('overview','index.html')}">概览</a><a class="btn" href="{PAGE_FILES.get('add-memory','index.html')}">记忆与持久化</a></div>
</div>
<div class="home-grid">{''.join(cards)}</div>
'''
    open(SITE + '/index.html', 'w', encoding='utf-8').write(page_shell('LangGraph 中文文档', index_body, '', 'index', []))

def write_assets():
    css = r'''
:root{--bg:#ffffff;--bg-soft:#f7f8fa;--bg-code:#f4f6f9;--fg:#1a2230;--fg-muted:#5b6675;--border:#e4e8ee;--accent:#2563eb;--accent-soft:#eff6ff;--callout:#f0f7ff;--callout-border:#93c5fd;--warn:#fffbeb;--warn-border:#fcd34d;--danger:#fef2f2;--danger-border:#fca5a5;--ok:#f0fdf4;--ok-border:#86efac;--sidebar:270px;--toc:220px}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.75 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.layout{display:flex;min-height:100vh}
.sidebar{width:var(--sidebar);flex:0 0 var(--sidebar);background:var(--bg-soft);border-right:1px solid var(--border);height:100vh;position:sticky;top:0;overflow-y:auto;padding:18px 14px 40px}
.sidebar-brand{padding:4px 10px 18px;border-bottom:1px solid var(--border);margin-bottom:14px;display:flex;flex-direction:column}
.sidebar-brand a{font-size:17px;font-weight:700;color:var(--fg)}
.brand-sub{font-size:12px;color:var(--fg-muted);margin-top:2px}
.nav-group{margin-bottom:18px}
.nav-group-title{font-size:11px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--fg-muted);padding:0 10px;margin-bottom:6px}
.sidebar ul{list-style:none;padding:0;margin:0}
.sidebar li a{display:block;padding:5px 10px;border-radius:6px;color:var(--fg);font-size:13.5px;line-height:1.45}
.sidebar li a:hover{background:#e9eef5;text-decoration:none}
.sidebar li a.active{background:var(--accent-soft);color:var(--accent);font-weight:600}
.main-col{flex:1;min-width:0;display:flex;flex-direction:column}
.topbar{height:56px;border-bottom:1px solid var(--border);display:flex;align-items:center;gap:14px;padding:0 24px;position:sticky;top:0;background:rgba(255,255,255,.95);backdrop-filter:blur(6px);z-index:20}
.menu-btn{display:none;border:1px solid var(--border);background:var(--bg);border-radius:6px;padding:4px 10px;cursor:pointer;font-size:16px}
.search-box{position:relative;flex:1;max-width:420px}
.search-box input{width:100%;padding:7px 12px;border:1px solid var(--border);border-radius:8px;font-size:13.5px;background:var(--bg-soft);color:var(--fg);outline:none}
.search-box input:focus{border-color:var(--accent);background:var(--bg)}
.search-results{position:absolute;top:calc(100% + 6px);left:0;right:0;background:var(--bg);border:1px solid var(--border);border-radius:10px;box-shadow:0 10px 30px rgba(15,23,42,.12);max-height:360px;overflow-y:auto;display:none;z-index:30}
.search-results.show{display:block}
.search-results a{display:block;padding:9px 12px;color:var(--fg);border-bottom:1px solid var(--border)}
.search-results a:last-child{border-bottom:0}
.search-results a:hover{background:var(--accent-soft);text-decoration:none}
.search-results .sr-title{font-weight:600;font-size:13.5px}
.search-results .sr-snip{font-size:12px;color:var(--fg-muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.topbar-link{font-size:13px;color:var(--fg-muted)}
.content-row{display:flex;gap:28px;padding:0 32px 60px;max-width:1500px;width:100%;margin:0 auto}
.content{flex:1;min-width:0;padding-top:24px}
.breadcrumb{font-size:12.5px;color:var(--fg-muted);margin-bottom:18px}
.breadcrumb span{color:var(--fg)}
article h1{font-size:30px;line-height:1.3;margin:0 0 18px;padding-bottom:12px;border-bottom:1px solid var(--border)}
article h2{font-size:22px;margin:34px 0 12px;padding-top:6px}
article h3{font-size:18px;margin:26px 0 10px}
article h4{font-size:15.5px;margin:20px 0 8px}
article p{margin:0 0 14px}
article ul,article ol{padding-left:24px;margin:0 0 14px}
article li{margin:4px 0}
article code{font-family:ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace;font-size:.88em;background:var(--bg-code);padding:1px 5px;border-radius:4px;color:#b42318}
pre code{background:transparent;color:inherit;padding:0;font-size:13px}
.code-wrap{margin:14px 0 18px;border:1px solid var(--border);border-radius:10px;overflow:hidden;background:var(--bg-code)}
.code-head{display:flex;justify-content:space-between;align-items:center;padding:6px 12px;background:#eaeef4;border-bottom:1px solid var(--border);font-size:11.5px;color:var(--fg-muted);font-family:ui-monospace,monospace}
.copy-btn{border:1px solid var(--border);background:var(--bg);border-radius:5px;padding:2px 9px;font-size:11.5px;cursor:pointer;color:var(--fg)}
.copy-btn:hover{border-color:var(--accent);color:var(--accent)}
.code-wrap pre{margin:0;padding:14px 16px;overflow-x:auto;line-height:1.6}
.table-wrap{overflow-x:auto;margin:14px 0 18px;border:1px solid var(--border);border-radius:8px}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{padding:8px 12px;text-align:left;border-bottom:1px solid var(--border);vertical-align:top}
th{background:var(--bg-soft);font-weight:600}
tr:last-child td{border-bottom:0}
.callout{border:1px solid var(--callout-border);background:var(--callout);border-radius:8px;padding:10px 14px;margin:14px 0;font-size:14px}
.callout-title{font-size:11px;font-weight:700;letter-spacing:.05em;color:var(--accent);margin-bottom:4px}
.callout-warning,.callout-caution{border-color:var(--warn-border);background:var(--warn)}
.callout-danger{border-color:var(--danger-border);background:var(--danger)}
.callout-tip{border-color:var(--ok-border);background:var(--ok)}
.callout-body p{margin:0}
.accordion{border:1px solid var(--border);border-radius:8px;margin:12px 0;background:var(--bg-soft)}
.accordion summary{cursor:pointer;padding:8px 14px;font-weight:600;font-size:14px;list-style:none}
.accordion summary::before{content:"▸ ";color:var(--accent)}
.accordion[open] summary::before{content:"▾ "}
.accordion-body{padding:0 14px 10px}
.tab-label{font-size:12px;font-weight:700;color:var(--fg-muted);margin:12px 0 6px;padding:2px 8px;background:#e9eef5;display:inline-block;border-radius:4px}
.pager{display:flex;gap:12px;margin-top:42px;padding-top:18px;border-top:1px solid var(--border)}
.pager-link{flex:1;border:1px solid var(--border);border-radius:8px;padding:10px 14px;display:flex;flex-direction:column;color:var(--fg)}
.pager-link span{font-size:11.5px;color:var(--fg-muted)}
.pager-link strong{font-size:14px;margin-top:2px}
.pager-link.next{text-align:right}
.pager-link:hover{border-color:var(--accent);text-decoration:none;background:var(--accent-soft)}
.toc{width:var(--toc);flex:0 0 var(--toc);position:sticky;top:80px;align-self:flex-start;max-height:calc(100vh - 100px);overflow-y:auto;padding-top:24px;font-size:12.5px}
.toc-title{font-weight:700;color:var(--fg-muted);margin-bottom:8px;text-transform:uppercase;letter-spacing:.04em}
.toc ul{list-style:none;padding:0;margin:0}
.toc li a{display:block;padding:3px 0;color:var(--fg-muted);line-height:1.4}
.toc li a:hover{color:var(--accent)}
.toc .toc-l3{padding-left:12px}
.home-hero{background:linear-gradient(135deg,#eff6ff,#f8fafc);border:1px solid var(--border);border-radius:14px;padding:36px 34px;margin:24px 0 30px}
.hero-tag{display:inline-block;font-size:12px;font-weight:700;color:var(--accent);background:#dbeafe;padding:3px 10px;border-radius:99px;margin-bottom:12px}
.home-hero h1{margin:0 0 10px;font-size:32px;border:0;padding:0}
.home-hero p{max-width:760px;color:var(--fg-muted);margin:0 0 20px}
.hero-actions{display:flex;gap:10px;flex-wrap:wrap}
.btn{display:inline-block;padding:8px 16px;border:1px solid var(--border);border-radius:8px;background:var(--bg);color:var(--fg);font-size:14px;font-weight:600}
.btn.primary{background:var(--accent);color:#fff;border-color:var(--accent)}
.btn:hover{text-decoration:none;opacity:.92}
.home-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:16px}
.home-group{border:1px solid var(--border);border-radius:10px;padding:16px 18px;background:var(--bg)}
.home-group h2{font-size:15px;margin:0 0 10px;padding:0;border:0}
.home-group ul{list-style:none;padding:0;margin:0}
.home-group li{margin:5px 0;font-size:13.5px}
@media(max-width:1100px){.toc{display:none}}
@media(max-width:820px){.sidebar{position:fixed;left:0;top:0;z-index:40;transform:translateX(-100%);transition:transform .2s;box-shadow:8px 0 24px rgba(0,0,0,.08)}.sidebar.open{transform:translateX(0)}.menu-btn{display:block}.content-row{padding:0 18px 40px}.topbar{padding:0 14px}.content{padding-top:18px}}
'''
    js = r'''
document.addEventListener('click', function(e){
  var b = e.target.closest('.copy-btn');
  if(!b) return;
  var pre = b.closest('.code-wrap').querySelector('pre code');
  var txt = pre ? pre.innerText : '';
  if(navigator.clipboard && navigator.clipboard.writeText){
    navigator.clipboard.writeText(txt).then(function(){b.textContent='已复制';setTimeout(function(){b.textContent='复制'},1500)});
  } else {
    var ta=document.createElement('textarea');ta.value=txt;document.body.appendChild(ta);ta.select();document.execCommand('copy');document.body.removeChild(ta);b.textContent='已复制';setTimeout(function(){b.textContent='复制'},1500);
  }
});
var menuBtn=document.getElementById('menu-btn'), sidebar=document.querySelector('.sidebar');
if(menuBtn&&sidebar){menuBtn.addEventListener('click',function(){sidebar.classList.toggle('open')});document.addEventListener('click',function(e){if(!sidebar.contains(e.target)&&!menuBtn.contains(e.target))sidebar.classList.remove('open')});}
var input=document.getElementById('search-input'), box=document.getElementById('search-results'), docs=[];
if(input&&box){
  var prefix = location.pathname.split('/').slice(0,-1).join('/');
  prefix = prefix ? prefix + '/' : '';
  fetch(prefix + 'assets/search-index.json').then(function(r){return r.json()}).then(function(d){docs=d});
  function esc(s){return s.replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function search(){
    var q=input.value.trim().toLowerCase();
    if(!q){box.classList.remove('show');box.innerHTML='';return}
    var hits=docs.filter(function(d){return d.title.toLowerCase().indexOf(q)>=0||d.text.toLowerCase().indexOf(q)>=0}).slice(0,12);
    if(!hits.length){box.innerHTML='<div class="sr-snip" style="padding:10px">没有匹配结果</div>';box.classList.add('show');return}
    box.innerHTML=hits.map(function(d){
      var i=d.text.toLowerCase().indexOf(q);
      var snip=i>=0?d.text.slice(Math.max(0,i-30),i+80):d.text.slice(0,90);
      return '<a href="'+prefix+d.url+'"><div class="sr-title">'+esc(d.title)+'</div><div class="sr-snip">'+esc(snip)+'</div></a>';
    }).join('');
    box.classList.add('show');
  }
  input.addEventListener('input',search);
  document.addEventListener('click',function(e){if(!e.target.closest('.search-box'))box.classList.remove('show')});
  document.addEventListener('keydown',function(e){
    if(e.key==='/'&&document.activeElement!==input&&!/INPUT|TEXTAREA/.test(document.activeElement.tagName)){e.preventDefault();input.focus()}
    if(e.key==='Escape'){input.blur();box.classList.remove('show')}
  });
}
'''
    open(ASSET + '/style.css', 'w', encoding='utf-8').write(css)
    open(ASSET + '/site.js', 'w', encoding='utf-8').write(js)

if __name__ == '__main__':
    build()
