#!/usr/bin/env python3
"""extract.py <workdir>: đọc <workdir>/source.json và bản chụp code, ghi <workdir>/data.json.

Mọi con số trên trang lấy từ file này. Kết thúc bằng phần tự kiểm: số file so với git ls-tree.
Thoát mã 1 khi lệch.
"""
import collections, glob, json, os, re, sys

W = os.path.abspath(sys.argv[1])
SRC = json.load(open(os.path.join(W, 'source.json')))
THEME, CORE = SRC['theme_dir'], SRC['core_dir']
warn = []

# ---------- file, core/ trước rồi theme chồng lên (như lúc build) ----------
def collect(sub, pattern, recursive=False):
    out = {}
    for origin, root in (('core', CORE), ('theme', THEME)):
        if not root:
            continue
        for f in glob.glob(os.path.join(root, sub, pattern), recursive=recursive):
            if os.path.isfile(f):
                out[os.path.relpath(f, root)] = (f, origin)
    return dict(sorted(out.items()))

def read(p):
    return open(p, encoding='utf-8', errors='replace').read()

def base(rel):
    return re.sub(r'\.(liquid|json)$', '', os.path.basename(rel))

def lenient(s, where):
    """JSON kiểu Shopify: cho phép comment và dấu phẩy thừa."""
    try:
        return json.loads(s)
    except Exception:
        pass
    out, i, q = [], 0, False
    while i < len(s):
        c = s[i]
        if q:
            out.append(c)
            if c == '\\':
                i += 1
                out.append(s[i:i + 1])
            elif c == '"':
                q = False
        elif c == '"':
            q = True
            out.append(c)
        elif s.startswith('/*', i):
            e = s.find('*/', i)
            i = (e + 1) if e >= 0 else len(s)
        elif s.startswith('//', i):
            e = s.find('\n', i)
            i = (e - 1) if e >= 0 else len(s)
        elif c == ',' and re.match(r',\s*[\]}]', s[i:i + 400]):
            pass
        else:
            out.append(c)
        i += 1
    try:
        v = json.loads(''.join(out))
        body = re.sub(r'^\s*/\*.*?\*/', '', s, flags=re.S)   # comment đầu file là Shopify tự thêm
        try:
            json.loads(body)
        except Exception as ex:
            warn.append(f'{where}: không phải JSON chuẩn, vẫn đọc được ({ex})')
        return v
    except Exception as ex:
        warn.append(f'{where}: JSON không đọc được ({ex})')
        return None

loc = lenient(read(collect('locales', 'en.default.schema.json')['locales/en.default.schema.json'][0]), 'locales/en.default.schema.json') or {}

def t(v):
    if isinstance(v, dict):
        v = v.get('en') or next(iter(v.values()), '')
    if isinstance(v, str) and v.startswith('t:'):
        cur = loc
        for k in v[2:].split('.'):
            if isinstance(cur, dict) and k in cur:
                cur = cur[k]
            else:
                return v[2:]
        return cur if isinstance(cur, str) else v[2:]
    return v

def plain(s):
    return re.sub(r'<[^>]+>', '', str(s or ''))

def settings_of(lst):
    out = []
    for s in lst or []:
        typ = s.get('type')
        if typ in ('header', 'paragraph'):
            out.append({'k': typ, 'l': plain(t(s.get('content', '')))[:140]})
            continue
        e = {'id': s.get('id'), 't': typ, 'l': plain(t(s.get('label', '')))}
        if 'default' in s:
            d = s['default']
            e['d'] = t(d) if not isinstance(d, (dict, list)) else json.dumps(d, ensure_ascii=False)[:60]
        if 'options' in s:
            e['o'] = [plain(t(o.get('label', o.get('value')))) for o in s['options']]
        if 'min' in s:
            e['r'] = f"{s.get('min')}–{s.get('max')} {s.get('unit', '')}".strip()
        if s.get('visible_if'):
            e['v'] = 1
        out.append(e)
    return out

SCHEMA = re.compile(r'{%-?\s*schema\s*-?%}(.*?){%-?\s*endschema\s*-?%}', re.S)
NOTE = re.compile(r'{%-?\s*(comment|doc)\s*-?%}.*?{%-?\s*end\1\s*-?%}|{%-?\s*#.*?-?%}', re.S)

class File:
    def __init__(self, rel, path, origin):
        self.rel, self.origin, self.raw = rel, origin, read(path)
        self.name = base(rel)
        m = SCHEMA.search(self.raw)
        self.schema = (lenient(m.group(1), rel) if m else None) or {}
        self.bad = bool(m) and not self.schema
        self.code = NOTE.sub('', SCHEMA.sub('', self.raw))
        self.lines = self.raw.count('\n') + (0 if self.raw.endswith('\n') else 1)

def files(sub, pat='*.liquid', deep=False):
    return {r: File(r, p, o) for r, (p, o) in collect(sub, pat, deep).items()}

SEC, BLK, SNP, LAY = (files(x) for x in ('sections', 'blocks', 'snippets', 'layout'))
TPL = files('templates', '**/*.liquid', True)
ALL = {**SEC, **BLK, **SNP, **LAY, **TPL}
PRELOAD = re.compile(r'<link\b[^>]*rel="modulepreload"[^>]*>', re.S)
IMPMAP = re.compile(r'<script[^>]*type="importmap"[^>]*>.*?</script>', re.S)

def assets(src):
    src = IMPMAP.sub('', PRELOAD.sub('', src))
    # cả tên file gán vào biến Liquid rồi mới qua asset_url / inline_asset_content
    lits = re.findall(r"""['"]([\w.,-]+\.(?:js|css))['"](?!\s*\|\s*shopify_asset_url)""", src)
    return sorted({x for l in lits for x in l.split(',') if re.fullmatch(r'[\w.-]+\.(js|css)', x)})

def renders(src):
    return sorted(set(re.findall(r"""\b(?:render|include)\s+['"]([\w-]+)['"]""", src)))

def statics(src):
    return sorted(set(re.findall(r"""content_for\s+['"]block['"]\s*,[^%]*?\btype:\s*['"]([\w-]+)['"]""", src)))

def elements(src):
    return sorted(set(re.findall(r'<([a-z][a-z0-9]*-[a-z0-9-]+)[\s>]', src)))

render_by = collections.defaultdict(set)
load_by = collections.defaultdict(set)
for f in ALL.values():
    for r in renders(f.code):
        render_by[r].add(f.rel)
    for a in assets(f.code):
        load_by[a].add(f.rel)
names = {f.name for f in SNP.values()}
missing = sorted(r for r in render_by if r not in names)
for r in missing:
    warn.append(f"render '{r}' trong {', '.join(sorted(render_by[r]))}: không có snippets/{r}.liquid")

# ---------- template dùng section nào ----------
tmpl_use = collections.defaultdict(set)
groups = collect('sections', '*.json')
tjson = {**collect('templates', '**/*.json', True), **groups}
for rel, (p, _) in tjson.items():
    j = lenient(read(p), rel)
    for sec in ((j or {}).get('sections') or {}).values():
        tmpl_use[sec.get('type')].add(rel.split('/', 1)[1])
for f in ALL.values():
    for s in re.findall(r"""\bsection\s+['"]([\w-]+)['"]""", f.code):
        tmpl_use[s].add(f.rel)

def common(f):
    return {'assets': assets(f.code), 'render': renders(f.code), 'static': statics(f.code), 'el': elements(f.code), 'lines': f.lines, 'from': f.origin}

sections, parents = [], collections.defaultdict(set)
for f in SEC.values():
    sc = f.schema
    sb, refs, th, app = [], [], False, False
    for b in sc.get('blocks', []) or []:
        ty = b.get('type', '')
        if ty == '@theme': th = True
        elif ty == '@app': app = True
        elif 'settings' in b or 'name' in b:
            sb.append({'type': ty, 'name': t(b.get('name', '')), 'limit': b.get('limit'), 's': settings_of(b.get('settings'))})
        else:
            refs.append(ty)
            parents[ty].add(f.rel)
    for s in statics(f.code):
        parents[s].add(f.rel)
    sections.append({'file': f.name, 'name': t(sc.get('name', '')), 'limit': sc.get('limit'), 'presets': len(sc.get('presets') or []),
        'cat': sorted({t(x['category']) for x in sc.get('presets') or [] if x.get('category')}),
        'en': sc.get('enabled_on'), 'dis': sc.get('disabled_on'), 'theme': th, 'app': app, 'refs': refs, 'max': sc.get('max_blocks'),
        's': settings_of(sc.get('settings')), 'blocks': sb, 'tpl': sorted(tmpl_use.get(f.name, [])), 'bad': f.bad, **common(f)})

for f in BLK.values():
    for b in f.schema.get('blocks', []) or []:
        parents[b.get('type')].add(f.rel)
for f in list(BLK.values()) + list(SNP.values()):
    for s in statics(f.code):
        parents[s].add(f.rel)
blocks = [{'file': f.name, 'name': t(f.schema.get('name', '')), 'private': f.name.startswith('_'),
           'children': [b.get('type') for b in f.schema.get('blocks', []) or []], 'presets': len(f.schema.get('presets') or []),
           's': settings_of(f.schema.get('settings')), 'parents': sorted(base(x) for x in parents.get(f.name, ()) if x != f.rel),
           'bad': f.bad, **common(f)} for f in BLK.values()]

snippets = []
for f in SNP.values():
    desc, params = '', []
    m = re.match(r'\s*{%-?\s*(doc|comment)\s*-?%}(.*?){%-?\s*end(?:doc|comment)\s*-?%}', f.raw, re.S)
    if m:
        body, dl = m.group(2), []
        for l in (x.strip() for x in body.strip().split('\n')):
            if not l:
                if dl: break
                continue
            if re.match(r'(@|Accepts|Usage|-)', l): break
            dl.append(l)
        desc = ' '.join(dl)
        for pm in re.finditer(r'@param\s+(?:\{([^}]*)\}\s+)?\[?([\w.]+)\]?\s*-?\s*(.*)', body):
            params.append({'n': pm.group(2), 't': pm.group(1) or '', 'd': pm.group(3).strip()[:120]})
        if not params:
            for pm in re.finditer(r'^\s*-\s*([\w.]+)\s*:\s*(?:\{(\w+)\})?\s*(.*)$', body, re.M):
                params.append({'n': pm.group(1), 't': pm.group(2) or '', 'd': pm.group(3).strip()[:120]})
    users = sorted(base(x) for x in render_by.get(f.name, ()))
    snippets.append({'file': f.name, 'desc': desc[:260], 'p': params, 'users': len(users), 'ub': users[:12],
                     **{k: v for k, v in common(f).items() if k in ('assets', 'el', 'lines', 'from')}})

# ---------- JS: file nào layout luôn tải ----------
TOK = re.compile(r"""\b(if|unless|case|endif|endunless|endcase)\b|\brender\s+['"]([\w-]+)['"]|['"]([\w.-]+\.js)['"]\s*\|\s*asset_url""")
def walk(src, cond, always, some, seen):
    src = IMPMAP.sub('', PRELOAD.sub('', src))
    # chỉ xét Liquid tag và {{ }}, để chữ "if" trong JS/HTML không bị tính
    depth = 0
    for tag in re.findall(r'{%-?(.*?)-?%}|{{-?(.*?)-?}}', src, re.S):
        out = bool(tag[1])
        for kw, snip, js in TOK.findall(tag[0] or tag[1]):
            if kw and not out:
                depth += -1 if kw.startswith('end') else 1
            elif snip and ('snippets/%s.liquid' % snip) in SNP and snip not in seen:
                walk(SNP['snippets/%s.liquid' % snip].code, cond or depth > 0, always, some, seen | {snip})
            elif js:
                (some if cond or depth > 0 else always).add(js)
always, some = set(), set()
if 'layout/theme.liquid' in LAY:
    walk(LAY['layout/theme.liquid'].code, False, always, some, set())
some -= always

jsf = {}
for rel, (p, o) in collect('src/js', '**/*.js', True).items():
    jsf[rel[len('src/js/'):]] = (read(p), o)
# trùng tên (library/x.js build ra modules/x.js): file ngoài library/ là file được tải
by_asset = {os.path.basename(k): k for k in sorted(jsf, key=lambda k: k.split('/')[0] not in ('library', 'libs', 'lib'))}
impmap = {}
for f in ALL.values():
    for m in IMPMAP.findall(f.raw):
        for spec, a in re.findall(r"""["']([@\w./-]+)["']\s*:\s*["']\{\{\s*['"]([\w.-]+\.js)""", m):
            impmap[spec] = a
for _, (p, _) in collect('src/js', 'importmap.json').items():
    impmap.update((lenient(read(p), 'importmap.json') or {}).get('aliases', {}))

def imports(src, me):
    out = set()
    src = re.sub(r'^[ \t]*//[^\n]*', '', re.sub(r'/\*.*?\*/', '', src, flags=re.S), flags=re.M)
    for spec in re.findall(r"""(?:\bfrom|\bimport)\s*\(?\s*['"]([^'"]+)['"]""", src):
        # đường dẫn tương đối, hoặc alias kiểu @utils/x: so theo đường dẫn trước, tên file sau
        path = os.path.normpath(os.path.join(os.path.dirname(me), spec)) if spec.startswith('.') else spec.lstrip('@')
        hit = next((c for c in (path, path + '.js') if c in jsf), None)
        if hit:
            out.add(hit)
            continue
        n = impmap.get(spec) or spec
        n = os.path.basename(n)
        for c in (n, n + '.js', 'fx-' + n + '.js'):
            if c in by_asset:
                out.add(by_asset[c])
                break
    return out
imp = {k: imports(s, k) - {k} for k, (s, _) in jsf.items()}
imp_by = collections.defaultdict(set)
for k, v in imp.items():
    for x in v:
        imp_by[x].add(k)
closure, todo = set(), [by_asset[a] for a in always if a in by_asset]
while todo:
    k = todo.pop()
    if k not in closure:
        closure.add(k)
        todo += imp[k]

def group(k, origin):
    d = k.split('/')[0] if '/' in k else ''
    if d in ('libs', 'library', 'lib'): return 'lib'
    if origin == 'core': return 'core-shared'
    if d in ('sections', 'blocks', 'custom'): return 'dev'
    if k in closure or d == 'global' or 'vendor' in os.path.basename(k): return 'core'
    if d == 'pages': return 'page'
    users = load_by.get(os.path.basename(k), set())
    if len(users) == 1 and not imp_by.get(k) and next(iter(users)).split('/')[0] in ('sections', 'blocks'): return 'dev'
    return 'shared'
js = []
for k, (s, o) in jsf.items():
    a = os.path.basename(k)
    js.append({'f': k, 'lines': s.count('\n') + (0 if s.endswith('\n') else 1), 'g': group(k, o), 'from': o,
               'twin': (by_asset[a] if by_asset[a] != k else ''), 'load': 'always' if a in always else 'cond' if a in some else 'import' if k in closure else '',
               'el': sorted(set(re.findall(r"customElements\.define\(\s*['\"]([\w-]+)['\"]", s))),
               'ft': sorted(set(re.findall(r"FoxTheme\.(\w+)\s*=[^=]", s))),
               'by': sorted(base(x) for x in load_by.get(a, ())), 'imp': sorted(imp_by.get(k, ()))[:12], 'impn': len(imp_by.get(k, ()))})

scssf = {k: read(p) for k, (p, _) in collect('src/scss', '**/*.scss', True).items()}
scss = [{'f': k[len('src/scss/'):], 'lines': s.count('\n') + (0 if s.endswith('\n') else 1),
         'by': sorted(base(x) for x in load_by.get(('scoped-' if '/scoped/' in k else '') + os.path.basename(k).replace('.scss', '.css'), ()))} for k, s in scssf.items()]
bp = []
for k, s in scssf.items():
    m = re.search(r'\$grid-breakpoints\s*:\s*\((.*?)\)', s, re.S)
    if m:
        bp = [[n, int(v)] for n, v in re.findall(r"""['"]?([\w-]+)['"]?\s*:\s*(\d+)px""", m.group(1))]
        break
if not bp:
    warn.append('Không thấy $grid-breakpoints trong SCSS')

# ---------- theme settings ----------
ssf = collect('config', 'settings_schema.json')['config/settings_schema.json'][0]
schema = lenient(read(ssf), 'config/settings_schema.json')
GS = r'(?<![\w.])settings'
dyn = {f.rel: f for f in ALL.values() if re.search(GS + r"\[\s*[a-z_]", f.code)}

JSRC = {k: read(p) for k, (p, _) in {**tjson, **collect('config', 'settings_data.json')}.items() if '.fx-test-' not in k}

def readers(i):
    hit = sorted({f.rel for f in ALL.values() if re.search(GS + r'(?:\.%s\b(?!-)|\[\s*[\'"]%s[\'"]\s*\])' % (re.escape(i), re.escape(i)), f.code)})
    hit += [r for r, s in JSRC.items() if re.search(r'{{-?\s*settings\.%s\b' % re.escape(i), s)]
    if hit:
        return [os.path.basename(x) for x in hit], False
    d = []
    for rel, f in dyn.items():
        lits = set(re.findall(r"""['"]([\w-]*_[\w-]*|[a-z][\w-]{3,})['"]""", f.code))
        if i in f.code or any(len(x) > 3 and (i.endswith(x) if x[0] == '_' else x[-1] == '_' and i.startswith(x)) for x in lits):
            d.append(os.path.basename(rel))
    return sorted(set(d)), bool(d)

ts, scheme_def, info = [], [], {}
for g in schema:
    if g.get('name') == 'theme_info':
        info = {k: v for k, v in g.items() if k != 'name'}
        ts.append({'g': 'theme_info', 'info': info})
        continue
    sts = settings_of(g.get('settings'))
    for e in sts:
        if e.get('id'):
            e['u'], d = readers(e['id'])
            if d: e['dyn'] = 1
    ts.append({'g': t(g.get('name')), 's': sts})
    for s in g.get('settings', []):
        if s.get('type') == 'color_scheme_group':
            head, roles, known_fields = '', collections.defaultdict(list), set()
            for r, v in (s.get('role') or {}).items():
                for x in ([v] if isinstance(v, str) else v.values() if isinstance(v, dict) else []):
                    roles[x].append(r)
            for d in s.get('definition', []):
                if d.get('type') == 'header':
                    head = plain(t(d.get('content', '')))
                elif d.get('id'):
                    known_fields.add(d['id'])
                    scheme_def.append({'g': head, 'id': d['id'], 't': d['type'], 'l': plain(t(d.get('label', ''))), 'd': d.get('default'), 'role': roles.get(d['id'], []), 'vars': []})
            scheme_id = s['id']
            for x, r in roles.items():
                if x and x not in known_fields: warn.append(f"color scheme: role {', '.join(r)} trỏ tới trường '{x}' không có trong definition")

# ---------- biến CSS sinh từ setting ----------
def assigned(src, pat, known=frozenset()):
    """tên biến Liquid -> tập setting id nó phụ thuộc: qua biểu thức, và qua if/case/for bao quanh lệnh gán."""
    dep = collections.defaultdict(set)
    for n, e in re.findall(r'{%-?\s*capture\s+(\w+)\s*-?%}(.*?){%-?\s*endcapture', src, re.S):
        if len(e) <= 1500: dep[n] |= set(re.findall(pat, e))
    stm = [l.strip() for tag in re.findall(r'{%-?(.*?)-?%}', src, re.S) for l in tag.split('\n') if l.strip()]
    dynamic = bool(re.search(GS + r'\[\s*[a-z_]', src))
    def ids_in(e):
        got = set(re.findall(pat, e))
        if dynamic:
            got |= {x for q in re.findall(r"'([^']*)'", e) for x in q.split(',') if x in known}
        for w in re.findall(r'\b[a-z_]\w*\b', re.sub(r"""'[^']*'|"[^"]*\"""", '', e)):
            if w in dep: got |= dep[w]
        return got
    for _ in range(3):
        stack = []   # (phụ thuộc, đã thu hẹp theo 'when' chưa)
        for l in stm:
            w, _, e = l.partition(' ')
            if w in ('if', 'unless', 'case'):
                stack.append((ids_in(e), False))
            elif w == 'for':
                m = re.match(r'(\w+)\s+in\s+(.*)', e)
                stack.append((set(), False))
                if m: dep[m.group(1)] |= ids_in(m.group(2))
            elif w == 'elsif' and stack:
                stack[-1] = (stack[-1][0] | ids_in(e), False)
            elif w == 'when' and stack:
                lit = {x for x in re.findall(r"'([^']*)'", e) if x in known} if dynamic else set()
                if lit: stack[-1] = (lit, True)
            elif w in ('endif', 'endunless', 'endcase', 'endfor') and stack:
                stack.pop()
            elif w == 'assign':
                m = re.match(r'(\w+)\s*=\s*(.*)', e)
                if m:
                    narrow = next((d for d, n in reversed(stack) if n), None)
                    dep[m.group(1)] |= narrow if narrow is not None else ids_in(m.group(2)).union(*(d for d, _ in stack))
    return dep

def css_vars(src, pat, known=frozenset()):
    dep, out = assigned(src, pat, known), []
    for v, e in re.findall(r'(--[\w-]+)\s*:\s*((?:{{.*?}}|{%.*?%}|[^;{}])+);', src, re.S):
        ids = set(re.findall(pat, e))
        for ex in re.findall(r'{[{%](.*?)[%}]}', e, re.S):
            for w in re.findall(r'\b[a-z_]\w*\b', re.sub(r"""'[^']*'""", '', ex)):
                ids |= dep.get(w, set())
        if ids: out.append((v, sorted(ids)))
    return out

ids = {e['id'] for g in ts for e in g.get('s', []) if e.get('id')}
cssvars, sv_files = {}, []
for f in list(LAY.values()) + list(SNP.values()):
    m = re.search(r'for\s+(\w+)\s+in\s+settings\.%s\b' % (scheme_id if scheme_def else 'color_schemes'), f.code)
    if m and scheme_def:
        pairs = css_vars(f.code, m.group(1) + r'\.settings\.(\w+)')
        if len(pairs) >= 5:
            for x in sorted({i for _, fid in pairs for i in fid} - {d['id'] for d in scheme_def}):
                warn.append(f"color scheme: {f.rel} đọc trường '{x}' không có trong definition")
            sv_files.append(f.rel)
            for v, fid in pairs:
                for d in scheme_def:
                    if d['id'] in fid and v not in d['vars']: d['vars'].append(v)
    if f.rel in ('layout/theme.liquid',) or f.name in {'css-variables', 'critical-css', 'theme-styles', 'css-variables-static'} or f.name.endswith('-variables'):
        for v, x in css_vars(f.code, GS + r'\.(\w+)', ids):
            x = [i for i in x if i in ids and i != (scheme_id if scheme_def else None)]
            if x:
                e = cssvars.setdefault(v, {'v': v, 's': [], 'f': f.rel})
                e['s'] = sorted(set(e['s']) | set(x))
if scheme_def and not sv_files:
    warn.append('Không tìm thấy file sinh biến CSS cho color scheme')

cs_n, cs_f = 0, set()
for kind, lst in (('sections', sections), ('blocks', blocks)):
    for x in lst:
        n = sum(1 for s in x['s'] if s.get('t') == 'color_scheme') + sum(1 for b in x.get('blocks', []) for s in b['s'] if s.get('t') == 'color_scheme')
        if n: cs_n += n; cs_f.add(kind + '/' + x['file'])

sdf = collect('config', 'settings_data.json')
sd = (lenient(read(sdf['config/settings_data.json'][0]), 'config/settings_data.json') or {}) if sdf else {}
pres = sd.get('presets') or {}
cur = sd.get('current')
schemes = {n: len((p or {}).get(scheme_id if scheme_def else 'color_schemes') or {}) for n, p in pres.items()}

# ---------- đếm ----------
def n(sub, pat, rec=False): return len(collect(sub, pat, rec))
listings = sorted(os.path.basename(x) for x in glob.glob(os.path.join(THEME, 'listings', '*')) if os.path.isdir(x))
unread = [e['id'] for g in ts for e in g.get('s', []) if e.get('id') and not e['u'] and e['t'] != 'color_scheme_group']
no_sec = lambda s: not (s['theme'] or s['refs'] or s['static'])
C = {
    'sections': len(sections), 'section_groups': len(groups), 'blocks': len(blocks), 'blocks_public': sum(not b['private'] for b in blocks),
    'blocks_private': sum(b['private'] for b in blocks), 'section_blocks': sum(len(s['blocks']) for s in sections), 'snippets': len(snippets),
    'snippets_desc': sum(bool(s['desc']) for s in snippets), 'snippets_params': sum(bool(s['p']) for s in snippets),
    'js': len(js), 'scss': len(scss), 'js_core': sum(j['g'] in ('core', 'core-shared') for j in js), 'js_dev': sum(j['g'] == 'dev' for j in js),
    'js_shared': sum(j['g'] == 'shared' for j in js), 'js_lib': sum(j['g'] == 'lib' for j in js), 'js_page': sum(j['g'] == 'page' for j in js),
    'sections_theme': sum(s['theme'] for s in sections), 'sections_using_theme_blocks': sum(not no_sec(s) for s in sections),
    'sections_with_section_blocks': sum(bool(s['blocks']) for s in sections),
    'ts_groups': sum('s' in g for g in ts), 'ts_settings': len(ids), 'ts_unread': len(unread), 'css_vars': len(cssvars),
    'scheme_fields': len(scheme_def), 'scheme_groups': len({d['g'] for d in scheme_def}), 'scheme_settings': cs_n, 'scheme_files': len(cs_f),
    'presets': len(pres), 'listings': len(listings), 'templates': n('templates', '**/*.json', True) + n('templates', '**/*.liquid', True),
    'templates_test': sum('.fx-test-' in k for k in tjson if k.startswith('templates/')), 'layout': n('layout', '*.liquid'), 'locales': n('locales', '*.json'), 'config': n('config', '*.json'),
    'core_snippets': sum(s['from'] == 'core' for s in snippets), 'core_sections': sum(s['from'] == 'core' for s in sections), 'core_js': sum(j['from'] == 'core' for j in js),
}
data = {'meta': {k: SRC[k] for k in ('key', 'name', 'repo', 'site', 'version', 'commit', 'commit_date', 'theme_rel', 'note')} | {'core': bool(CORE)},
        'counts': C, 'warn': warn, 'unread': unread, 'ts': ts, 'info': info, 'scheme': {'id': scheme_id if scheme_def else None, 'fields': scheme_def, 'files': sv_files, 'per_preset': schemes},
        'cssvars': sorted(cssvars.values(), key=lambda x: x['v']), 'bp': bp, 'presets': list(pres), 'current': cur if isinstance(cur, str) else '(giá trị riêng)',
        'listings': listings, 'layout_js': {'always': sorted(always), 'cond': sorted(some)},
        'sections': sections, 'blocks': blocks, 'snippets': snippets, 'js': js, 'scss': scss}
json.dump(data, open(os.path.join(W, 'data.json'), 'w'), ensure_ascii=False)

# ---------- tự kiểm: so với cây git, tính độc lập với các hàm trên ----------
def tree(sub, ext, deep=False):
    roots = [SRC['theme_rel']] + ([os.path.relpath(CORE, THEME)] if CORE else [])
    got = set()
    for r in (SRC['theme_rel'], 'core' if CORE else None):
        if r is None: continue
        pre = '' if r == '.' else r + '/'
        for f in SRC['tree']:
            if f.startswith(pre + sub + '/') and f.endswith(ext):
                rest = f[len(pre + sub) + 1:]
                if deep or '/' not in rest: got.add(rest)
    return len(got)
bad = 0
print(f"{SRC['name']} {SRC['version']} @ {SRC['commit'][:8]}")
for lab, have, want in (('sections', C['sections'], tree('sections', '.liquid')), ('blocks', C['blocks'], tree('blocks', '.liquid')),
                        ('snippets', C['snippets'], tree('snippets', '.liquid')), ('js', C['js'], tree('src/js', '.js', True)), ('scss', C['scss'], tree('src/scss', '.scss', True))):
    ok = have == want
    bad += not ok
    print(f"  {'OK ' if ok else 'LỆCH'} {lab}: trích {have}, git {want}")
print('counts', json.dumps(C))
print('breakpoint', bp, '| color scheme từ', sv_files, '| field không có biến:', [d['id'] for d in scheme_def if not d['vars']])
print('không thấy nơi đọc:', unread)
print('layout luôn tải:', sorted(always))
print('cảnh báo:', *(warn or ['không có']), sep='\n  - ')
sys.exit(1 if bad else 0)
