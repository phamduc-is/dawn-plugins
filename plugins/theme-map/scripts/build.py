#!/usr/bin/env python3
"""build.py <workdir> <content.json> <style.json>: ghép khung + dữ liệu + nội dung + giao diện -> <workdir>/out/

Từ chối (mã 1) khi nội dung có số gõ tay, chữ của theme khác, thiếu mục bắt buộc, hay màu khó đọc.
Token dùng trong nội dung: {{n.<khoá trong counts>}}, {{meta.<khoá>}}, {{bp.<tên>}}.
"""
import html, json, os, re, shutil, sys
from urllib.parse import urlsplit

W, CF, SF = map(os.path.abspath, sys.argv[1:4])
D = json.load(open(os.path.join(W, 'data.json')))
raw = open(CF).read()
S = json.load(open(SF))
err = []
C, M = D['counts'], D['meta']
bp = dict(D['bp'])

def tok(m):
    ns, k = m.group(1), m.group(2)
    v = {'n': C, 'meta': M, 'bp': bp}[ns].get(k)
    if v is None:
        err.append(f'token không có: {m.group(0)}')
        return '?'
    return str(v)
TOKEN = re.compile(r'\{\{\s*(n|meta|bp)\.([\w-]+)\s*\}\}')
UNIT = r'(sections?|blocks?|snippets?|settings?|theme blocks?|section blocks?|file|presets?|nhóm|trường|schemes?|biến|template|custom elements?)'
for m in re.finditer(r'(?<![\w#.\-{])(\d+)\s+' + UNIT + r'\b', TOKEN.sub('', raw)):
    err.append(f"số gõ tay: '{m.group(0)}' (dùng token {{{{n.…}}}}, hoặc viết không kèm số)")
for m in re.finditer(r'(\d+)\s*(?:/|trên)\s*(\d+)\s+' + UNIT + r'\b', TOKEN.sub('', raw)):
    err.append(f"tỉ lệ gõ tay: '{m.group(0)}'")
for o in ('Sleek', 'Hyper', 'Pebble', 'Zest', 'Motrix', 'Minimog', 'Megamog'):
    if o != M['name'] and re.search(r'\b%s\b' % o, raw):
        err.append(f'nội dung nhắc theme khác: {o}')
K = json.loads(TOKEN.sub(tok, raw))

need = {'structure', 'theme-settings', 'sections', 'section-blocks', 'snippets', 'js', 'css', 'color-scheme'}
if C['blocks']: need.add('blocks')
if M['site']: need.add('marketing')
kinds = [p['kind'] for p in K['popups']]
KINDS = {'structure', 'theme-settings', 'sections', 'blocks', 'section-blocks', 'snippets', 'js', 'css', 'color-scheme', 'marketing', 'html'}
err += [f'thiếu popup: {k}' for k in sorted(need - set(kinds))]
err += [f'kind lạ: {k}' for k in set(kinds) - KINDS]
err += [f'popup trùng kind: {k}' for k in set(kinds) if k != 'html' and kinds.count(k) > 1]
if 'blocks' in kinds and not C['blocks']: err.append('theme không có theme block, bỏ popup blocks')
if 'marketing' in kinds:
    if not K.get('marketing'): err.append('thiếu content.marketing')
    else:
        for r in K['marketing']['rows']:
            if r['status'] not in ('ok', 'pa', 'no', 'uv'): err.append(f"status lạ: {r['status']}")
            if r['status'] in ('ok', 'pa') and not r.get('files'): err.append(f"marketing thiếu file bằng chứng: {r['claim'][:60]}")
            known = {x['file'] for k in ('sections', 'blocks', 'snippets') for x in D[k]} | {os.path.basename(j['f']) for j in D['js']} | {os.path.basename(c['f']) for c in D['scss']}
            for f in r.get('files') or []:
                b = os.path.basename(f.rstrip('/'))
                if '*' not in f and not f.endswith('/') and re.sub(r'\.liquid$', '', b) not in known and b not in known and not os.path.exists(os.path.join(json.load(open(os.path.join(W, 'source.json')))['theme_dir'], f)):
                    err.append(f"marketing trỏ file không có trong repo: {f}")
fig = {'sections': C['sections'], 'blocks': C['blocks'], 'section-blocks': C['section_blocks'], 'snippets': C['snippets'], 'js': f"{C['js']} file",
       'css': f"{C['scss']} file", 'theme-settings': f"{C['ts_settings']} setting", 'color-scheme': f"{C['scheme_fields']} trường",
       'marketing': f"{len((K.get('marketing') or {}).get('rows', []))} mục"}
seen = set()
for p in K['popups']:
    if not re.fullmatch(r'[a-z][a-z0-9-]*', p['id']) or p['id'] in seen: err.append(f"id popup sai hoặc trùng: {p['id']}")
    seen.add(p['id'])
    p['figure'] = fig.get(p['kind'])
K['figs'] = [[n, l] for n, l in ((C['sections'], 'sections'), (C['blocks'], 'theme blocks'), (C['section_blocks'], 'section blocks'), (C['snippets'], 'snippets'), (C['js'], 'file JS'), (C['scss'], 'file SCSS')) if n]

# ---------- link demo store ----------
demos = json.load(open(os.path.join(W, 'source.json'))).get('demos')  # dev khai trong themes.json thì thắng
if demos is None: demos = K.get('demos')
if not isinstance(demos, list):
    err.append('thiếu content.demos: [{"name","url"}], hoặc [] khi theme chưa có demo store')
    demos = []
urls = set()
for d in demos:
    name, url = (d.get('name'), d.get('url')) if isinstance(d, dict) else (None, None)
    if not isinstance(name, str) or not name.strip() or not isinstance(url, str):
        err.append(f'demo phải có name và url: {d}')
        continue
    u = urlsplit(url)
    if u.scheme != 'https' or not u.hostname or re.search(r'\s', url): err.append(f'link demo phải là https đầy đủ: {url}')
    if u.hostname == 'admin.shopify.com' or u.path.startswith('/admin') or re.search(r'preview_theme_id|preview_key|_ab=|key=', u.query): err.append(f'link demo phải là trang công khai, không phải admin hay preview theme nháp: {url}')
    if url in urls: err.append(f'link demo trùng: {url}')
    urls.add(url)
K.pop('demos', None)
esc = lambda s: html.escape(s, quote=True)

# ---------- giao diện ----------
KEYS = ('bg', 'ink', 'card', 'line', 'soft', 'hot', 'onhot', 'hotink')
def lum(h):
    h = h.lstrip('#')
    h = ''.join(c * 2 for c in h) if len(h) == 3 else h
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * r + .7152 * g + .0722 * b
def ratio(a, b):
    a, b = sorted((lum(a), lum(b)), reverse=True)
    return (a + .05) / (b + .05)
col = S['colors']
for mode in ('light', 'dark'):
    c = col[mode]
    if any(not re.fullmatch(r'#[0-9a-fA-F]{6}', c.get(k, '')) for k in KEYS):
        err.append(f'colors.{mode} phải đủ {KEYS} dạng #rrggbb')
        continue
    for a, b in (('ink', 'bg'), ('ink', 'card'), ('soft', 'bg'), ('soft', 'card'), ('hotink', 'bg'), ('hotink', 'card'), ('onhot', 'hot')):
        if ratio(c[a], c[b]) < 4.5: err.append(f'{mode}: {a} trên {b} tương phản {ratio(c[a], c[b]):.1f}, cần 4.5')
for k in ('audience', 'direction', 'source'):
    if not S.get(k): err.append(f'style.json thiếu {k}')
if err:
    print('KHÔNG DỰNG:', *dict.fromkeys(err), sep='\n  - ')
    sys.exit(1)
F = S['fonts']
v = ''.join(f"--{k}:light-dark({col['light'][k]},{col['dark'][k]});" for k in KEYS)
v += f"--fd:{F['display']};--fb:{F['body']};--fw:{F.get('weight', 500)};--r:{S.get('radius', 14)}px;--rs:{S.get('radius_small', 10)}px;--rp:{S.get('radius_pill', 999)}px"
links = '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link href="%s" rel="stylesheet">' % html.escape(F['url']) if F.get('url') else ''
title = f"Theme {M['name']} Version {M['version']}"
nav = ''.join(f'<a href="{esc(d["url"])}" target="_blank" rel="noopener">{esc(d["name"])} <span aria-hidden="true">↗</span></a>' for d in demos)
nav = f'<nav class="demos" aria-label="Demo store"><div class="wrap"><b>Demo store</b>{nav}</div></nav>' if demos else ''
sub = {'DEMOS': nav, 'TITLE': title, 'SEARCH': html.escape(K['search']), 'FONT_LINKS': links, 'VARS': v, 'CSS': S.get('css', ''), 'HERO': S.get('hero', 'split'),
       'VERSION': M['version'], 'FOR': K['for'], 'LEAD': K['lead'], 'ART': S.get('art', ''), 'REPO': M['repo'], 'COMMIT': M['commit'][:8], 'DATE': M['commit_date'],
       'CONTENT': json.dumps(K, ensure_ascii=False).replace('</', '<\\/')}
page = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'template', 'index.html')).read()
page = re.sub(r'%%([A-Z_]+)%%', lambda m: sub[m.group(1)], page)
out = os.path.join(W, 'out')
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'index.html'), 'w').write(page)
shutil.copy(os.path.join(W, 'data.json'), out)
print(f'OK {title}: {len(K["popups"])} popup, {len(demos)} link demo, {len(page) // 1024} KB html -> {out}')
