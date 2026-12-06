/* Civil Works ERP · efectos de galaxia, corazones, paneles, notificaciones */
(function () {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- estrellas (canvas) ---------- */
  const cv = document.getElementById('stars');
  if (cv && !reduce) {
    const ctx = cv.getContext('2d');
    let W, H, stars = [], shooting = null;
    const resize = () => {
      W = cv.width = innerWidth; H = cv.height = innerHeight;
      stars = Array.from({ length: Math.min(220, Math.floor(W * H / 6500)) }, () => ({
        x: Math.random() * W, y: Math.random() * H, r: Math.random() * 1.7 + .3,
        t: Math.random() * 6.28, s: Math.random() * .03 + .008,
        c: ['#ffffff', '#ffc6e8', '#ff9bd4', '#bfeaff'][Math.floor(Math.random() * 4)]
      }));
    };
    resize(); addEventListener('resize', resize);
    (function loop() {
      ctx.clearRect(0, 0, W, H);
      for (const s of stars) {
        s.t += s.s;
        const a = .35 + .65 * Math.abs(Math.sin(s.t));
        ctx.globalAlpha = a; ctx.fillStyle = s.c; ctx.shadowColor = s.c; ctx.shadowBlur = 8;
        ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 6.283); ctx.fill();
        if (s.r > 1.5) { ctx.fillRect(s.x - s.r * 3, s.y - .4, s.r * 6, .8); ctx.fillRect(s.x - .4, s.y - s.r * 3, .8, s.r * 6); }
      }
      if (!shooting && Math.random() < .004) shooting = { x: Math.random() * W, y: Math.random() * H * .4, l: 0 };
      if (shooting) {
        shooting.x += 11; shooting.y += 5; shooting.l += 1;
        const g = ctx.createLinearGradient(shooting.x, shooting.y, shooting.x - 120, shooting.y - 55);
        g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(1, 'rgba(255,79,163,0)');
        ctx.globalAlpha = 1; ctx.strokeStyle = g; ctx.lineWidth = 2; ctx.beginPath();
        ctx.moveTo(shooting.x, shooting.y); ctx.lineTo(shooting.x - 120, shooting.y - 55); ctx.stroke();
        if (shooting.l > 60) shooting = null;
      }
      requestAnimationFrame(loop);
    })();
  }

  /* ---------- corazones flotantes, emojis de obra y brillos ---------- */
  const fl = document.getElementById('floaters');
  if (fl && !reduce) {
    const hearts = ['💖', '💗', '💕', '💓', '🩷', '❤️'];
    const build = ['🏗️', '🧱', '⛑️', '📐', '🌉', '🚧', '🏢', '🔩'];
    const spawnHeart = () => {
      const h = document.createElement('span'); h.className = 'heart';
      h.textContent = hearts[Math.floor(Math.random() * hearts.length)];
      h.style.left = Math.random() * 100 + 'vw'; h.style.fontSize = (12 + Math.random() * 22) + 'px';
      h.style.setProperty('--dx', (Math.random() * 120 - 60) + 'px');
      h.style.animationDuration = (9 + Math.random() * 9) + 's';
      fl.appendChild(h); setTimeout(() => h.remove(), 19000);
    };
    const spawnSpark = (x, y) => {
      const s = document.createElement('span'); s.className = 'spark';
      s.textContent = ['✦', '✧', '✨', '⋆', '✶'][Math.floor(Math.random() * 5)];
      s.style.left = (x ?? Math.random() * innerWidth) + 'px'; s.style.top = (y ?? Math.random() * innerHeight) + 'px';
      s.style.fontSize = (10 + Math.random() * 16) + 'px';
      fl.appendChild(s); setTimeout(() => s.remove(), 1200);
    };
    for (let i = 0; i < 7; i++) {
      const b = document.createElement('span'); b.className = 'build-emoji';
      b.textContent = build[i % build.length]; b.style.left = (6 + Math.random() * 88) + 'vw'; b.style.top = (8 + Math.random() * 80) + 'vh';
      b.style.fontSize = (28 + Math.random() * 30) + 'px'; b.style.animationDuration = (7 + Math.random() * 7) + 's';
      b.style.animationDelay = (-Math.random() * 6) + 's'; fl.appendChild(b);
    }
    setInterval(spawnHeart, 1100); for (let i = 0; i < 5; i++) setTimeout(spawnHeart, i * 350);
    setInterval(() => spawnSpark(), 650);
    let last = 0;
    addEventListener('pointermove', e => { const n = performance.now(); if (n - last > 90) { last = n; spawnSpark(e.clientX + (Math.random() * 16 - 8), e.clientY + (Math.random() * 16 - 8)); } });
  }

  /* ---------- helpers globales ---------- */
  window.toast = (msg, kind = 'info') => {
    let box = document.querySelector('.toasts');
    if (!box) { box = document.createElement('div'); box.className = 'toasts'; document.body.appendChild(box); }
    const t = document.createElement('div'); t.className = 'toast ' + kind; t.textContent = msg; box.appendChild(t);
    setTimeout(() => t.remove(), 4800);
  };
  window.openModal = id => document.getElementById(id)?.classList.add('open');
  window.closeModal = id => document.getElementById(id)?.classList.remove('open');
  document.addEventListener('click', e => {
    const bg = e.target.closest('.modal-bg'); if (bg && e.target === bg) bg.classList.remove('open');
    const c = e.target.closest('[data-close]'); if (c) c.closest('.modal-bg').classList.remove('open');
    const o = e.target.closest('[data-open]'); if (o) openModal(o.dataset.open);
    if (!e.target.closest('.rel')) document.querySelectorAll('.panel.open').forEach(p => p.classList.remove('open'));
  });
  addEventListener('keydown', e => { if (e.key === 'Escape') document.querySelectorAll('.modal-bg.open,.panel.open').forEach(m => m.classList.remove('open')); });

  /* paneles (campana y usuario) */
  document.querySelectorAll('[data-panel]').forEach(btn => btn.addEventListener('click', e => {
    e.stopPropagation();
    const p = document.getElementById(btn.dataset.panel); const was = p.classList.contains('open');
    document.querySelectorAll('.panel.open').forEach(x => x.classList.remove('open'));
    if (!was) { p.classList.add('open'); if (btn.dataset.panel === 'panelNotif') cargarNotifs(); }
  }));
  document.querySelector('.burger')?.addEventListener('click', () => document.querySelector('.sidebar').classList.toggle('open'));

  /* tabs */
  document.querySelectorAll('[data-tab]').forEach(t => t.addEventListener('click', () => {
    document.querySelectorAll('[data-tab]').forEach(x => x.classList.remove('on'));
    document.querySelectorAll('.tabpane').forEach(x => x.classList.remove('on'));
    t.classList.add('on'); document.getElementById(t.dataset.tab)?.classList.add('on');
    history.replaceState(null, '', '?tab=' + t.dataset.tab.replace('pane-', ''));
  }));

  /* ---------- notificaciones ---------- */
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  async function cargarNotifs() {
    const list = document.getElementById('notifList'); if (!list) return;
    try {
      const r = await (await fetch('/api/notificaciones')).json();
      list.innerHTML = r.items.length ? r.items.map(n => `<div class="nitem ${n.leida ? '' : 'unread'}"><span class="e">${esc(n.emoji)}</span><div><b>${esc(n.titulo)}</b><p>${esc(n.mensaje)}</p></div></div>`).join('')
        : '<div class="empty">Sin notificaciones 🌙</div>';
      setBadge(r.count);
    } catch (_) { }
  }
  function setBadge(c) {
    const b = document.getElementById('notifBadge'), bell = document.getElementById('bell');
    if (!b) return; b.style.display = c ? 'grid' : 'none'; b.textContent = c; bell.classList.toggle('ringing', c > 0);
  }
  window.leerTodas = async () => { await fetch('/api/notificaciones/leer-todas', { method: 'POST' }); setBadge(0); cargarNotifs(); document.querySelectorAll('.nitem.unread').forEach(n => n.classList.remove('unread')); };
  window.borrarNotif = async (id, el) => { await fetch('/api/notificaciones/' + id, { method: 'DELETE' }); el.closest('.nitem').remove(); };
  window.leerNotif = async (id, el) => { await fetch(`/api/notificaciones/${id}/leer`, { method: 'POST' }); el.closest('.nitem').classList.remove('unread'); };
  document.getElementById('bell')?.classList.toggle('ringing', +(document.getElementById('notifBadge')?.textContent || 0) > 0);

  /* mensajes flash -> toast */
  document.querySelectorAll('[data-flash]').forEach(f => toast(f.dataset.msg, f.dataset.flash));
  window.esc = esc;
})();
