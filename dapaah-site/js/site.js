{
  // Header: solid background after scrolling, mobile menu toggle
  const top = document.querySelector('.top');
  const onScroll = () => top.classList.toggle('solid', scrollY > 40);
  onScroll(); addEventListener('scroll', onScroll, { passive: true });
  const menu = top.querySelector('.menu');
  menu.addEventListener('click', () => {
    const open = top.classList.toggle('open');
    menu.setAttribute('aria-expanded', open);
    menu.textContent = open ? 'Close' : 'Menu';
  });

  // Selected work filters
  const btns = document.querySelectorAll('.filters button');
  btns.forEach(b => b.addEventListener('click', () => {
    btns.forEach(x => x.setAttribute('aria-pressed', x === b));
    document.querySelectorAll('.cards.all .card').forEach(c => { c.hidden = b.dataset.f !== 'All' && c.dataset.k !== b.dataset.f; });
  }));

  // Contact form: preselect inquiry type from ?type=, honeypot, submit to endpoint
  const form = document.getElementById('contact');
  if (form) {
    const want = new URLSearchParams(location.search).get('type');
    const sel = form.querySelector('#f-type');
    if (want) [...sel.options].forEach(o => { if (o.text === want) sel.value = o.value; });
    const msg = form.querySelector('.form-msg');
    form.addEventListener('submit', async ev => {
      ev.preventDefault();
      if (form.website.value) return;  // bot
      if (!form.checkValidity()) { msg.textContent = 'Please add your name, a valid email and a few project details.'; return; }
      const url = form.dataset.endpoint;
      if (!url) { msg.textContent = 'The form isn\'t connected yet. Please email us directly for now.'; return; }
      try {
        const r = await fetch(url, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } });
        if (!r.ok) throw 0;
        form.reset(); msg.textContent = 'Thank you. We\'ll be in touch soon.';
      } catch { msg.textContent = 'That didn\'t send. Please try again or email us directly.'; }
    });
  }
}
{
  // Size the Chrome Heart stage like object-fit: cover, so overlays stay pinned to the artwork.
  const bg = document.querySelector('.hero-bg'), st = bg && bg.querySelector('.stage');
  if (st) {
    const fit = () => {
      const w = bg.clientWidth, h = bg.clientHeight, s = Math.max(w, h);
      st.style.width = s + 'px';
      st.style.left = (w - s) * (innerWidth > 700 ? .5 : .55) + 'px';
      st.style.top = (h - s) * .42 + 'px';
    };
    const heroRO = new ResizeObserver(fit); heroRO.observe(bg); fit();
  }
}
{
  // Click-to-play video embeds (keeps pages fast until someone presses play)
  document.querySelectorAll('.vid button').forEach(b => b.addEventListener('click', () => {
    const f = document.createElement('iframe');
    f.src = b.dataset.src; f.title = 'Video'; f.allow = 'autoplay; fullscreen; picture-in-picture'; f.allowFullscreen = true;
    b.replaceWith(f);
  }));
}
{
  // Video snippets: pause off-screen; tap opens the full video with sound in a lightbox
  const clips = document.querySelectorAll('.clip video');
  if (clips.length) {
    const reduce = false; // snippets are short, silent previews: play them even with reduced motion on (client request)
    const clipIO = new IntersectionObserver(es => es.forEach(en => {
      if (en.isIntersecting && !reduce) en.target.play().catch(() => {}); else en.target.pause();
    }), { threshold: .25 });
    clips.forEach(v => { if (reduce) v.removeAttribute('autoplay'); clipIO.observe(v); });
    const lb = document.createElement('div');
    lb.className = 'lb'; lb.hidden = true; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true');
    lb.innerHTML = '<button class="x" type="button">Close</button><video controls playsinline></video>';
    document.body.append(lb);
    const full = lb.querySelector('video');
    const close = () => { full.pause(); full.removeAttribute('src'); full.load(); lb.hidden = true; };
    lb.querySelector('.x').addEventListener('click', close);
    lb.addEventListener('click', ev => { if (ev.target === lb) close(); });
    addEventListener('keydown', ev => { if (ev.key === 'Escape' && !lb.hidden) close(); });
    document.querySelectorAll('.clip-btn').forEach(b => b.addEventListener('click', () => {
      full.src = b.dataset.full; full.setAttribute('aria-label', b.dataset.title);
      lb.hidden = false; full.play().catch(() => {});
    }));
  }
}
{
  // Homepage: the collage carries the logo, so the header logo waits until the hero has scrolled away
  const hero = document.querySelector('.has-collage'), bar = document.querySelector('.top');
  if (hero && bar) {
    bar.classList.add('home-top');
    const upd = () => bar.classList.toggle('past-hero', hero.getBoundingClientRect().bottom < 90);
    addEventListener('scroll', upd, { passive: true }); upd();
  }
}
