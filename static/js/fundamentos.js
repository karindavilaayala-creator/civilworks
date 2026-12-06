/* Laboratorios de Fundamentos: variables, arrays y algoritmos */
(function () {
  'use strict';
  const fmt = v => typeof v === 'number' ? v.toLocaleString('es-PE', { maximumFractionDigits: 3 }) : v;
  const chips = (arr, cls) => `<div class="chips">${arr.map((n, i) => `<span class="nchip ${cls && cls(n, i) || ''}" style="animation-delay:${i * 40}ms">${n}</span>`).join('')}</div>`;
  const kv = o => Object.entries(o).map(([k, v]) => `<div><span class="k">${k}</span> = <b>${fmt(v)}</b></div>`).join('');

  const VIEW = {
    variables: r => `<div style="display:grid;grid-template-columns:1fr 1fr;gap:1rem"><div><b>📦 Variables</b>${kv(r.variables)}</div>
      <div><b>🏷️ Tipos (type)</b>${Object.entries(r.tipos).map(([k, v]) => `<div><span class="k">${k}</span> → <span class="pill" style="color:var(--cyan)">${v}</span></div>`).join('')}</div></div>
      <p style="margin-top:.7rem">🧱 <b>${r.mensaje}</b></p>`,
    arrays: r => `<b>Ordenada (sorted)</b>${chips(r.ordenada)}
      <div>📉 mín <b>${r.minimo}</b> · 📈 máx <b>${r.maximo}</b> · 🎯 promedio <b>${r.promedio}</b> · mediana <b>${r.mediana}</b> · σ <b>${r.desviacion}</b></div>
      <div style="margin-top:.5rem">✅ Aprobadas (f'c ≥ 210): ${r.aprobadas.length ? chips(r.aprobadas, () => 'hit') : '<i>ninguna</i>'}</div>
      <div>🏆 Top 3: ${chips(r.top3, () => 'mid')}</div>
      <b>🧮 Matriz de cargas (ton) — suma por piso: ${r.suma_por_piso.join(' · ')}</b>
      ${r.matriz.map(f => chips(f)).join('')}`,
    burbuja: r => `<div>Original:</div>${chips(r.original)}<b>Pasadas del algoritmo</b>
      ${r.pasos.slice(1).map((p, i) => `<div class="muted">Pasada ${i + 1}</div>${chips(p, (n, j) => j >= p.length - (i + 1) ? 'hit' : '')}`).join('')}
      <div>🔁 Comparaciones: <b>${r.comparaciones}</b></div>`,
    binaria: r => `<div>Lista ordenada:</div>${chips(r.lista, (n, i) => r.pasos.some(p => p.medio === i) ? (n === r.objetivo ? 'hit' : 'mid') : '')}
      ${r.pasos.map((p, i) => `<div>Paso ${i + 1}: izq=${p.izq}, der=${p.der}, medio=${p.medio} → valor <b>${p.valor}</b></div>`).join('')}
      <p style="margin-top:.6rem">${r.indice >= 0 ? `✅ ¡Encontrado <b>${r.objetivo}</b> en la posición <b>${r.indice}</b> en ${r.pasos.length} pasos!` : `❌ ${r.objetivo} no está en la lista (${r.pasos.length} pasos).`}</p>`,
    muro: r => `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.6rem">
      <div>📐 Área<br><b>${r.area} m²</b></div><div>🧱 Ladrillos/m²<br><b>${r.por_m2}</b></div>
      <div>🧱 Sin desperdicio<br><b>${fmt(r.ladrillos)}</b></div><div>➕ Con desperdicio<br><b>${fmt(r.con_desperdicio)}</b></div>
      <div>📦 Millares<br><b>${r.millares}</b></div><div>💰 Costo<br><b>S/ ${fmt(r.costo)}</b></div></div>`,
    dosificacion: r => `<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:.6rem">
      <div>🏗️ f'c<br><b>${r.fc} kg/cm²</b></div><div>🧴 Cemento<br><b>${r.bolsas} bolsas</b><br><small class="muted">${r.bolsas_por_m3} por m³</small></div>
      <div>🏖️ Arena<br><b>${r.arena} m³</b></div><div>🪨 Piedra<br><b>${r.piedra} m³</b></div><div>💧 Agua<br><b>${fmt(r.agua)} L</b></div></div>`
  };

  document.querySelectorAll('form[data-lab]').forEach(f => {
    f.addEventListener('submit', async e => {
      e.preventDefault();
      const lab = f.dataset.lab, out = f.parentElement.querySelector('.result');
      const body = Object.fromEntries(new FormData(f).entries());
      out.innerHTML = '<span class="muted">⏳ Ejecutando Python…</span>';
      try {
        const r = await fetch('/api/fundamentos/' + lab, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
        const j = await r.json();
        out.innerHTML = r.ok ? VIEW[lab](j) : `<span class="err">⚠️ ${j.error}</span>`;
      } catch (err) { out.innerHTML = `<span class="err">⚠️ ${err.message}</span>`; }
    });
    f.requestSubmit();
  });
})();
