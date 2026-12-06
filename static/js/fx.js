/* Galaxia rosada: estrellas, nebulosa, estrellas fugaces, corazones flotantes, brillos y símbolos de construcción */
(function () {
  const cv = document.getElementById('galaxy'); if (!cv) return;
  const ctx = cv.getContext('2d'); let W, H, stars = [], shoots = [];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function size() {
    W = cv.width = innerWidth; H = cv.height = innerHeight;
    stars = Array.from({ length: Math.min(260, Math.floor(W * H / 6500)) }, () => ({
      x: Math.random() * W, y: Math.random() * H, r: Math.random() * 1.6 + .2,
      p: Math.random() * 6.28, v: Math.random() * .03 + .008, hue: Math.random() < .4 ? 330 : (Math.random() < .5 ? 270 : 200) }));
  }
  addEventListener('resize', size); size();
  let t = 0;
  function frame() {
    t++; ctx.clearRect(0, 0, W, H);
    // nebulosa rosada que respira
    const g = ctx.createRadialGradient(W * .7, H * .3, 0, W * .7, H * .3, W * .5);
    g.addColorStop(0, `rgba(255,95,162,${.12 + .04 * Math.sin(t / 90)})`); g.addColorStop(1, 'transparent');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    const g2 = ctx.createRadialGradient(W * .15, H * .75, 0, W * .15, H * .75, W * .4);
    g2.addColorStop(0, `rgba(160,90,255,${.12 + .04 * Math.cos(t / 110)})`); g2.addColorStop(1, 'transparent');
    ctx.fillStyle = g2; ctx.fillRect(0, 0, W, H);
    for (const s of stars) {
      s.p += s.v; const a = .35 + .65 * Math.abs(Math.sin(s.p));
      ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 6.283);
      ctx.fillStyle = `hsla(${s.hue},100%,${80 + 15 * a}%,${a})`; ctx.shadowBlur = 8; ctx.shadowColor = `hsl(${s.hue},100%,70%)`; ctx.fill();
    }
    ctx.shadowBlur = 0;
    if (!reduce && Math.random() < .008) shoots.push({ x: Math.random() * W, y: Math.random() * H * .4, l: 0 });
    shoots = shoots.filter(s => s.l < 60);
    for (const s of shoots) {
      s.l++; s.x += 12; s.y += 5;
      const gr = ctx.createLinearGradient(s.x, s.y, s.x - 90, s.y - 38);
      gr.addColorStop(0, 'rgba(255,255,255,.95)'); gr.addColorStop(1, 'transparent');
      ctx.strokeStyle = gr; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(s.x, s.y); ctx.lineTo(s.x - 90, s.y - 38); ctx.stroke();
    }
    if (!reduce) requestAnimationFrame(frame);
  }
  frame();

  // Capa de corazones, brillos y emojis de construcción
  const fx = document.createElement('div'); fx.className = 'fx'; document.body.appendChild(fx);
  const hearts = ['💖', '💗', '💕', '🩷', '💓'], tools = ['🏗️', '🧱', '🪖', '📐', '🏢', '🌉', '⚙️', '🚧'];
  function floater() {
    const h = document.createElement('span'); h.className = 'heart';
    const isTool = Math.random() < .3;
    h.textContent = (isTool ? tools : hearts)[Math.floor(Math.random() * (isTool ? tools : hearts).length)];
    h.style.left = Math.random() * 100 + 'vw'; h.style.fontSize = (12 + Math.random() * 20) + 'px';
    const d = 9 + Math.random() * 10; h.style.animationDuration = d + 's'; fx.appendChild(h); setTimeout(() => h.remove(), d * 1000);
  }
  function spark() {
    const s = document.createElement('i'); s.className = 'spark'; s.style.setProperty('--s', (6 + Math.random() * 12) + 'px');
    s.style.left = Math.random() * 100 + 'vw'; s.style.top = Math.random() * 100 + 'vh'; s.style.animationDuration = (1.6 + Math.random() * 2.4) + 's';
    fx.appendChild(s); setTimeout(() => s.remove(), 4200);
  }
  if (!reduce) { for (let i = 0; i < 6; i++) floater(); setInterval(floater, 1400); setInterval(spark, 450); }

  // corazones al hacer clic
  addEventListener('click', e => {
    if (reduce) return;
    for (let i = 0; i < 5; i++) {
      const p = document.createElement('span'); p.textContent = hearts[i % 5];
      p.style.cssText = `position:fixed;left:${e.clientX}px;top:${e.clientY}px;z-index:999;pointer-events:none;font-size:${12 + Math.random() * 12}px;transition:all .9s cubic-bezier(.2,.8,.3,1);opacity:1`;
      document.body.appendChild(p);
      requestAnimationFrame(() => { p.style.transform = `translate(${(Math.random() - .5) * 120}px,${-40 - Math.random() * 90}px) scale(1.3)`; p.style.opacity = 0; });
      setTimeout(() => p.remove(), 950);
    }
  });
})();
