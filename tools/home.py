"""Builds index.html (the home page). Change the text here, then run: python3 tools/home.py"""
import html, json, os, math
from PIL import Image, ImageOps

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
e = lambda s: html.escape(s, quote=True)
os.makedirs(R + 'assets/home', exist_ok=True)

ARROW = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h16M13 5l7 7-7 7"/></svg>'

# name, client, image, link, length on the timeline
P, J = 'pine', 'jesus'
films = [
    ('Semon Jacob', '', 'assets/images/semon_profile.webp', '#about', 3),
    ('IPO film', P, 'assets/brands/pine-labs/ipo.webp', 'pine-labs/', 2.4),
    ('Church History', J, 'assets/brands/jesus-redeems/episode-1.webp', 'jesus-redeems/', 2.8),
    ('CodePLAY Bangalore', P, 'assets/stills/cp_bgl/cp_bgl_af1.webp', 'pine-labs/', 1.8),
    ('Siluvai Sumantha Uruvam', J, 'assets/brands/jesus-redeems/worship.webp', 'jesus-redeems/', 2),
    ('Diwali stories', P, 'assets/stills/diwali_ep1/diwali_ep1_af2.webp', 'pine-labs/', 2.6),
    ('CodePLAY Noida', P, 'assets/stills/cp_noida/cp_noida_af1.webp', 'pine-labs/', 1.6),
    ('Don’t Escape', J, 'assets/brands/jesus-redeems/dont-escape.webp', 'jesus-redeems/', 2.2),
    ('Candidate journey', P, 'assets/stills/candidate/candidate_af3.webp', 'pine-labs/', 2.2),
    ('Church History 6', J, 'assets/brands/jesus-redeems/episode-6.webp', 'jesus-redeems/', 2.4),
]
client = {P: 'Pine Labs', J: 'Jesus Redeems', '': 'Video editor and motion designer'}
total = sum(f[4] for f in films)
frames, clips, x = [], [], 0
for i, (name, who, img, link, size) in enumerate(films):
    im = Image.open(R + img).convert('RGB')
    ImageOps.fit(im, (240, 135), Image.LANCZOS, centering=(.5, .2)).save(f'{R}assets/home/clip-{i}.webp', quality=74, method=6)
    a, w = x / total * 100, size / total * 100
    src = f'src="{img}" fetchpriority="high"' if i == 0 else f'data-src="{img}"'
    alt = 'Semon Jacob holding a camera, with extra hands for a script, slate, phone, laptop, microphone and headphones' if i == 0 else f'Still from {name}'
    clip = f' data-clip="assets/home/film-{i}.mp4"' if os.path.exists(f'{R}assets/home/film-{i}.mp4') else ''
    frames.append(f'<img {src} alt="{e(alt)}" width="{im.width}" height="{im.height}" data-start="{a:.3f}" data-name="{e(name)}" data-client="{e(client[who])}" data-link="{link}"{clip}{" class=on" if i == 0 else ""}>')
    clips.append(f'<span class="clip {who or "me"}" style="--a:{a:.3f}%;--w:{w:.3f}%;background-image:url(assets/home/clip-{i}.webp)"><b>{e(name)}</b></span>')
    x += size
# sound track: quiet at every cut, louder inside a clip
cuts, t = [0], 0
for f in films:
    t += f[4] / total; cuts.append(t)
bars = ''
for i in range(240):
    p = (i + .5) / 240
    k = max(n for n in range(len(films)) if cuts[n] <= p)
    q = (p - cuts[k]) / (cuts[k + 1] - cuts[k])
    h = (.25 + .75 * math.sin(math.pi * q) ** .6) * (.35 + .65 * abs(math.sin(i * 1.7) * math.cos(i * .61 + k))) * 30 + 1.5
    bars += f'M{i * 5 + 2.5:.1f} {17 - h / 2:.1f}v{h:.1f}'

CANVA = 'https://www.canva.com/design/DAG7pTvzkIM/gBpxP-Xxaikm0oHXCT-xqA/view'
DRIVE = 'https://drive.google.com/drive/folders/1CwH6Zsb_gDX3YG4lesC2h7nD3BbO-x9L'
# company, role, place, dates, what I did, links
jobs = [
    ('Koblerr', 'Video producer', 'Chennai', 'Sep 2026 to now', 'I shoot footwear and fashion videos with models, then edit them into Reels and campaigns.', []),
    ('Freelance', 'Video producer', 'Remote', 'Mar 2026 to Aug 2026', 'Reels, YouTube and corporate videos for brands, and content for political media teams.', [('Corporate work', CANVA), ('AI creative work', DRIVE)]),
    ('Pine Labs', 'Video editor, internship', 'Bengaluru and Noida', 'Jul 2025 to Feb 2026', 'Leadership interviews, company updates and multi-camera tech events.', [('See the films', 'pine-labs/')]),
    ('Jesus Redeems', 'Multimedia creator', 'Tuticorin', 'Jun 2024 to Aug 2025', 'Edited 250+ videos, filmed live events, and designed posters and thumbnails.', [('See the films', 'jesus-redeems/')]),
    ('Third Eye Studio', 'Candid photographer and videographer', 'Coimbatore', 'Jul 2023 to Dec 2023', 'Candid photos, and commercial, event and promo videos.', []),
]
early = [
    ('Britto Seafoods', 'Account manager', 'Jan 2021 to Dec 2021'),
    ('Andrus Traders', 'Account manager', 'May 2019 to Dec 2021'),
]
def job(i, j):
    name, role, place, when, did, links = j
    lk = ''.join(f'<a href="{u}"{" target=_blank rel=noopener" if u.startswith("http") else ""}>{t}</a>' for t, u in links)
    return f'''                <li class="job{" now" if i == 0 else ""}">
                    <p class="job-when">{when}</p>
                    <div class="job-who"><h3>{e(name)}</h3><p>{e(role)}, {e(place)}</p></div>
                    <div class="job-did"><p>{e(did)}</p>{f"<p class=job-links>{lk}</p>" if lk else ""}</div>
                </li>'''

skills = [
    ('Edit', 'Premiere Pro, DaVinci Resolve, multi-camera cuts'),
    ('Motion', 'After Effects, motion graphics, AI-assisted 2D animation'),
    ('Colour', 'DaVinci Resolve grading and LUTs'),
    ('Camera', 'Product and model shoots, 4K, lighting, events'),
    ('Sound', 'Sound design, noise cleanup, voiceover, foley'),
    ('AI', 'Images, video, compositing, Claude-assisted animation'),
    ('Design', 'Photoshop, Illustrator, posters, branding'),
    ('Direction', 'Storytelling, visual direction, organised project files'),
]
im = lambda n, c='': f'<img{f" class={c}" if c else ""} src="assets/home/skill-{n}.webp" alt="" loading="lazy">'
# a small picture beside each skill that does the skill once (home.css, home.js)
demos = {
    'Edit': im('edit', 'half-a') + im('edit', 'half-b') + '<i class="cut"></i>',
    'Motion': '<img src="assets/home/skill-motion.webp" alt="" loading="lazy"><video data-src="assets/home/skill-motion.mp4" muted playsinline preload="none" tabindex="-1"></video>',
    'Colour': im('colour-af') + im('colour-bf', 'raw') + '<i class="cut"></i>',
    'Camera': im('camera') + '<i class="frame"></i>',
    'Sound': ''.join(f'<i style="--h:{h}%;--d:{n * 45}ms"></i>' for n, h in enumerate([22, 48, 34, 72, 90, 56, 30, 64, 96, 70, 42, 80, 52, 26, 60, 38])),
    'AI': im('ai-af') + im('ai-bf', 'raw'),
    'Design': im('design', 'part-a') + im('design', 'part-b') + im('design', 'part-c'),
    'Direction': im('direction-1') + im('direction-2') + im('direction-3'),
}
tools = json.load(open(R + 'data/tools.json'))
training = [
    ('Diploma in Multimedia Production', 'New Life Media Academy, 2024'),
    ('Bachelor of Commerce', 'Indo Asian Academy Institute of Management, 2019'),
    ('Adobe Creative Suite Mastery', 'Certificate'),
    ('AI Video Generation and Media Tools', 'Certificate'),
]
social = [('LinkedIn', 'https://www.linkedin.com/in/j-semon'), ('Instagram', 'https://www.instagram.com/semon_jacob/'), ('YouTube', 'https://www.youtube.com/@semonjacob'), ('Facebook', 'https://www.facebook.com/semon.jacob'), ('GitHub', 'https://github.com/semonjacob')]
NL = '\n'

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Semon Jacob | Video Editor and Motion Designer</title>
    <meta name="description" content="Semon Jacob shoots, edits, grades and finishes films. See work for Pine Labs and Jesus Redeems.">
    <meta name="author" content="Semon Jacob">
    <meta name="theme-color" content="#dfe0e1">
    <link rel="canonical" href="https://semonjacob.github.io/Portfolio/">

    <meta property="og:title" content="Semon Jacob | Video Editor and Motion Designer">
    <meta property="og:description" content="I shoot, edit, grade and finish films.">
    <meta property="og:image" content="https://semonjacob.github.io/Portfolio/assets/images/profile.jpg">
    <meta property="og:image:width" content="1280">
    <meta property="og:image:height" content="1280">
    <meta property="og:image:alt" content="Semon Jacob">
    <meta property="og:url" content="https://semonjacob.github.io/Portfolio/">
    <meta property="og:type" content="website">
    <meta name="twitter:card" content="summary">

    <link rel="icon" href="assets/images/favicon.svg" type="image/svg+xml">
    <link rel="apple-touch-icon" href="assets/images/apple-touch-icon.png">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anybody:wdth,wght@50..150,400..900&family=Instrument+Sans:wght@400..700&family=Poppins:wght@400;500;600&family=Anek+Tamil:wdth,wght@80,400..800&family=Archivo:wdth,wght@118,400..700&display=swap">
    <link rel="stylesheet" href="assets/home/home.css">
</head>
<body id="home">
    <a class="skip" href="#projects">Skip to projects</a>

    <header class="top">
        <a class="top-name" href="#home">Semon Jacob</a>
        <nav aria-label="Main">
            <a href="#projects">Projects</a>
            <a href="#experience">Experience</a>
            <a href="#skills">Skills</a>
            <a href="#contact">Contact</a>
        </nav>
    </header>

    <main>
        <section class="edit" id="edit" aria-label="Introduction">
            <div class="intro">
                <h1>Semon <span>Jacob</span></h1>
                <p>I shoot, edit, grade and finish films.</p>
                <div class="intro-links">
                    <a class="btn" href="#projects">See projects</a>
                    <a class="btn plain" href="assets/resume/Semon_Jacob_Resume.pdf">Resume (PDF)</a>
                </div>
            </div>

            <div class="monitor">
                <a class="screen" id="screen" href="#about">
                    {(NL + ' ' * 20).join(frames)}
                    <video id="film" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video>
                </a>
                <div class="monitor-bar">
                    <button type="button" id="play" aria-label="Pause" hidden>
                        <svg class="i-pause" width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>
                        <svg class="i-play" width="20" height="20" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4.5v15a1 1 0 0 0 1.5.86l12.5-7.5a1 1 0 0 0 0-1.72L8.5 3.64A1 1 0 0 0 7 4.5z"/></svg>
                    </button>
                    <p><b id="nowName">Semon Jacob</b> <span id="nowClient">Video editor and motion designer</span></p>
                    <a id="nowLink" href="#about">Open</a>
                </div>
            </div>

            <div class="timeline">
                <div class="heads" aria-hidden="true"><span>Pine Labs</span><span>Jesus Redeems</span><span>Sound</span></div>
                <div class="tracks" id="tracks">
                    <div class="lanes" aria-hidden="true">
                        {(NL + ' ' * 24).join(clips)}
                        <svg class="wave" viewBox="0 0 1200 34" preserveAspectRatio="none"><path d="{bars}" stroke="currentColor" stroke-width="2.4" fill="none"/></svg>
                    </div>
                    <span class="playhead" aria-hidden="true"></span>
                    <input type="range" id="scrub" min="0" max="100" step="0.1" value="0" aria-label="Scrub through the films" aria-valuetext="Semon Jacob">
                </div>
            </div>
        </section>

        <section class="projects" id="projects">
            <h2>Projects</h2>
            <div class="brands">
                <a class="brand brand-pine" href="pine-labs/" data-fill="#013939">
                    <span class="brand-text"><strong>Pine Labs</strong><span>Event films, people stories, motion graphics</span><span class="brand-go">Open {ARROW}</span></span>
                    <span class="brand-media"><img src="assets/stills/cp_noida/cp_noida_af2.webp" alt="" width="1200" height="675" loading="lazy"><video data-src="assets/home/card-pine.mp4" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video></span>
                </a>
                <a class="brand brand-jesus" href="jesus-redeems/" data-fill="#1a1260">
                    <span class="brand-text"><strong>Jesus Redeems</strong><span>Church history, worship, news shorts</span><span class="brand-go">Open {ARROW}</span></span>
                    <span class="brand-media"><img src="assets/brands/jesus-redeems/episode-1.webp" alt="" width="1280" height="720" loading="lazy"><video data-src="assets/home/card-jesus.mp4" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video></span>
                </a>
                <a class="brand brand-more" href="more-work/" data-fill="#9c4a26">
                    <span class="brand-text"><strong>More work</strong><span>Podcast reels, food retouching, logo animation</span><span class="brand-go">Open {ARROW}</span></span>
                    <span class="brand-media"><img src="assets/brands/more-work/podcast-full.webp" alt="" width="1280" height="720" loading="lazy"><video data-src="assets/home/card-more.mp4" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video></span>
                </a>
            </div>
        </section>

        <section class="experience" id="experience">
            <h2>Experience</h2>
            <ol class="jobs">
{NL.join(job(i, j) for i, j in enumerate(jobs))}
            </ol>
            <h3 class="early-title">Before video</h3>
            <ul class="early">
{NL.join(f'                <li><span>{w}</span> <b>{e(n)}</b> <span>{r}</span></li>' for n, r, w in early)}
            </ul>
        </section>

        <section class="skills" id="skills">
            <h2 id="about">What I do</h2>
            <dl>
{NL.join(f"                <div class='do-{a.lower()}'><dt>{a}</dt><dd>{b}</dd><dd class='demo' aria-hidden='true'>{demos[a]}</dd></div>" for a, b in skills)}
            </dl>
            <div class="dock" id="dock">
                <ul aria-label="Apps I use">
{NL.join(f'                    <li><a href="{t["url"]}" target="_blank" rel="noopener" aria-label="{e(t["name"])}"><img src="assets/tools/{t["name"].lower().replace(" ", "-")}.webp" alt="" width="256" height="256" loading="lazy"></a></li>' for t in tools)}
                </ul>
                <span class="dock-name" aria-hidden="true"></span>
            </div>
        </section>

        <section class="training" id="education">
            <h2>Training</h2>
            <ul>
{NL.join(f"                <li><b>{e(a)}</b> {e(b)}</li>" for a, b in training)}
            </ul>
            <p>I work in Tamil and English.</p>
        </section>

        <section class="contact" id="contact">
            <div class="contact-text">
                <h2>Need a hand? <br>I have nine.</h2>
                <div class="dock">
                    <ul>
                        <li><a href="mailto:semonjeyakumar@gmail.com?subject=Portfolio%20Inquiry" aria-label="semonjeyakumar@gmail.com"><img src="assets/social/gmail.webp" alt="" width="256" height="256" loading="lazy"></a></li>
                        {"".join(f'<li><a href="{u}" target="_blank" rel="noopener" aria-label="{n}"><img src="assets/social/{n.lower()}.webp" alt="" width="256" height="256" loading="lazy"></a></li>' for n, u in social)}
                    </ul>
                    <span class="dock-name" aria-hidden="true"></span>
                </div>
            </div>
            <form id="contactForm" action="https://api.web3forms.com/submit" method="POST">
                <input type="hidden" name="access_key" value="8d954362-2506-42d3-b6d5-d9eb09a783ae">
                <input type="hidden" name="subject" value="[Portfolio Contact] New message from the Semon Jacob portfolio">
                <input type="hidden" name="from_name" value="Semon Jacob Portfolio">
                <label for="name">Your name</label>
                <input type="text" id="name" name="name" autocomplete="name" required>
                <label for="email">Your email</label>
                <input type="email" id="email" name="email" autocomplete="email" required>
                <label for="message">What do you need?</label>
                <textarea id="message" name="message" rows="4" required></textarea>
                <button class="btn" type="submit">Send message</button>
                <p id="formNote" role="status"></p>
            </form>
        </section>
    </main>

    <footer>© 2026 Semon Jacob</footer>

    <script src="assets/home/home.js"></script>
    <script src="assets/brands/brand.js"></script>
</body>
</html>
'''
open(R + 'index.html', 'w', encoding='utf8').write(page)
print(len(page), 'characters')
