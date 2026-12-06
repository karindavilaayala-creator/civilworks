/* Skyline de obra para la portada: edificios con ventanas encendidas, grúas torre,
   un edificio en construcción (estructura) y un puente atirantado. Todo en SVG. */
(function () {
  const svg = document.getElementById('skyline');
  if (!svg) return;
  const NS = 'http://www.w3.org/2000/svg';
  const W = 1600, H = 340;
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.setAttribute('preserveAspectRatio', 'xMidYMax slice');
  const add = (n, a, p) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); (p || svg).appendChild(e); return e; };

  let seed = 12;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;

  const defs = add('defs');
  const g1 = add('linearGradient', { id: 'bgrad', x1: 0, y1: 0, x2: 0, y2: 1 }, defs);
  add('stop', { offset: 0, 'stop-color': '#3a0f55' }, g1); add('stop', { offset: 1, 'stop-color': '#12031d' }, g1);
  const g2 = add('linearGradient', { id: 'bgrad2', x1: 0, y1: 0, x2: 0, y2: 1 }, defs);
  add('stop', { offset: 0, 'stop-color': '#5a1a7a', 'stop-opacity': .7 }, g2); add('stop', { offset: 1, 'stop-color': '#1d0630', 'stop-opacity': .8 }, g2);
  const gl = add('filter', { id: 'neon', x: '-20%', y: '-20%', width: '140%', height: '140%' }, defs);
  add('feGaussianBlur', { stdDeviation: 2.2, result: 'b' }, gl);
  const fm = add('feMerge', {}, gl); add('feMergeNode', { in: 'b' }, fm); add('feMergeNode', { in: 'SourceGraphic' }, fm);

  /* Capa lejana: edificios claros semi-transparentes */
  let x = -10;
  while (x < W) {
    const w = 40 + rnd() * 60, h = 90 + rnd() * 120;
    add('rect', { x, y: H - h, width: w, height: h, fill: 'url(#bgrad2)', stroke: 'rgba(255,120,200,.25)', 'stroke-width': 1 });
    x += w + 4 + rnd() * 10;
  }

  /* Puente atirantado (centro-derecha) */
  const by = H - 52;
  add('rect', { x: 760, y: by, width: 520, height: 7, fill: '#ff8fcc', filter: 'url(#neon)', opacity: .9 });
  [[870, 150], [1170, 150]].forEach(([px, ph]) => {
    add('rect', { x: px - 5, y: by - ph, width: 10, height: ph + 7, fill: '#ff6fbd', filter: 'url(#neon)' });
    for (let i = 1; i <= 7; i++) {
      add('line', { x1: px, y1: by - ph + 14 + i * 7, x2: px - 18 - i * 30, y2: by, stroke: '#ffb3dc', 'stroke-width': 1.1, opacity: .75 });
      add('line', { x1: px, y1: by - ph + 14 + i * 7, x2: px + 18 + i * 30, y2: by, stroke: '#ffb3dc', 'stroke-width': 1.1, opacity: .75 });
    }
    add('circle', { cx: px, cy: by - ph - 4, r: 3.2, fill: '#ff3b6b', class: 'beacon' });
  });

  /* Capa principal de edificios con ventanas */
  x = -20;
  let k = 0;
  while (x < W + 20) {
    const w = 46 + rnd() * 70, h = 70 + rnd() * 170;
    const g = add('g', {});
    add('rect', { x, y: H - h, width: w, height: h, fill: 'url(#bgrad)', stroke: 'rgba(255,79,163,.7)', 'stroke-width': 1.4 }, g);
    add('line', { x1: x, y1: H - h, x2: x + w, y2: H - h, stroke: '#ff7ac9', 'stroke-width': 2.4, filter: 'url(#neon)' }, g);
    if (rnd() < .4) add('rect', { x: x + w * .3, y: H - h - 12, width: w * .4, height: 12, fill: '#2a0a3d', stroke: 'rgba(255,79,163,.6)' }, g);
    if (rnd() < .25) { add('line', { x1: x + w / 2, y1: H - h, x2: x + w / 2, y2: H - h - 26, stroke: '#ffb3dc', 'stroke-width': 1.5 }, g); add('circle', { cx: x + w / 2, cy: H - h - 27, r: 2.4, fill: '#ff3b6b', class: 'beacon' }, g); }
    for (let wy = H - h + 12; wy < H - 14; wy += 14) {
      for (let wx = x + 8; wx < x + w - 10; wx += 12) {
        if (rnd() < .55) {
          const c = rnd() < .75 ? '#ffd1ec' : (rnd() < .5 ? '#5ee7ff' : '#ff9ad5');
          const r = add('rect', { x: wx, y: wy, width: 5, height: 7, fill: c, class: 'win', style: `animation-delay:${(rnd() * 5).toFixed(2)}s;animation-duration:${(3 + rnd() * 4).toFixed(1)}s` }, g);
          if (rnd() < .3) r.setAttribute('opacity', .55);
        }
      }
    }
    x += w + 6 + rnd() * 14; k++;
  }

  /* Edificio en construcción (estructura de columnas y losas) */
  const ex = 560, ew = 150, eh = 215;
  const est = add('g', {});
  for (let i = 0; i <= 5; i++) add('line', { x1: ex + i * ew / 5, y1: H - eh, x2: ex + i * ew / 5, y2: H, stroke: '#ffb3dc', 'stroke-width': 2.2, filter: 'url(#neon)' }, est);
  for (let j = 0; j <= 6; j++) add('line', { x1: ex - 6, y1: H - j * eh / 6, x2: ex + ew + 6, y2: H - j * eh / 6, stroke: '#ff6fbd', 'stroke-width': 3, filter: 'url(#neon)' }, est);
  for (let j = 0; j < 6; j++) { add('line', { x1: ex, y1: H - j * eh / 6, x2: ex + ew / 5 * 2, y2: H - (j + 1) * eh / 6, stroke: 'rgba(255,200,230,.5)', 'stroke-width': 1 }, est); }
  add('rect', { x: ex - 6, y: H - eh - 8, width: ew + 12, height: 5, fill: '#ffd1ec', filter: 'url(#neon)' }, est);
  for (let i = 0; i <= 5; i++) add('line', { x1: ex + i * ew / 5, y1: H - eh, x2: ex + i * ew / 5, y2: H - eh - 14, stroke: '#ff9ad5', 'stroke-width': 1.4 }, est);

  /* Grúa torre */
  function crane(cx, hgt, flip) {
    const g = add('g', {});
    const mast = 14, top = H - hgt;
    add('rect', { x: cx - 18, y: H - 8, width: 36, height: 8, fill: '#ff7ac9', filter: 'url(#neon)' }, g);
    add('line', { x1: cx - mast / 2, y1: H - 8, x2: cx - mast / 2, y2: top, stroke: '#ffd1ec', 'stroke-width': 2.4, filter: 'url(#neon)' }, g);
    add('line', { x1: cx + mast / 2, y1: H - 8, x2: cx + mast / 2, y2: top, stroke: '#ffd1ec', 'stroke-width': 2.4, filter: 'url(#neon)' }, g);
    for (let y = H - 8; y > top + 8; y -= 16) {
      add('line', { x1: cx - mast / 2, y1: y, x2: cx + mast / 2, y2: y - 16, stroke: '#ff9ad5', 'stroke-width': 1.3 }, g);
      add('line', { x1: cx + mast / 2, y1: y, x2: cx - mast / 2, y2: y - 16, stroke: '#ff9ad5', 'stroke-width': 1.3 }, g);
    }
    const arm = add('g', { class: 'crane-arm' }, g);
    const dir = flip ? -1 : 1, jib = 190, cj = 60;
    add('rect', { x: cx - cj - 2, y: top - 10, width: cj + jib + 4, height: 6, fill: '#ff6fbd', filter: 'url(#neon)' }, arm);
    add('path', { d: `M${cx - dir * 0} ${top - 56} L${cx + dir * jib} ${top - 8} M${cx} ${top - 56} L${cx - dir * cj} ${top - 8}`, stroke: '#ffd1ec', 'stroke-width': 1.5, fill: 'none' }, arm);
    add('line', { x1: cx, y1: top - 56, x2: cx, y2: top - 10, stroke: '#ffd1ec', 'stroke-width': 3, filter: 'url(#neon)' }, arm);
    add('rect', { x: cx - dir * cj - 12 * (flip ? -1 : 1) + (flip ? 0 : -12), y: top - 8, width: 24, height: 22, fill: '#ff9ad5' }, arm);
    add('circle', { cx, cy: top - 58, r: 3.5, fill: '#ff3b6b', class: 'beacon' }, arm);
    const hk = add('g', { class: 'hook' }, arm);
    add('line', { x1: cx + dir * (jib - 40), y1: top - 5, x2: cx + dir * (jib - 40), y2: top + 52, stroke: '#ffd1ec', 'stroke-width': 1.2 }, hk);
    add('rect', { x: cx + dir * (jib - 40) - 16, y: top + 52, width: 32, height: 7, fill: '#5ee7ff', filter: 'url(#neon)' }, hk);
  }
  crane(430, 290, false);
  crane(1390, 250, true);
  crane(740, 200, false);
})();
