"""Finds missing files, broken pages and videos that are not public.

python3 tools/check.py          checks the files on this Mac
python3 tools/check.py --live   checks the published site (the daily GitHub robot runs this)

It opens each video's page only. It never downloads a film, so it does not use up Drive's limit.
"""
import html, json, os, posixpath, re, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote, unquote, urljoin, urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://semonjacob.github.io/Portfolio/'
LIVE = '--live' in sys.argv
problems = []

def get(url, tries=3):
    """Status, final address and body. Short network trouble is retried."""
    result = (0, url, b'')
    for n in range(tries):
        try:
            request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (site check)'})
            with urllib.request.urlopen(request, timeout=25) as r:
                return r.status, r.geturl(), r.read()
        except urllib.error.HTTPError as err:
            result = (err.code, url, b'')
            if err.code in (401, 403, 404, 410):
                return result
        except Exception as err:
            result = (0, str(err), b'')
        if n < tries - 1:
            time.sleep(3 * (n + 1))
    return result

def read(path):
    if LIVE:
        status, _, body = get(SITE + quote(path) + '?check=%d' % time.time())
        return body.decode('utf8', 'replace') if status == 200 else None
    full = os.path.join(ROOT, path or 'index.html')
    if os.path.isdir(full):
        full = os.path.join(full, 'index.html')
    return open(full, encoding='utf8').read() if os.path.isfile(full) else None

def exists(path):
    if LIVE:
        return get(SITE + quote(path))[0] == 200
    full = os.path.join(ROOT, path)
    return os.path.isfile(os.path.join(full, 'index.html') if os.path.isdir(full) else full)

sitemap = read('sitemap.xml') or ''
pages = [u[len(SITE):] for u in re.findall(r'<loc>([^<]+)</loc>', sitemap) if u.startswith(SITE)]
if not pages:
    problems.append('sitemap.xml is missing or lists no pages')
files, videos = {}, {}

def want(page, address):
    """Remember a file of ours that a page or style file uses."""
    parts = urlsplit(urljoin(SITE + page, html.unescape(address)))
    full = parts._replace(query='', fragment='').geturl()
    if full.startswith(SITE):
        files.setdefault(unquote(full[len(SITE):]), page or 'home page')

for page in pages + ['404.html']:
    text = read(page)
    if text is None:
        problems.append('Page does not open: ' + (page or 'home page'))
        continue
    for a in re.findall(r'\s(?:src|href|poster|data-src|data-clip)="([^"]+)"', text):
        want(page, a)
    for a in re.findall(r'url\(["\']?([^"\')]+)', text):
        want(page, a)
    folder = re.search(r'data-folder="([^"]+)"', text)
    for still in re.findall(r'data-still="([^"]+)"', text):
        for side in ('bf', 'af'):
            want(page, '../assets/' + (folder.group(1) if folder else 'stills/') + still.replace('*', side))
    if 'id="stage"' in text:
        for n in re.findall(r'data-n="(\d+)"', text):
            want(page, '../assets/brands/jesus-redeems/episode-%s.webp' % n)
        for i in re.findall(r'data-id="([\w-]+)"', text):
            videos.setdefault('yt:' + i, page)
    for v in re.findall(r'data-video="([^"]+)"', text):
        videos.setdefault(v, page or 'home page')
    ids = set(re.findall(r'\sid="([^"]+)"', text))
    for a in re.findall(r'href="#([^"]+)"', text):
        if a not in ids:
            problems.append('Link goes nowhere: #%s on %s' % (a, page or 'home page'))

for style in [f for f in files if f.endswith('.css')]:
    for a in re.findall(r'url\(["\']?([^"\')]+)', read(style) or ''):
        if not a.startswith('data:'):
            want(style, a)

def file_ok(item):
    path, page = item
    return None if exists(path) else 'Missing file: %s (used by %s)' % (path, page)

def video_ok(item):
    ref, page = item
    kind, i = ref.split(':', 1)
    if kind == 'yt':
        status, where, _ = get('https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v=' + i)
        good = status == 200
    else:
        status, where, _ = get('https://drive.google.com/file/d/%s/view' % i)
        good = status == 200 and 'accounts.google' not in where
    return None if good else 'Video is private, deleted or not answering (%s): %s (on %s)' % (status or 'no reply', ref, page)

with ThreadPoolExecutor(6) as pool:
    problems += [p for p in pool.map(file_ok, files.items()) if p]
with ThreadPoolExecutor(3) as pool:
    problems += [p for p in pool.map(video_ok, videos.items()) if p]

print('Checked %s: %d pages, %d files, %d videos' % ('the live site' if LIVE else 'this Mac', len(pages) + 1, len(files), len(videos)))
for p in problems:
    print('PROBLEM  ' + p)
print('All good.' if not problems else '%d problem(s) found.' % len(problems))
sys.exit(1 if problems else 0)
