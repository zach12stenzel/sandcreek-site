// AI Landscape Design Studio — front end
// Talks to /api/visualize (Cloudflare Pages Function in /functions/api/visualize.js)
(() => {
  const $ = s => document.querySelector(s);
  const state = { mode: 'photo', photo: null, photoUrl: null, styles: new Set(), history: [], current: null };

  // Mode toggle: edit my photo vs. generate from description
  document.querySelectorAll('.mode-toggle button').forEach(b => b.addEventListener('click', () => {
    state.mode = b.dataset.mode;
    document.querySelectorAll('.mode-toggle button').forEach(x => x.classList.toggle('on', x === b));
    $('#photo-step').hidden = state.mode !== 'photo';
    updateBtn();
  }));

  // Photo upload (resized in-browser to keep uploads small and fast)
  const dz = $('#dropzone'), file = $('#photo');
  dz.addEventListener('click', () => file.click());
  dz.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); file.click(); } });
  ['dragenter', 'dragover'].forEach(ev => dz.addEventListener(ev, e => { e.preventDefault(); dz.classList.add('drag'); }));
  ['dragleave', 'drop'].forEach(ev => dz.addEventListener(ev, e => { e.preventDefault(); dz.classList.remove('drag'); }));
  dz.addEventListener('drop', e => e.dataTransfer.files[0] && loadPhoto(e.dataTransfer.files[0]));
  file.addEventListener('change', () => file.files[0] && loadPhoto(file.files[0]));

  async function loadPhoto(f) {
    if (!f.type.startsWith('image/')) return alert('Please choose a photo (JPG, PNG or HEIC exported as JPG).');
    const bmp = await createImageBitmap(f);
    const max = 1536, s = Math.min(1, max / Math.max(bmp.width, bmp.height));
    const c = document.createElement('canvas');
    c.width = Math.round(bmp.width * s); c.height = Math.round(bmp.height * s);
    c.getContext('2d').drawImage(bmp, 0, 0, c.width, c.height);
    state.photoUrl = c.toDataURL('image/jpeg', 0.86);
    state.photo = state.photoUrl.split(',')[1];
    dz.innerHTML = `<img src="${state.photoUrl}" alt="Your yard photo"><span>Photo ready — click to change</span>`;
    updateBtn();
  }

  // Style chips
  document.querySelectorAll('.style-chips button').forEach(b => b.addEventListener('click', () => {
    const on = b.classList.toggle('on');
    on ? state.styles.add(b.dataset.style) : state.styles.delete(b.dataset.style);
    b.setAttribute('aria-pressed', on);
    updateBtn();
  }));

  const prompt = $('#idea');
  prompt.addEventListener('input', updateBtn);
  function updateBtn() {
    const ok = (prompt.value.trim().length > 4 || state.styles.size) && (state.mode === 'text' || state.photo);
    $('#generate').disabled = !ok;
  }

  // Generate
  $('#generate').addEventListener('click', async () => {
    const canvas = $('#canvas');
    canvas.innerHTML = `<div class="placeholder"><div class="spinner"></div><b>Designing your yard…</b><p>This usually takes 10–30 seconds.</p></div>`;
    $('#generate').disabled = true;
    try {
      const body = {
        mode: state.mode,
        prompt: prompt.value.trim(),
        styles: [...state.styles],
        image: state.mode === 'photo' ? state.photo : null,
        turnstile: window.turnstile ? window.turnstile.getResponse() : undefined,
      };
      const r = await fetch('/api/visualize', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
      const data = await r.json().catch(() => ({}));
      if (!r.ok || !data.image) throw new Error(data.error || 'The designer is busy right now. Please try again in a minute.');
      const src = `data:${data.mime || 'image/png'};base64,${data.image}`;
      const item = { src, before: state.mode === 'photo' ? state.photoUrl : null, prompt: body.prompt, styles: body.styles, note: data.note };
      state.history.unshift(item);
      show(item);
      if (window.turnstile) window.turnstile.reset();
    } catch (err) {
      canvas.innerHTML = `<div class="placeholder"><b>We couldn't create that design.</b><p>${err.message}</p></div>`;
    } finally { updateBtn(); }
  });

  function show(item) {
    state.current = item;
    const canvas = $('#canvas');
    if (item.before) {
      canvas.innerHTML = `<div class="compare" id="compare"><img src="${item.before}" alt="Your yard before"><div class="after-wrap"><img src="${item.src}" alt="AI concept of your redesigned yard"></div><div class="handle"></div><span class="tag b">Before</span><span class="tag a">AI concept</span></div>`;
      wireCompare($('#compare'));
    } else {
      canvas.innerHTML = `<img src="${item.src}" alt="AI landscape concept" style="width:100%">`;
    }
    $('#result-actions').hidden = false;
    $('#ai-note').textContent = item.note || '';
    const h = $('#history');
    h.innerHTML = '';
    state.history.forEach(it => {
      const t = document.createElement('img');
      t.src = it.src; t.alt = 'Previous concept'; t.className = it === item ? 'on' : '';
      t.addEventListener('click', () => show(it));
      h.appendChild(t);
    });
  }

  function wireCompare(el) {
    const wrap = el.querySelector('.after-wrap'), handle = el.querySelector('.handle');
    const set = x => {
      const r = el.getBoundingClientRect();
      const p = Math.max(0, Math.min(100, ((x - r.left) / r.width) * 100));
      wrap.style.clipPath = `inset(0 0 0 ${p}%)`; handle.style.left = p + '%';
    };
    let drag = false;
    el.addEventListener('pointerdown', e => { drag = true; el.setPointerCapture(e.pointerId); set(e.clientX); });
    el.addEventListener('pointermove', e => drag && set(e.clientX));
    el.addEventListener('pointerup', () => drag = false);
  }

  $('#download').addEventListener('click', () => {
    if (!state.current) return;
    const a = document.createElement('a'); a.href = state.current.src; a.download = 'sand-creek-design-concept.png'; a.click();
  });

  // Hand the concept off to the quote form (thumbnail kept small for email/form services)
  $('#send-quote').addEventListener('click', async () => {
    if (!state.current) return;
    const img = new Image(); img.src = state.current.src; await img.decode();
    const c = document.createElement('canvas'); const s = 480 / img.width;
    c.width = 480; c.height = Math.round(img.height * s);
    c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
    sessionStorage.setItem('scos-design', JSON.stringify({ prompt: state.current.prompt, styles: state.current.styles, thumb: c.toDataURL('image/jpeg', 0.7) }));
    location.href = 'contact.html?design=1&service=Landscaping%20Installation#quote';
  });
})();
