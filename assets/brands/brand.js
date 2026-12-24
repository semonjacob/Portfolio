// Shared behaviour for the brand pages: video player, grade slider, episode picker, page change
(function () {
    'use strict';
    const $ = (s, r = document) => r.querySelector(s);
    const $$ = (s, r = document) => [...r.querySelectorAll(s)];

    // ----- Visitor counter (GoatCounter, no cookies) -----
    // Put the site code here, for example 'semon' for semon.goatcounter.com. Empty means off
    const COUNTER = '';
    if (COUNTER && location.hostname === 'semonjacob.github.io') {
        const counter = document.createElement('script');
        counter.async = true;
        counter.src = 'https://gc.zgo.at/count.js';
        counter.dataset.goatcounter = `https://${COUNTER}.goatcounter.com/count`;
        document.head.append(counter);
    }
    const countFilm = (title) => window.goatcounter?.count?.({ path: `film: ${title}`, title, event: true });

    // ----- Video player -----
    // Links carry data-video="yt:ID" or "gd:ID"; without JavaScript they open the original video
    const player = $('#player');
    const embed = (ref) => {
        const id = ref.slice(3);
        return ref.startsWith('yt:')
            ? `https://www.youtube-nocookie.com/embed/${id}?autoplay=1&rel=0&playsinline=1`
            : `https://drive.google.com/file/d/${id}/preview`;
    };

    if (player && player.showModal) {
        const slot = $('.player-screen', player);
        const title = $('.player-title', player);
        const source = $('.player-source', player);

        document.addEventListener('click', (e) => {
            const link = e.target.closest('[data-video]');
            if (!link || e.metaKey || e.ctrlKey || e.shiftKey) return;
            e.preventDefault();
            const frame = document.createElement('iframe');
            frame.src = embed(link.dataset.video);
            frame.title = link.dataset.title;
            frame.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
            frame.allowFullscreen = true;
            slot.replaceChildren(frame);
            title.textContent = link.dataset.title;
            source.href = link.href;
            player.classList.toggle('is-tall', 'tall' in link.dataset);
            player.showModal();
            countFilm(link.dataset.title);
        });
        player.addEventListener('close', () => slot.replaceChildren());
        player.addEventListener('click', (e) => {
            if (e.target === player || e.target.closest('.player-close')) player.close();
        });
    }

    // ----- Before / after slider -----
    const grade = $('#grade');
    if (grade) {
        const range = $('input', grade);
        const before = $('.grade-before', grade);
        const after = $('.grade-after', grade);
        const strips = $('.strips');
        const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
        let wipe = 0;
        let picked = '';

        const set = (x) => {
            range.value = x;
            grade.style.setProperty('--x', x + '%');
        };
        const stopWipe = () => cancelAnimationFrame(wipe);
        range.addEventListener('pointerdown', stopWipe);
        range.addEventListener('input', () => { stopWipe(); set(range.value); });

        // A picked shot opens ungraded, then the grade wipes across
        const playWipe = () => {
            stopWipe();
            if (calm) { set(50); return; }
            let from = 0;
            const step = (now) => {
                from = from || now;
                const t = Math.min((now - from) / 1100, 1);
                set(100 - 50 * (1 - (1 - t) ** 4));
                if (t < 1) wipe = requestAnimationFrame(step);
            };
            wipe = requestAnimationFrame(step);
        };

        strips.addEventListener('click', (e) => {
            const btn = e.target.closest('.grade-pick');
            if (!btn) return;
            const shot = btn.dataset.still;
            const base = '../assets/' + (strips.dataset.folder || 'stills/') + shot;
            picked = shot;
            $$('.grade-pick').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.still === shot)));
            before.src = base.replace('*', 'bf');
            after.src = base.replace('*', 'af');
            before.alt = btn.dataset.name + ', before grading';
            after.alt = btn.dataset.name + ', after grading';
            stopWipe();
            set(100);
            Promise.allSettled([before.decode(), after.decode()]).then(() => {
                if (picked === shot) playWipe();
            });
        });

        // Running film strips. They hold under the pointer, on keyboard focus and while swiping
        if (!calm && !strips.dataset.static) {
            const FRAME = 240;
            const SPEED = 38;
            const toggle = $('.strips-toggle');
            let paused = false;
            let onScreen = false;

            toggle.hidden = false;
            toggle.addEventListener('click', () => {
                paused = !paused;
                toggle.textContent = paused ? 'Run the film strip' : 'Pause the film strip';
            });
            new IntersectionObserver((entries) => { onScreen = entries.at(-1).isIntersecting; }).observe(strips);

            const rows = $$('.strip').map((el, i) => {
                const film = $('.strip-film', el);
                const frames = [...film.children];
                const length = frames.length * FRAME;
                for (let n = 0; n < 3; n += 1) {
                    frames.forEach((frame) => {
                        const copy = frame.cloneNode(true);
                        copy.tabIndex = -1;
                        copy.setAttribute('aria-hidden', 'true');
                        film.append(copy);
                    });
                }
                const row = { el, length, speed: i ? -SPEED : SPEED, x: i ? length : 0, hover: false, restUntil: 0 };
                el.scrollLeft = row.x;
                el.addEventListener('pointerenter', (e) => { row.hover = e.pointerType === 'mouse'; });
                el.addEventListener('pointerleave', () => { row.hover = false; });
                ['touchstart', 'touchmove', 'touchend', 'wheel'].forEach((type) => {
                    el.addEventListener(type, () => { row.restUntil = performance.now() + 2500; }, { passive: true });
                });
                return row;
            });

            let last = performance.now();
            const run = (now) => {
                const dt = Math.min(now - last, 60) / 1000;
                last = now;
                rows.forEach((row) => {
                    if (paused || !onScreen || row.hover || now < row.restUntil || $(':focus-visible', row.el)) {
                        row.x = row.el.scrollLeft;
                        return;
                    }
                    row.x += row.speed * dt;
                    if (row.x >= row.length * 2) row.x -= row.length;
                    if (row.x < 1 && row.speed < 0) row.x += row.length;
                    row.el.scrollLeft = row.x;
                });
                requestAnimationFrame(run);
            };
            requestAnimationFrame(run);
        }
    }

    // ----- How I made it: builds the shot once in view, then the steps are buttons -----
    const made = $('#made');
    if (made) {
        const steps = $$('.made-steps button', made);
        let timer = 0;
        const show = (n) => {
            made.dataset.step = n;
            steps.forEach((b, i) => b.setAttribute('aria-pressed', String(i === n)));
        };
        steps.forEach((b, i) => b.addEventListener('click', () => {
            clearTimeout(timer);
            timer = -1;
            show(i);
        }));
        if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
            show(0);
            const watch = new IntersectionObserver((entries) => {
                if (!entries.at(-1).isIntersecting) return;
                watch.disconnect();
                const next = (n) => {
                    if (timer === -1) return;
                    show(n);
                    if (n < steps.length - 1) timer = setTimeout(next, 1700, n + 1);
                };
                if (timer !== -1) timer = setTimeout(next, 1100, 1);
            }, { threshold: 0.6 });
            watch.observe($('.made-shot', made));
        }
    }

    // ----- Episode picker -----
    const stage = $('#stage');
    if (stage) {
        $$('.episode').forEach((btn) => btn.addEventListener('click', () => {
            $$('.episode').forEach((b) => b.setAttribute('aria-pressed', String(b === btn)));
            const n = btn.dataset.n;
            const url = 'https://www.youtube.com/watch?v=' + btn.dataset.id;
            $('#stagePoster').src = `../assets/brands/jesus-redeems/episode-${n}.webp`;
            $('#stagePoster').alt = `Church History episode ${n} poster`;
            $('#stageName').textContent = `Episode ${n}, ${btn.dataset.when}`;
            $$('[data-stage-link]').forEach((a) => {
                a.href = url;
                a.dataset.video = 'yt:' + btn.dataset.id;
                a.dataset.title = `Church History, episode ${n}`;
            });
            $('#stagePlay').textContent = `Play episode ${n}`;
        }));
    }

    // ----- Brand colour fills the screen, then the next page opens on that colour -----
    const still = matchMedia('(prefers-reduced-motion: reduce)');
    document.addEventListener('click', (e) => {
        const link = e.target.closest('a[data-fill]');
        if (!link || still.matches || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey) return;
        e.preventDefault();
        const box = link.getBoundingClientRect();
        const x = e.clientX || box.left + box.width / 2;
        const y = e.clientY || box.top + box.height / 2;
        const reach = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
        const fill = document.createElement('div');
        fill.className = 'brand-fill';
        fill.style.cssText = `position:fixed;inset:0;z-index:100000;background:${link.dataset.fill};clip-path:circle(0 at ${x}px ${y}px);transition:clip-path .5s cubic-bezier(.7,0,.2,1)`;
        document.body.append(fill);
        fill.getBoundingClientRect();
        fill.style.clipPath = `circle(${Math.ceil(reach)}px at ${x}px ${y}px)`;
        setTimeout(() => { location.href = link.href; }, 480);
    });
    // Coming back with the browser's Back button
    addEventListener('pageshow', () => $$('.brand-fill').forEach((el) => el.remove()));
})();
