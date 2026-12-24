// Home page: the playable edit on the first screen, and the contact form
(function () {
    'use strict';
    const $ = (s) => document.querySelector(s);

    // ----- The edit: the playhead moves, the monitor cuts to the film under it -----
    const edit = $('#edit');
    const tracks = $('#tracks');
    const scrub = $('#scrub');
    const play = $('#play');
    const screen = $('#screen');
    const frames = [...screen.querySelectorAll('img')];
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
    // No moving pictures for people who asked for less motion or are saving data
    const still = calm || Boolean(navigator.connection?.saveData);
    const film = $('#film');
    const hasFilms = !still && frames.some((f) => f.dataset.clip);
    // Films need a little longer on screen than photos
    const LOOP_MS = hasFilms ? 45000 : 30000;
    let at = 0;
    let shown = 0;
    let playing = !calm;
    let onScreen = true;

    const load = (img) => {
        if (img.dataset.src) {
            img.src = img.dataset.src;
            delete img.dataset.src;
        }
    };

    // The photo stays underneath until its film is really playing
    const cueFilm = (shot) => {
        film.classList.remove('on');
        film.pause();
        if (still || !shot.dataset.clip) return;
        film.src = shot.dataset.clip;
        film.play().catch(() => {});
    };
    film.addEventListener('playing', () => film.classList.add('on'));

    const seek = (x) => {
        at = x;
        tracks.style.setProperty('--t', x + '%');
        const next = frames.findLastIndex((f) => Number(f.dataset.start) <= x + 0.01);
        load(frames[(next + 1) % frames.length]);
        if (next === shown) return;
        const shot = frames[next];
        load(shot);
        frames[shown].classList.remove('on');
        shot.classList.add('on');
        shown = next;
        $('#nowName').textContent = shot.dataset.name;
        $('#nowClient').textContent = shot.dataset.client;
        $('#nowLink').href = shot.dataset.link;
        screen.href = shot.dataset.link;
        scrub.setAttribute('aria-valuetext', shot.dataset.name);
        cueFilm(shot);
    };

    const setPlaying = (on) => {
        playing = on;
        edit.classList.toggle('is-paused', !on);
        play.setAttribute('aria-label', on ? 'Pause' : 'Play');
        if (!film.classList.contains('on')) return;
        if (on) film.play().catch(() => {});
        else film.pause();
    };

    play.hidden = false;
    setPlaying(playing);
    play.addEventListener('click', () => setPlaying(!playing));
    scrub.addEventListener('pointerdown', () => setPlaying(false));
    scrub.addEventListener('input', () => {
        setPlaying(false);
        seek(Number(scrub.value));
    });
    new IntersectionObserver((entries) => {
        onScreen = entries.at(-1).isIntersecting;
        if (!film.classList.contains('on')) return;
        if (onScreen && playing) film.play().catch(() => {});
        else film.pause();
    }).observe(edit);

    let last = performance.now();
    const run = (now) => {
        const dt = Math.max(0, Math.min(now - last, 60));
        last = now;
        if (playing && onScreen) {
            seek((at + (dt / LOOP_MS) * 100) % 100);
            scrub.value = at;
        }
        requestAnimationFrame(run);
    };
    requestAnimationFrame(run);

    // ----- Clips on the project cards and in the skills list -----
    const start = (video) => {
        if (still) return;
        if (video.dataset.src) {
            video.src = video.dataset.src;
            delete video.dataset.src;
        }
        video.play().catch(() => {});
    };
    const canHover = matchMedia('(hover: hover)').matches;

    // Mouse or keyboard: the card under it plays. Touch: the card in the middle of the screen plays
    document.querySelectorAll('.brand').forEach((card) => {
        const video = card.querySelector('video');
        const stop = () => {
            video.classList.remove('on');
            video.pause();
        };
        video.addEventListener('playing', () => video.classList.add('on'));
        card.addEventListener('focus', () => start(video));
        card.addEventListener('blur', stop);
        if (canHover) {
            card.addEventListener('pointerenter', () => {
                if (!video.classList.contains('on')) video.currentTime = 0;
                start(video);
            });
            card.addEventListener('pointerleave', stop);
        } else {
            new IntersectionObserver((entries) => {
                if (entries.at(-1).isIntersecting) start(video);
                else stop();
            }, { rootMargin: '-35% 0px -35% 0px' }).observe(video);
        }
    });

    // Each skill picture does its skill once in view, and again under the pointer
    if (!calm) {
        const show = (row) => {
            row.classList.remove('run');
            row.getBoundingClientRect();
            row.classList.add('run');
            const video = row.querySelector('video');
            if (video) {
                video.currentTime = 0;
                start(video);
            }
        };
        const seen = new IntersectionObserver((entries) => entries.forEach((entry) => {
            if (entry.isIntersecting) show(entry.target);
        }), { threshold: 1, rootMargin: '0px 0px -8% 0px' });
        document.querySelectorAll('.skills dl > div').forEach((row) => {
            seen.observe(row);
            if (canHover) row.addEventListener('pointerenter', () => show(row));
        });
    }

    // Icons jump in one after another, like apps opening
    const launch = (icons) => icons.forEach((icon, i) => icon.animate([
        { transform: 'translateY(60%) scale(0)', easing: 'cubic-bezier(.2, .8, .3, 1)' },
        { transform: 'translateY(-55%) scale(1)', offset: 0.42, easing: 'cubic-bezier(.6, 0, .9, .5)' },
        { transform: 'none', offset: 0.68, easing: 'cubic-bezier(.2, .8, .3, 1)' },
        { transform: 'translateY(-16%)', offset: 0.84, easing: 'cubic-bezier(.6, 0, .9, .5)' },
        { transform: 'none' }
    ], { duration: 820, delay: i * 65, fill: 'backwards' }));

    // ----- The Docks: launch bounce, one wave, then they follow the pointer -----
    const makeDock = (dock) => {
        const dockName = dock.querySelector('.dock-name');
        const apps = [...dock.querySelectorAll('a')];
        const spot = { x: 0, y: 0 };   // where the swell is
        const goal = { x: 0, y: 0 };   // where it is heading
        let swell = 0;                 // 0 = flat, 1 = full size
        let swellGoal = 0;
        let wave = null;
        let dockFrame = 0;
        let slots = [];
        let oneRow = true;
        let room = 0;                  // free space beside the Dock, so it never grows off the page

        const measure = () => {
            const box = dock.getBoundingClientRect();
            slots = apps.map((a) => {
                const li = a.parentElement.getBoundingClientRect();
                return { x: li.left - box.left + li.width / 2, y: li.top - box.top + li.height / 2, w: li.width };
            });
            oneRow = slots.at(-1).y - slots[0].y < 4;
            room = Math.max(0, Math.min(box.left, document.documentElement.clientWidth - box.right) - 4);
        };

        const drawDock = () => {
            const size = slots[0].w;
            const reach = size * (oneRow ? 1.25 : 0.95);
            const near = slots.map((s) => Math.exp(-(((s.x - spot.x) ** 2 + (oneRow ? 0 : (s.y - spot.y) ** 2)) / reach ** 2)));
            const full = oneRow ? Math.min(0.75, (2 * room) / (size * near.reduce((sum, n) => sum + n, 0))) : 0.3;
            const most = full * swell * (calm ? 0 : 1);
            const extra = near.map((n) => n * most * size);
            // On one row the neighbours slide aside, like the real Dock
            const total = oneRow ? extra.reduce((sum, v) => sum + v, 0) : 0;
            let before = 0;
            let top = 0;
            const moved = apps.map((a, i) => {
                const x = oneRow ? before + extra[i] / 2 - total / 2 : 0;
                before += extra[i];
                a.style.transform = most > 0.001 ? `translateX(${x.toFixed(2)}px) scale(${(1 + near[i] * most).toFixed(4)})` : '';
                a.parentElement.style.zIndex = most > 0.001 ? Math.round(near[i] * 10) : '';
                if (near[i] > near[top]) top = i;
                return x;
            });
            dock.style.setProperty('--l', total / 2 + 'px');
            dock.style.setProperty('--r', total / 2 + 'px');
            dockName.classList.toggle('on', swellGoal === 1 && swell > 0.35);
            if (swellGoal === 1) {
                const label = apps[top].getAttribute('aria-label');
                if (dockName.textContent !== label) dockName.textContent = label;
                const half = dockName.offsetWidth / 2;
                const x = Math.max(half, Math.min(dock.offsetWidth - half, slots[top].x + moved[top]));
                // Several rows: keep the name above the whole Dock so it never covers an icon
                const y = oneRow ? slots[top].y - size / 2 - extra[top] - 10 : slots[0].y - size * 0.8 - 6;
                dockName.style.transform = `translate(${x}px, ${y}px) translate(-50%, -100%)`;
            }
        };

        const stepDock = (now) => {
            if (wave) {
                // Walk from icon to icon; every second row runs backwards so it never jumps
                const p = (now - wave.start) / wave.time;
                if (p >= 1) { wave = null; swellGoal = 0; }
                else {
                    const at = Math.max(0, p) * (wave.path.length - 1);
                    const a = wave.path[Math.floor(at)];
                    const b = wave.path[Math.ceil(at)];
                    goal.x = a.x + (b.x - a.x) * (at % 1);
                    goal.y = a.y + (b.y - a.y) * (at % 1);
                }
            }
            const ease = calm ? 1 : 0.24;
            spot.x += (goal.x - spot.x) * ease;
            spot.y += (goal.y - spot.y) * ease;
            swell += (swellGoal - swell) * (calm ? 1 : 0.16);
            const still = !wave && Math.abs(swellGoal - swell) < 0.002 && Math.abs(goal.x - spot.x) + Math.abs(goal.y - spot.y) < 0.2;
            if (still) swell = swellGoal;
            drawDock();
            dockFrame = still ? 0 : requestAnimationFrame(stepDock);
        };
        const wakeDock = () => { if (!dockFrame) dockFrame = requestAnimationFrame(stepDock); };

        const pointAt = (x, y) => {
            if (!slots.length) measure();
            wave = null;
            goal.x = x;
            goal.y = y;
            if (swell < 0.05) Object.assign(spot, goal);
            swellGoal = 1;
            wakeDock();
        };
        const restDock = () => { wave = null; swellGoal = 0; wakeDock(); };

        dock.addEventListener('pointermove', (e) => {
            const box = dock.getBoundingClientRect();
            pointAt(e.clientX - box.left, e.clientY - box.top);
        });
        dock.addEventListener('pointerleave', restDock);
        dock.addEventListener('focusin', (e) => {
            if (!e.target.matches(':focus-visible')) return;
            if (!slots.length) measure();
            const s = slots[apps.indexOf(e.target)];
            pointAt(s.x, s.y);
        });
        dock.addEventListener('focusout', restDock);
        addEventListener('resize', () => { slots = []; swell = swellGoal = 0; wave = null; dockName.style.transform = ''; measure(); drawDock(); });

        if (!calm) {
            new IntersectionObserver((entries, seen) => {
                if (!entries.at(-1).isIntersecting) return;
                seen.disconnect();
                measure();
                launch(apps.map((a) => a.firstElementChild));
                setTimeout(() => {
                    if (swellGoal) return;
                    const rows = [...new Set(slots.map((s) => Math.round(s.y)))];
                    const path = rows.flatMap((y, n) => {
                        const row = slots.filter((s) => Math.round(s.y) === y);
                        return n % 2 ? row.reverse() : row;
                    });
                    Object.assign(spot, { x: path[0].x, y: path[0].y });
                    wave = { path, start: performance.now(), time: apps.length * 240 };
                    swellGoal = 1;
                    wakeDock();
                }, 820 + apps.length * 65);
            }, { threshold: 0.6 }).observe(dock);
        }
    };
    document.querySelectorAll('.dock').forEach(makeDock);

    // ----- Contact form -----
    const form = $('#contactForm');
    const note = $('#formNote');
    const send = form.querySelector('button');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const data = new FormData(form);
        send.disabled = true;
        send.textContent = 'Sending…';
        note.textContent = '';
        try {
            const res = await fetch(form.action, { method: 'POST', body: data });
            const reply = await res.json();
            if (!res.ok || !reply.success) throw new Error('not sent');
            form.reset();
            note.textContent = 'Message sent. I’ll reply by email.';
        } catch {
            const link = document.createElement('a');
            const body = `${data.get('message')}\n\n${data.get('name')}\n${data.get('email')}`;
            link.href = `mailto:semonjeyakumar@gmail.com?subject=${encodeURIComponent('Portfolio message from ' + data.get('name'))}&body=${encodeURIComponent(body)}`;
            link.textContent = 'Send it from your email app';
            note.replaceChildren('The message didn’t go through. ', link);
        }
        send.disabled = false;
        send.textContent = 'Send message';
    });

    // ----- The header: its playhead slides to the section being read -----
    const top = $('.top');
    const marks = [...top.querySelectorAll('nav a')].map((link) => ({ link, section: $(link.getAttribute('href')) }));
    let queued = false;
    const place = () => {
        queued = false;
        const bar = top.getBoundingClientRect();
        const line = bar.bottom + innerHeight * 0.25;
        const atEnd = scrollY > 0 && innerHeight + scrollY >= document.documentElement.scrollHeight - 4;
        const now = atEnd ? marks.at(-1) : marks.findLast((m) => m.section.getBoundingClientRect().top <= line);
        marks.forEach((m) => {
            if (m === now) m.link.setAttribute('aria-current', 'true');
            else m.link.removeAttribute('aria-current');
        });
        top.classList.toggle('is-moving', scrollY > 8);
        top.classList.toggle('has-mark', Boolean(now));
        if (now) {
            const box = now.link.getBoundingClientRect();
            top.style.setProperty('--mark', `${box.left - bar.left + box.width / 2}px`);
        }
    };
    const queue = () => {
        if (!queued) requestAnimationFrame(place);
        queued = true;
    };
    addEventListener('scroll', queue, { passive: true });
    addEventListener('resize', queue);
    document.fonts?.ready.then(queue);
    place();
})();
