"""Publishes chosen files: checks the site, pushes only if the check passes, then compares the live site.

python3 tools/publish.py --dry-run "What changed" file-or-folder ...     shows what would go live
python3 tools/publish.py "What changed" file-or-folder ...               publishes it

Only the files you name go live. Run it only after Semon says "push".
"""
import os, subprocess, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://semonjacob.github.io/Portfolio/'

def git(*args):
    done = subprocess.run(('git', '-c', 'core.quotepath=off') + args, cwd=ROOT, capture_output=True, text=True)
    if done.returncode:
        sys.exit('git %s failed:\n%s' % (args[0], done.stderr.strip()))
    return done.stdout.strip()

args = [x for x in sys.argv[1:] if x != '--dry-run']
dry = '--dry-run' in sys.argv
if len(args) < 2:
    sys.exit(__doc__)
message, paths = args[0], args[1:]

git('fetch', '-q', 'origin')
if git('branch', '--show-current') != 'main':
    sys.exit('Stopped: not on the main branch.')
if git('rev-list', '--count', 'HEAD..origin/main') != '0':
    sys.exit('Stopped: GitHub has changes that are not on this Mac yet.')
if git('rev-list', '--count', 'origin/main..HEAD') != '0':
    sys.exit('Stopped: older commits are waiting to be pushed. Look at those first.')
if git('diff', '--cached', '--name-only'):
    sys.exit('Stopped: other files are already staged.')
if subprocess.call([sys.executable, os.path.join(ROOT, 'tools', 'check.py')]):
    sys.exit('Stopped: fix the problems above first. Nothing was published.')

changed = git('status', '--porcelain', '-uall', '--', *paths)
if not changed:
    sys.exit('Nothing to publish in those files.')
print('\nGoing live:\n' + changed)
left = [l for l in git('status', '--porcelain', '-uall').splitlines() if l.strip() not in [c.strip() for c in changed.splitlines()]]
if left:
    print('\nStaying on this Mac:\n' + '\n'.join(left))
if dry:
    sys.exit('\nDry run only. Nothing was published.')

git('add', '-A', '--', *paths)
git('commit', '-q', '-m', message)
git('push', '-q', 'origin', 'main')
print('\nPushed ' + git('log', '-1', '--format=%h %s'))

def same(path):
    try:
        with urllib.request.urlopen(SITE + quote(path) + '?p=%d' % time.time(), timeout=20) as r:
            return r.read() == open(os.path.join(ROOT, path), 'rb').read()
    except Exception:
        return False

waiting = [f for f in git('diff', '--name-only', '--diff-filter=d', 'HEAD~1', 'HEAD').splitlines() if not f.startswith('.')]
for _ in range(40):
    with ThreadPoolExecutor(6) as pool:
        waiting = [f for f, ok in zip(waiting, pool.map(same, waiting)) if not ok]
    if not waiting:
        print('Live site matches this Mac.')
        sys.exit(0)
    time.sleep(5)
sys.exit('Not live yet after a few minutes:\n' + '\n'.join(waiting))
