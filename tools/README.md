# Tools for this site

| Job | Command |
|---|---|
| See the site on this Mac | `python3 tools/serve.py`, then open http://localhost:8765/Portfolio/ |
| Check files, links and videos | `python3 tools/check.py` (add `--live` for the published site) |
| Add a film to a project page | `python3 tools/add.py --help` |
| Rebuild the home page | edit `tools/home.py`, then `python3 tools/home.py` |
| Preview what would go live | `python3 tools/publish.py --dry-run "What changed" files...` |
| Publish | `python3 tools/publish.py "What changed" files...` (only after Semon says "push") |
| Rebuild the "How I made it" pictures | `python3 tools/made.py` |

- `index.html` is made by `tools/home.py`: change the script, not the page.
- `pine-labs/`, `jesus-redeems/` and `more-work/` are edited directly.
- Home page monitor clips: save them as `assets/home/film-1.mp4`, `film-2.mp4` and so on (same order as `films` in `home.py`), then rebuild.
- `.github/workflows/daily-check.yml` checks the live site every day. GitHub pauses it after 60 days without a push.
- Visitor counter: put the GoatCounter code in `COUNTER` at the top of `assets/brands/brand.js`. Empty means off.
- Fetch films from Google Drive one at a time. Many requests at once make Drive block them, also for visitors.
