#!/usr/bin/env python3
"""Lấy code mới nhất của một theme và chụp origin/main ra thư mục tạm.

  source.py get <theme> <workdir>   fetch, pull nếu an toàn, chụp vào <workdir>/src, ghi <workdir>/source.json
  source.py scan                    fetch mọi repo, so version trên origin/main với published.json
  source.py record <theme> <workdir> <slug> <url>   ghi trang vừa publish vào published.json

Không bao giờ checkout, commit, push hay sửa file trong repo theme.
"""
import datetime, fcntl, json, os, re, shutil, subprocess, sys, tarfile

DATA = os.path.expanduser(os.environ.get('THEME_MAP_DATA', '~/Documents/FoxEcom/theme-map'))


def git(repo, *args, check=True, raw=False):
    p = subprocess.run(['git', '-C', repo, *args], capture_output=True)
    if check and p.returncode:
        sys.exit(f"git {' '.join(args)} lỗi ở {repo}: {p.stderr.decode().strip()}")
    return p.stdout if raw else p.stdout.decode().strip()


def load(name, default=None):
    f = os.path.join(DATA, name)
    if not os.path.exists(f):
        if default is None:
            sys.exit(f'Không có {f}')
        return default
    return json.load(open(f))


def resolve(key):
    cfg = load('themes.json')
    t = cfg['themes'].get(key)
    if not t:
        sys.exit(f"Không có theme '{key}' trong themes.json. Đang có: {', '.join(cfg['themes'])}")
    if not t.get('repo'):
        sys.exit(f"Theme '{key}' chưa có repo trong themes.json")
    repo = os.path.join(os.path.expanduser(cfg['root']), t['repo'])
    if not os.path.isdir(os.path.join(repo, '.git')) and not os.path.isfile(os.path.join(repo, '.git')):
        sys.exit(f'Địa chỉ trong themes.json không phải repo git: {repo}')
    return t, repo


def rel(t, path):
    return os.path.normpath(os.path.join(t.get('theme_dir') or '.', path))


def version(repo, t, ref='origin/main'):
    s = git(repo, 'show', f"{ref}:{rel(t, 'config/settings_schema.json')}")
    m = re.search(r'"theme_version"\s*:\s*"([^"]+)"', s)
    return m.group(1) if m else None


def get(key, work):
    t, repo = resolve(key)
    git(repo, 'fetch', '--quiet', '--tags', 'origin', 'main')
    branch = git(repo, 'branch', '--show-current')
    dirty = bool(git(repo, 'status', '--porcelain'))
    note = ''
    if branch == 'main' and not dirty:
        p = subprocess.run(['git', '-C', repo, 'pull', '--ff-only', '--quiet', 'origin', 'main'], capture_output=True, text=True)
        note = 'Đã pull main về bản mới nhất.' if p.returncode == 0 else f'Không pull được, đọc bản chụp origin/main: {p.stderr.strip()[:200]}'
    else:
        note = f"Repo đang ở branch '{branch}'{', có thay đổi chưa commit' if dirty else ''}: không pull, đọc bản chụp origin/main."
    commit = git(repo, 'rev-parse', 'origin/main')
    os.makedirs(work, exist_ok=True)
    src = os.path.join(work, 'src')
    if os.path.isdir(src):
        shutil.rmtree(src)
    os.makedirs(src)
    tar = os.path.join(work, 'src.tar')
    git(repo, 'archive', '--format=tar', '-o', os.path.abspath(tar), commit)
    with tarfile.open(tar) as f:
        f.extractall(src, filter='data') if hasattr(tarfile, 'data_filter') else f.extractall(src)
    os.remove(tar)
    out = {
        'key': key, 'name': t['name'], 'repo': t['repo'], 'site': t.get('site'), 'audience': t.get('audience'), 'demos': t.get('demos'),
        'changelog_space': t.get('changelog_space'), 'version': version(repo, t, commit), 'commit': commit,
        'commit_date': git(repo, 'show', '-s', '--format=%cs', commit),
        'theme_dir': os.path.abspath(os.path.join(src, t.get('theme_dir') or '.')),
        'core_dir': os.path.abspath(os.path.join(src, t['core_dir'])) if t.get('core_dir') else None,
        'tree': git(repo, 'ls-tree', '-r', '--name-only', commit).split('\n'),
        'theme_rel': t.get('theme_dir') or '.', 'note': note,
    }
    json.dump(out, open(os.path.join(work, 'source.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != 'tree'}, ensure_ascii=False, indent=1))


def scan():
    cfg = load('themes.json')
    pub = load('published.json', {})
    rows = []
    for key, t in cfg['themes'].items():
        if not t.get('repo'):
            continue
        old = pub.get(key)
        try:
            _, repo = resolve(key)
            git(repo, 'fetch', '--quiet', '--tags', 'origin', 'main')
            new = version(repo, t)
        except SystemExit as e:
            rows.append({'theme': key, 'status': 'error', 'error': str(e)})
            continue
        st = 'no_page' if not old else ('same' if old['version'] == new else 'changed')
        rows.append({'theme': key, 'status': st, 'published': old and old['version'], 'latest': new, 'url': old and old.get('url')})
    print(json.dumps(rows, ensure_ascii=False, indent=1))


def record(key, work, slug, url):
    s = json.load(open(os.path.join(work, 'source.json')))
    if s['key'] != key:
        sys.exit(f"{work} là của theme {s['key']}, không phải {key}")
    pub = load('published.json', {})
    if key in pub and pub[key]['slug'] != slug:
        sys.exit(f"Theme {key} đã có trang {pub[key]['url']}: phải cập nhật trang đó, không tạo trang mới")
    pub[key] = {'slug': slug, 'url': url, 'version': s['version'], 'commit': s['commit'][:8], 'date': datetime.date.today().isoformat()}
    f = os.path.join(DATA, 'published.json')
    with open(f + '.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        cur = load('published.json', {})
        cur[key] = pub[key]
        json.dump(cur, open(f + '.tmp', 'w'), ensure_ascii=False, indent=1)
        os.replace(f + '.tmp', f)
    print('Đã ghi', json.dumps(pub[key], ensure_ascii=False))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['get'] and len(a) == 3:
        get(a[1].lower(), a[2])
    elif a[:1] == ['record'] and len(a) == 5:
        record(a[1].lower(), *a[2:])
    elif a == ['scan']:
        scan()
    else:
        sys.exit(__doc__)
