import os, re, json, html, glob, hashlib, sys

BASE = 'D:/WorkSpace/WorkBuddy/langgraph-learning'
RAW = BASE + '/_raw_md'
BUILD = BASE + '/_build'
SITE = BASE + '/docs-zh'
os.makedirs(BUILD, exist_ok=True)
os.makedirs(SITE, exist_ok=True)

# ---------- inline tokenization ----------

TOKEN_RE = re.compile(
    r'(!\[[^\]]*\]\([^)]*\)|\[[^\]]*\]\([^)]+\)|`[^`]+`|<https?://[^>]+>|<[^>]+>)'
)

def tokenize(line):
    tokens = []
    def repl(m):
        t = m.group(0)
        tokens.append(t)
        return f'⟦{len(tokens)-1}⟧'
    return TOKEN_RE.sub(repl, line), tokens

def detokenize(text, tokens):
    for i, t in enumerate(tokens):
        text = text.replace(f'⟦{i}⟧', t)
    return text

def strip_frontmatter(text):
    if text.startswith('---\n'):
        end = text.find('\n---\n', 4)
        if end != -1:
            text = text[end + 5:]
    text = text.lstrip('\n')
    text = re.sub(r'^> ## Documentation Index\n(?:>.*\n?)*', '', text, count=1)
    text = re.sub(r'\n\*\*\*\n+\[Connect these docs\].*$', '\n', text, flags=re.S)
    return text.lstrip('\n')

def is_structural(line):
    s = line.strip()
    if not s:
        return True
    if re.fullmatch(r'\|[\s:|\-]+\|', s):      # table separator
        return True
    if s in ('---', '***', '___'):
        return True
    if re.fullmatch(r'\d+\.', s):
        return True
    return False

def prepare():
    files = sorted(glob.glob(RAW + '/**/*.md', recursive=True))
    segments = {}
    pages = {}
    for f in files:
        key = os.path.relpath(f, RAW).replace('\\', '/')[:-3]
        text = strip_frontmatter(open(f, encoding='utf-8').read())
        lines = text.split('\n')
        out = []
        in_fence = False
        in_quote_fence = False
        segs = []
        sid = 0
        for line in lines:
            stripped = line.lstrip()
            if stripped.startswith('```'):
                in_fence = not in_fence
                out.append(('raw', line))
                continue
            if stripped.startswith('>'):
                q = re.sub(r'^(?:>\s*)+', '', stripped)
                if q.startswith('```'):
                    in_quote_fence = not in_quote_fence
                    out.append(('raw', line))
                    continue
                if in_quote_fence:
                    out.append(('raw', line))
                    continue
            else:
                in_quote_fence = False
            if in_fence or is_structural(line):
                out.append(('raw', line))
                continue
            # admonition header lines like > [!NOTE]
            if re.match(r'^\s*>\s*\[![A-Z]+\]\s*$', line):
                out.append(('raw', line))
                continue
            # lines that are purely tokens
            t, toks = tokenize(line)
            if t.strip() and re.fullmatch(r'(?:⟦\d+⟧|\s|[\W_])*', t) and not re.search(r'[A-Za-z]{2,}', t):
                out.append(('raw', line))
                continue
            if t.strip():
                sid += 1
                seg_id = f'S{sid:03d}'
                out.append(('seg', seg_id))
                segs.append({'id': seg_id, 'en': t.strip(), 'tokens': toks, 'raw': line})
            else:
                out.append(('raw', line))
        pages[key] = out
        segments[key] = segs
    json.dump(pages, open(BUILD + '/pages.json', 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(segments, open(BUILD + '/segments.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    n = sum(len(v) for v in segments.values())
    chars = sum(len(s['en']) for v in segments.values() for s in v)
    print('pages', len(pages), 'segments', n, 'chars', chars)
    return pages, segments

# ---------- Markdown -> HTML ----------

def convert_links(md, key):
    # rewrite links to .md/.md#anchor into local .html links
    def repl(m):
        label, url = m.group(1), m.group(2)
        if 'docs.langchain.com/oss/python/langgraph/' in url:
            rel = url.split('docs.langchain.com/oss/python/langgraph/', 1)[1]
            if rel.endswith('.md') or '.md#' in rel:
                rel = rel.replace('.md', '.html')
                depth = key.count('/')
                prefix = '../' * depth if depth else ''
                return f'[{label}]({prefix}{rel})'
        return m.group(0)
    return re.sub(r'\[([^\]]*)\]\(([^)]+)\)', repl, md)

def inline_html(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', s)
    s = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>', s)
    s = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', lambda m: f'<img src="{html.escape(m.group(2), quote=True)}" alt="{m.group(1)}" loading="lazy">', s)
    return s

def md_to_html(md):
    lines = md.split('\n')
    out = []
    i = 0
    in_code = False
    code_lang = ''
    code_lines = []
    in_ul = in_ol = False
    in_table = False
    quote_lines = []
    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul: out.append('</ul>'); in_ul = False
        if in_ol: out.append('</ol>'); in_ol = False
    def close_table():
        nonlocal in_table
        if in_table: out.append('</tbody></table></div>'); in_table = False
    def flush_quote():
        nonlocal quote_lines
        if not quote_lines: return
        typ = 'note'
        body = []
        m = re.match(r'^\[!(\w+)\]', quote_lines[0].strip())
        if m:
            typ = m.group(1).lower()
            body = quote_lines[1:]
        else:
            body = quote_lines
        txt = '<br>'.join(inline_html(x.strip().lstrip('>').strip()) for x in body if x.strip().lstrip('>').strip())
        out.append(f'<div class="callout callout-{typ}"><div class="callout-title">{typ.upper()}</div><div class="callout-body">{txt}</div></div>')
        quote_lines = []
    while i < len(lines):
        line = lines[i]
        if line.lstrip().startswith('```'):
            close_lists(); close_table(); flush_quote()
            if not in_code:
                in_code = True
                code_lang = line.strip()[3:].strip().split(' ')[0] or 'text'
                code_lines = []
            else:
                in_code = False
                code = html.escape('\n'.join(code_lines))
                out.append(f'<div class="code-wrap"><div class="code-head"><span>{html.escape(code_lang)}</span><button class="copy-btn" type="button">复制</button></div><pre><code class="language-{html.escape(code_lang)}">{code}</code></pre></div>')
            i += 1; continue
        if in_code:
            code_lines.append(line); i += 1; continue
        if line.startswith('>'):
            close_lists(); close_table()
            quote_lines.append(line)
            i += 1; continue
        else:
            flush_quote()
        if not line.strip():
            close_lists(); close_table(); i += 1; continue
        # table
        if line.strip().startswith('|') and line.strip().endswith('|'):
            close_lists()
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if not in_table:
                out.append('<div class="table-wrap"><table><thead><tr>' + ''.join(f'<th>{inline_html(c)}</th>' for c in cells) + '</tr></thead><tbody>')
                in_table = True
            else:
                out.append('<tr>' + ''.join(f'<td>{inline_html(c)}</td>' for c in cells) + '</tr>')
            i += 1; continue
        else:
            close_table()
        m = re.match(r'^(#{1,6})\s+(.*)$', line)
        if m:
            close_lists()
            lvl = len(m.group(1))
            title = m.group(2).strip()
            anchor = re.sub(r'[^\w\u4e00-\u9fff\- ]', '', title.lower()).strip().replace(' ', '-')
            out.append(f'<h{lvl} id="{anchor}">{inline_html(title)}</h{lvl}>')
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
        # paragraph (join continuation lines)
        para = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(('```', '>', '#', '|', '- ', '* ', '+ ')) and not re.match(r'^\s*\d+\.\s+', lines[i]):
            para.append(lines[i].strip()); i += 1
        out.append('<p>' + inline_html(' '.join(para)) + '</p>')
    close_lists(); close_table(); flush_quote()
    if in_code:
        out.append('<pre><code>' + html.escape('\n'.join(code_lines)) + '</code></pre>')
    return '\n'.join(out)

def assemble(key, pages, segments, trans):
    lines = []
    for kind, val in pages[key]:
        if kind == 'raw':
            lines.append(val)
        else:
            seg = next(s for s in segments[key] if s['id'] == val)
            zh = trans.get(f'{key}:{val}')
            text = detokenize(zh, seg['tokens']) if zh else seg['raw']
            lines.append(text)
    md = '\n'.join(lines)
    return convert_links(md, key)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'prepare':
        prepare()
