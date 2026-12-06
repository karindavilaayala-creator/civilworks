/* Tablero de tareas y backlog con prioridades, emojis y selector de color */
(function () {
  'use strict';
  let tareas = window.TAREAS || [];
  const COLS = window.COLUMNAS;            // [["backlog","📥 Backlog"], ...]
  const MODS = window.MODS || {};
  const PRIO = { alta: '🔥 Alta', media: '⚡ Media', baja: '🌱 Baja' };
  const ORDEN = { alta: 0, media: 1, baja: 2 };
  let filtro = 'todas', q = '';
  const board = document.getElementById('board');
  const form = document.getElementById('form-tarea');
  const SW = ['#ff4fa3', '#ff3b6b', '#ffb020', '#35d07f', '#5ee7ff', '#8a4dff', '#d62acb', '#ff9ad5'];

  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  async function api(url, method, body) {
    const r = await fetch(url, { method, headers: { 'Content-Type': 'application/json' }, body: body ? JSON.stringify(body) : undefined });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.error || 'Error');
    return j;
  }

  function fechaTxt(f) {
    if (!f) return '';
    const d = new Date(f + 'T00:00:00'), hoy = new Date(); hoy.setHours(0, 0, 0, 0);
    const dias = Math.round((d - hoy) / 864e5);
    const txt = d.toLocaleDateString('es-PE', { day: '2-digit', month: 'short' });
    return `📅 ${txt}${dias < 0 ? ' · vencida' : dias === 0 ? ' · hoy' : dias <= 3 ? ' · pronto' : ''}`;
  }

  function cardHTML(t, i) {
    const m = t.modulo_n ? MODS[t.modulo_n] : null;
    return `<article class="task" draggable="true" data-id="${t.id}" style="--tc:${t.color};animation-delay:${i * 40}ms">
      <div class="t-btns"><button class="icon-btn" data-edit="${t.id}" title="Editar">✏️</button><button class="icon-btn" data-del="${t.id}" title="Eliminar">🗑️</button></div>
      <div class="t-top"><span class="t-em">${esc(t.emoji)}</span><h4>${esc(t.titulo)}</h4></div>
      ${t.descripcion ? `<p>${esc(t.descripcion)}</p>` : ''}
      <div class="t-foot"><span class="prio ${t.prioridad}">${PRIO[t.prioridad]}</span>
        ${m ? `<span title="${esc(m.nombre)}">${m.emoji} M${t.modulo_n}</span>` : ''}
        <span>${fechaTxt(t.fecha_limite)}</span></div></article>`;
  }

  function render() {
    board.innerHTML = COLS.map(([k, nombre]) => {
      const lista = tareas.filter(t => t.columna === k && (filtro === 'todas' || t.prioridad === filtro) &&
        (!q || (t.titulo + ' ' + t.descripcion).toLowerCase().includes(q)))
        .sort((a, b) => ORDEN[a.prioridad] - ORDEN[b.prioridad] || b.id - a.id);
      return `<section class="col" data-col="${k}"><h3><span>${nombre}</span><span class="badge">${lista.length}</span></h3>
        ${lista.map(cardHTML).join('') || '<div class="empty muted" style="padding:1.4rem .5rem">✨ Suelta una tarea aquí</div>'}
        <button class="btn ghost small" style="width:100%;justify-content:center;margin-top:.3rem" data-new="${k}">➕ Añadir</button></section>`;
    }).join('');
    const pend = tareas.filter(t => t.columna !== 'hecho').length;
    document.querySelectorAll('.nav .badge').forEach(b => { if (b.dataset.tareas !== undefined) b.textContent = pend; });
    const cnt = k => tareas.filter(t => t.prioridad === k).length;
    document.getElementById('cnt-alta').textContent = cnt('alta');
    document.getElementById('cnt-media').textContent = cnt('media');
    document.getElementById('cnt-baja').textContent = cnt('baja');
    document.getElementById('cnt-back').textContent = tareas.filter(t => t.columna === 'backlog').length;
  }

  /* ── Arrastrar y soltar ── */
  let dragId = null;
  board.addEventListener('dragstart', e => { const c = e.target.closest('.task'); if (!c) return; dragId = +c.dataset.id; c.classList.add('dragging'); e.dataTransfer.effectAllowed = 'move'; e.dataTransfer.setData('text/plain', dragId); });
  board.addEventListener('dragend', e => { e.target.closest?.('.task')?.classList.remove('dragging'); board.querySelectorAll('.col').forEach(c => c.classList.remove('over')); });
  board.addEventListener('dragover', e => { const col = e.target.closest('.col'); if (!col) return; e.preventDefault(); board.querySelectorAll('.col').forEach(c => c.classList.toggle('over', c === col)); });
  board.addEventListener('drop', async e => {
    const col = e.target.closest('.col'); if (!col || dragId == null) return; e.preventDefault();
    const t = tareas.find(x => x.id === dragId); const destino = col.dataset.col;
    if (t && t.columna !== destino) {
      const prev = t.columna; t.columna = destino; render();
      try { await api('/api/tareas/' + t.id, 'PUT', { columna: destino }); if (destino === 'hecho') { toast('🎉 ¡Tarea completada!'); confetti(e.clientX, e.clientY); } }
      catch (err) { t.columna = prev; render(); toast(err.message, 'error'); }
    }
    dragId = null;
  });

  /* ── Clicks en tarjetas ── */
  board.addEventListener('click', async e => {
    const ed = e.target.closest('[data-edit]'), del = e.target.closest('[data-del]'), nw = e.target.closest('[data-new]');
    if (ed) abrir(tareas.find(t => t.id === +ed.dataset.edit));
    else if (nw) abrir(null, nw.dataset.new);
    else if (del && confirm('¿Eliminar esta tarea?')) {
      try { await api('/api/tareas/' + del.dataset.del, 'DELETE'); tareas = tareas.filter(t => t.id !== +del.dataset.del); render(); toast('Tarea eliminada 🗑️'); } catch (er) { toast(er.message, 'error'); }
    }
  });

  /* ── Formulario ── */
  const $ = n => form.querySelector('[name=' + n + ']');
  function setEmoji(e) { $('emoji').value = e; form.querySelectorAll('.emoji-grid button').forEach(b => b.classList.toggle('sel', b.textContent === e)); }
  function setColor(c) { $('color').value = c; form.querySelectorAll('.swatch').forEach(s => s.classList.toggle('sel', s.dataset.c.toLowerCase() === c.toLowerCase())); }
  form.querySelector('.swatches').insertAdjacentHTML('afterbegin', SW.map(c => `<span class="swatch" data-c="${c}" style="background:${c};color:${c}"></span>`).join(''));
  form.querySelectorAll('.swatch').forEach(s => s.addEventListener('click', () => setColor(s.dataset.c)));
  $('color').addEventListener('input', e => setColor(e.target.value));
  form.querySelectorAll('.emoji-grid button').forEach(b => b.addEventListener('click', () => setEmoji(b.textContent)));

  function abrir(t, col) {
    form.reset();
    $('id').value = t ? t.id : '';
    document.getElementById('modal-title').textContent = t ? '✏️ Editar tarea' : '➕ Nueva tarea';
    $('titulo').value = t?.titulo || ''; $('descripcion').value = t?.descripcion || '';
    $('columna').value = t?.columna || col || 'backlog';
    $('modulo_n').value = t?.modulo_n || ''; $('fecha_limite').value = t?.fecha_limite || '';
    form.querySelector('[name=prioridad][value=' + (t?.prioridad || 'media') + ']').checked = true;
    setEmoji(t?.emoji || '🏗️'); setColor(t?.color || '#ff4fa3');
    openModal('modal-tarea');
  }
  document.querySelectorAll('[data-new-task]').forEach(b => b.addEventListener('click', () => abrir(null)));

  form.addEventListener('submit', async e => {
    e.preventDefault();
    const d = {
      titulo: $('titulo').value, descripcion: $('descripcion').value, emoji: $('emoji').value, color: $('color').value,
      prioridad: form.querySelector('[name=prioridad]:checked').value, columna: $('columna').value,
      modulo_n: $('modulo_n').value || null, fecha_limite: $('fecha_limite').value || null
    };
    try {
      if ($('id').value) {
        const r = await api('/api/tareas/' + $('id').value, 'PUT', d);
        tareas = tareas.map(t => t.id === r.id ? r : t); toast('Tarea actualizada 💫');
      } else {
        const r = await api('/api/tareas', 'POST', d); tareas.unshift(r); toast('Tarea creada ✨');
      }
      closeModal('modal-tarea'); render();
    } catch (err) { toast(err.message, 'error'); }
  });

  /* ── Filtros ── */
  document.querySelectorAll('[data-prio]').forEach(c => c.addEventListener('click', () => {
    filtro = c.dataset.prio; document.querySelectorAll('[data-prio]').forEach(x => x.classList.toggle('on', x === c)); render();
  }));
  document.getElementById('tq').addEventListener('input', e => { q = e.target.value.toLowerCase(); render(); });

  /* ── Confeti de corazones ── */
  function confetti(x, y) {
    for (let i = 0; i < 18; i++) {
      const s = document.createElement('span'); s.textContent = ['💖', '✨', '💗', '⭐'][i % 4];
      const a = Math.random() * 6.28, d = 60 + Math.random() * 110;
      s.style.cssText = `position:fixed;left:${x}px;top:${y}px;z-index:300;pointer-events:none;font-size:${14 + Math.random() * 16}px;transition:all 1s cubic-bezier(.2,.8,.3,1);opacity:1`;
      document.body.appendChild(s);
      requestAnimationFrame(() => { s.style.transform = `translate(${Math.cos(a) * d}px,${Math.sin(a) * d - 40}px) rotate(${Math.random() * 360}deg)`; s.style.opacity = 0; });
      setTimeout(() => s.remove(), 1100);
    }
  }
  render();
})();
