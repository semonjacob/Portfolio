"""Adds one film to a project page: makes the cover, writes the block, updates the sitemap, checks the site.

python3 tools/add.py --page more-work --section tasks --title "New film" --note "One short line." \
    --link "https://drive.google.com/file/d/ID/view" --picture ~/Downloads/cover.jpg

Sections   pine-labs: codeplay, diwali, corporate, graphics (tall)
           jesus-redeems: shorts (tall)
           more-work: podcast, cuts (tall), logos, tasks (tall)
Nothing goes live. Look at it on this Mac, then use tools/publish.py.
"""
import argparse, datetime, html, os, re, subprocess, sys
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://semonjacob.github.io/Portfolio/'
SECTIONS = {
    'pine-labs': {'codeplay': 0, 'diwali': 0, 'corporate': 0, 'graphics': 1},
    'jesus-redeems': {'shorts': 1},
    'more-work': {'podcast': 0, 'cuts': 1, 'logos': 0, 'tasks': 1},
}
PLAY = '<span class="film-play"><svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L8.5 3.64A1 1 0 0 0 7 4.5z"/></svg></span>'

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
for name in ('page', 'section', 'title', 'link', 'picture'):
    ap.add_argument('--' + name, required=True)
ap.add_argument('--note', default='')
a = ap.parse_args()

if a.page not in SECTIONS or a.section not in SECTIONS[a.page]:
    sys.exit('Choose a page and section from this list:\n' + '\n'.join('  %s: %s' % (p, ', '.join(s)) for p, s in SECTIONS.items()))
tall = SECTIONS[a.page][a.section]

drive = re.search(r'drive\.google\.com/(?:file/d/|open\?id=)([\w-]{20,})', a.link)
tube = re.search(r'(?:youtu\.be/|youtube\.com/(?:watch\?(?:.*&)?v=|shorts/|embed/))([\w-]{11})', a.link)
if drive:
    ref, url = 'gd:' + drive.group(1), 'https://drive.google.com/file/d/%s/view' % drive.group(1)
elif tube:
    ref, url = 'yt:' + tube.group(1), 'https://www.youtube.com/watch?v=' + tube.group(1)
else:
    sys.exit('That is not a Google Drive file link or a YouTube link.')

page_file = os.path.join(ROOT, a.page, 'index.html')
page = open(page_file, encoding='utf8').read()
if 'data-video="%s"' % ref in page:
    sys.exit('This film is already on the page.')
start = page.find('<section class="%s' % a.section)
end = page.find('</section>', start)
last = page.rfind('<a class="film', start, end)
if min(start, end, last) < 0:
    sys.exit('Could not find the films in that section.')
at = page.index('</a>\n', last) + 5

slug = re.sub(r'[^a-z0-9]+', '-', a.title.lower()).strip('-') or ref[3:].lower()
cover = 'assets/brands/%s/%s.webp' % (a.page, slug)
if os.path.exists(os.path.join(ROOT, cover)):
    sys.exit('A cover with this name already exists: ' + cover + '. Use a different title.')
size = (720, 1280) if tall else (1280, 720)
picture = ImageOps.exif_transpose(Image.open(os.path.expanduser(a.picture))).convert('RGB')
if (picture.height > picture.width) != bool(tall):
    print('Note: this section uses %s covers, so the sides of your picture are cropped. Check that no face is cut.' % ('tall' if tall else 'wide'))

e = lambda s: html.escape(s, quote=True)
block = '''                <a class="film{t}" href="{url}" data-video="{ref}" data-title="{title}"{dt}>
                    <span class="film-poster"><img src="../{cover}" alt="" width="{w}" height="{h}" loading="lazy">{play}</span>
                    <h3>{title}</h3>{note}
                </a>
'''.format(t=' tall' if tall else '', url=url, ref=ref, title=e(a.title), dt=' data-tall' if tall else '', cover=cover,
           w=size[0], h=size[1], play=PLAY, note='\n                    <p>%s</p>' % e(a.note) if a.note else '')

ImageOps.fit(picture, size, Image.LANCZOS, centering=(.5, .35)).save(os.path.join(ROOT, cover), quality=80, method=6)
open(page_file, 'w', encoding='utf8').write(page[:at] + block + page[at:])
sm_file = os.path.join(ROOT, 'sitemap.xml')
sitemap = open(sm_file, encoding='utf8').read()
open(sm_file, 'w', encoding='utf8').write(re.sub(r'(<loc>%s</loc><lastmod>)[^<]+' % re.escape(SITE + a.page + '/'), r'\g<1>' + datetime.date.today().isoformat(), sitemap))

print('Added "%s" to %s, %s.\nChanged: %s/index.html, %s, sitemap.xml\nSee it: http://localhost:8765/Portfolio/%s/\n' % (a.title, a.page, a.section, a.page, cover, a.page))
sys.exit(subprocess.call([sys.executable, os.path.join(ROOT, 'tools', 'check.py')]))
