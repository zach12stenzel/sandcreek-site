// Sand Creek Outdoor Services — shared behavior
(() => {
  // Mobile menu
  const btn = document.querySelector('.menu-btn');
  const nav = document.querySelector('nav.main');
  if (btn && nav) btn.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    btn.setAttribute('aria-expanded', open);
  });

  // B-roll videos: respect reduced motion / data saver, lazy-load off-screen reels
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const saveData = navigator.connection && navigator.connection.saveData;
  const vids = document.querySelectorAll('video[data-broll]');
  const io = new IntersectionObserver((entries) => {
    entries.forEach(({ target: v, isIntersecting }) => {
      if (isIntersecting) {
        if (!v.src && v.dataset.src) v.src = v.dataset.src;
        if (!reduce && !saveData && !v.dataset.userPaused) v.play().catch(() => {});
      } else v.pause();
    });
  }, { threshold: 0.2 });
  vids.forEach(v => io.observe(v));

  document.querySelectorAll('.video-toggle').forEach(t => {
    const v = t.parentElement.querySelector('video');
    const sync = () => t.textContent = v.paused ? '▶ Play B-roll' : '❚❚ Pause';
    t.addEventListener('click', () => {
      if (v.paused) { delete v.dataset.userPaused; v.play(); } else { v.dataset.userPaused = 1; v.pause(); }
    });
    v.addEventListener('play', sync); v.addEventListener('pause', sync); sync();
  });

  // Scroll reveal
  const rio = new IntersectionObserver((es) => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); rio.unobserve(e.target); } }), { threshold: 0.12 });
  document.querySelectorAll('.reveal').forEach(el => rio.observe(el));

  // Gallery filters + lightbox
  const filters = document.querySelectorAll('.filters button');
  filters.forEach(b => b.addEventListener('click', () => {
    filters.forEach(x => x.classList.toggle('on', x === b));
    const f = b.dataset.filter;
    document.querySelectorAll('.masonry figure').forEach(fig => {
      fig.style.display = (f === 'all' || fig.dataset.cat === f) ? '' : 'none';
    });
  }));
  const lb = document.querySelector('.lightbox');
  if (lb) {
    const img = lb.querySelector('img');
    document.querySelectorAll('.masonry figure').forEach(fig => fig.addEventListener('click', () => {
      const i = fig.querySelector('img'); img.src = i.src; img.alt = i.alt; lb.classList.add('open');
    }));
    lb.addEventListener('click', (e) => { if (e.target !== img) lb.classList.remove('open'); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape') lb.classList.remove('open'); });
  }

  // Quote form: prefill from ?service= and from an AI design handed off by the Design Studio
  const form = document.querySelector('#quote-form');
  if (form) {
    const q = new URLSearchParams(location.search);
    const svc = q.get('service');
    if (svc) form.querySelectorAll('input[name="services"]').forEach(c => { if (c.value === svc) c.checked = true; });
    const design = sessionStorage.getItem('scos-design');
    if (q.get('design') && design) {
      try {
        const d = JSON.parse(design);
        form.querySelector('[name=message]').value = `AI Design Studio idea:\n${d.prompt}\n\nStyle: ${d.styles.join(', ') || 'n/a'}`;
        const prev = document.querySelector('#design-preview');
        if (prev && d.thumb) { prev.innerHTML = `<p class="notice">Your AI concept is attached to this request.</p><img src="${d.thumb}" alt="AI landscape concept" style="border-radius:10px;margin-top:8px">`; }
        form.querySelector('[name=design_thumb]').value = d.thumb || '';
      } catch {}
    }
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const fd = new FormData(form);
      if (fd.get('_gotcha')) return; // honeypot
      const status = form.querySelector('.form-status');
      const endpoint = form.dataset.endpoint;
      // Fallback when no form backend is live yet: open the visitor's email app or a text message to us.
      const handOff = () => {
        const lines = [...fd.entries()].filter(([k, v]) => v && !['_gotcha', 'design_thumb'].includes(k)).map(([k, v]) => `${k}: ${v}`);
        if (form.dataset.mailto) {
          location.href = `mailto:${form.dataset.mailto}?subject=${encodeURIComponent('Quote request — ' + (fd.get('name') || 'website'))}&body=${encodeURIComponent(lines.join('\n'))}`;
        } else {
          const sep = /iPad|iPhone|iPod|Macintosh/.test(navigator.userAgent) ? '&' : '?';
          location.href = `${form.dataset.sms}${sep}body=${encodeURIComponent('Quote request\n' + lines.join('\n'))}`;
          status.textContent = 'Opening a text message to us — or call (316) 416-5496.';
        }
      };
      if (!endpoint) return handOff();
      status.textContent = 'Sending…';
      const btn = form.querySelector('button[type=submit]'); btn.disabled = true;
      try {
        const r = await fetch(endpoint, { method: 'POST', body: fd, headers: { Accept: 'application/json' } });
        if ([404, 405, 501, 503].includes(r.status)) { status.textContent = ''; return handOff(); } // backend not set up yet
        if (!r.ok) {
          const msg = (await r.json().catch(() => ({}))).error;
          throw new Error(msg && !/_/.test(msg) ? msg : '');
        }
        form.reset(); sessionStorage.removeItem('scos-design');
        const prev = document.querySelector('#design-preview'); if (prev) prev.innerHTML = '';
        status.textContent = 'Thanks! We received your request and will reach out within one business day.';
      } catch (err) {
        status.textContent = err.message || 'Something went wrong. Please call or text us at (316) 416-5496.';
      } finally { btn.disabled = false; }
    });
  }

  const y = document.querySelector('#year'); if (y) y.textContent = new Date().getFullYear();
})();

// Home-page slideshows: autoplay crossfade, arrows, dots, swipe, pause
document.querySelectorAll('[data-slideshow]').forEach((ss, n) => {
  const slides = [...ss.querySelectorAll('.slide')];
  const dots = [...ss.querySelectorAll('.ss-dots button')];
  const pauseBtn = ss.querySelector('.ss-pause');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let i = 0, timer = null, paused = reduce, hover = false, visible = false;
  const show = k => {
    i = (k + slides.length) % slides.length;
    slides.forEach((s, j) => { s.classList.toggle('on', j === i); s.setAttribute('aria-hidden', j !== i); });
    dots.forEach((d, j) => d.classList.toggle('on', j === i));
    const next = slides[(i + 1) % slides.length];
    next && next.querySelectorAll('img').forEach(im => { im.loading = 'eager'; });
  };
  const stop = () => { clearInterval(timer); timer = null; };
  const start = () => { stop(); if (!paused && !hover && visible) timer = setInterval(() => show(i + 1), 4500); };
  const syncPause = () => { pauseBtn.textContent = paused ? '▶' : '❚❚'; pauseBtn.setAttribute('aria-label', paused ? 'Play slideshow' : 'Pause slideshow'); };
  ss.querySelector('.ss-prev').addEventListener('click', () => { show(i - 1); start(); });
  ss.querySelector('.ss-next').addEventListener('click', () => { show(i + 1); start(); });
  dots.forEach((d, j) => d.addEventListener('click', () => { show(j); start(); }));
  pauseBtn.addEventListener('click', () => { paused = !paused; syncPause(); start(); });
  ss.addEventListener('mouseenter', () => { hover = true; stop(); });
  ss.addEventListener('mouseleave', () => { hover = false; start(); });
  ss.addEventListener('focusin', () => { hover = true; stop(); });
  ss.addEventListener('focusout', () => { hover = false; start(); });
  let x0 = null;
  const stage = ss.querySelector('.ss-stage');
  stage.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, { passive: true });
  stage.addEventListener('touchend', e => {
    if (x0 === null) return; const dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 40) { show(i + (dx < 0 ? 1 : -1)); start(); }
  });
  new IntersectionObserver(es => es.forEach(en => { visible = en.isIntersecting; visible ? start() : stop(); }), { threshold: .3 }).observe(ss);
  // offset the two shows so they don't change at the same moment
  if (n % 2) setTimeout(() => { if (timer) start(); }, 2250);
  syncPause(); show(0);
});
