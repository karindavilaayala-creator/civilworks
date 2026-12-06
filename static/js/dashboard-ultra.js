(()=>{
  const $=s=>document.querySelector(s);
  const clock=$('#liveClock'), dateLabel=$('#liveDate');
  const tick=()=>{const now=new Date();if(clock)clock.textContent=now.toLocaleTimeString('es-PE',{hour12:true});if(dateLabel)dateLabel.textContent=now.toLocaleDateString('es-PE',{weekday:'long',day:'numeric',month:'long',year:'numeric'});};tick();setInterval(tick,1000);

  // Calendario compacto: las marcas y la agenda se alimentan de tareas reales.
  const dataNode=$('#dashboardEvents');
  if(dataNode){
    let events=[];try{events=JSON.parse(dataNode.textContent||'[]')}catch(_e){}
    const days=$('#miniDays'), monthLabel=$('#miniMonth');let cursor=new Date();cursor.setDate(1);let selected=new Date();
    const iso=d=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
    const showSelected=()=>{const box=$('#miniDayEvents');if(!box)return;const key=iso(selected),items=events.filter(e=>e.fecha_limite===key);box.textContent=items.length?`${selected.toLocaleDateString('es-PE',{day:'numeric',month:'short'})}: ${items.map(e=>e.titulo).join(' · ')}`:`${selected.toLocaleDateString('es-PE',{day:'numeric',month:'short'})}: sin actividades registradas`;};
    const draw=()=>{if(!days)return;monthLabel.textContent=cursor.toLocaleDateString('es-PE',{month:'long',year:'numeric'});days.innerHTML='';const offset=(new Date(cursor.getFullYear(),cursor.getMonth(),1).getDay()+6)%7;const count=new Date(cursor.getFullYear(),cursor.getMonth()+1,0).getDate();for(let i=0;i<offset;i++){const blank=document.createElement('span');days.append(blank)}for(let n=1;n<=count;n++){const d=new Date(cursor.getFullYear(),cursor.getMonth(),n),key=iso(d),b=document.createElement('button');b.type='button';b.textContent=n;if(key===iso(new Date()))b.classList.add('today');if(key===iso(selected))b.classList.add('selected');if(events.some(e=>e.fecha_limite===key))b.classList.add('has-event');b.title=events.filter(e=>e.fecha_limite===key).map(e=>e.titulo).join(' · ')||'Sin actividades';b.addEventListener('click',()=>{selected=d;draw();showSelected()});days.append(b)}showSelected()};
    $('#miniPrev')?.addEventListener('click',()=>{cursor.setMonth(cursor.getMonth()-1);draw()});$('#miniNext')?.addEventListener('click',()=>{cursor.setMonth(cursor.getMonth()+1);draw()});draw();
  }

  // Consulta meteorológica optativa y real (Open-Meteo, sin API key).
  const form=$('#weatherForm'), cityInput=$('#weatherCity'), result=$('#weatherResult'), status=$('#weatherStatus');
  const saved=(()=>{try{return localStorage.getItem('cw-weather-city')||''}catch(_e){return ''}})();if(cityInput&&saved)cityInput.value=saved;
  const descriptions={0:'Despejado',1:'Mayormente despejado',2:'Parcialmente nublado',3:'Nublado',45:'Niebla',48:'Niebla',51:'Llovizna ligera',53:'Llovizna',55:'Llovizna intensa',61:'Lluvia ligera',63:'Lluvia',65:'Lluvia intensa',71:'Nieve ligera',73:'Nieve',75:'Nieve intensa',80:'Chubascos',81:'Chubascos',82:'Chubascos fuertes',95:'Tormenta',96:'Tormenta con granizo',99:'Tormenta intensa'};
  async function weather(city){if(!city||!result)return;status.textContent='Buscando ubicación…';result.textContent='Consultando condiciones actuales…';try{const geo=await fetch(`https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(city)}&count=1&language=es&format=json`);if(!geo.ok)throw Error('No se pudo consultar la ciudad');const gd=await geo.json();if(!gd.results?.length)throw Error('No encontramos esa ciudad');const place=gd.results[0];status.textContent=`${place.name}${place.admin1?', '+place.admin1:''}${place.country?', '+place.country:''}`;const wx=await fetch(`https://api.open-meteo.com/v1/forecast?latitude=${place.latitude}&longitude=${place.longitude}&current=temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m&timezone=auto`);if(!wx.ok)throw Error('No se pudo obtener el clima');const w=await wx.json(),c=w.current;const temp=Math.round(c.temperature_2m);result.replaceChildren();const t=document.createElement('strong');t.textContent=`${temp}°C`;const d=document.createElement('span');d.textContent=`${descriptions[c.weather_code]||'Condición actual'} · Sensación ${Math.round(c.apparent_temperature)}°C · Humedad ${c.relative_humidity_2m}%`;result.append(t,d);try{localStorage.setItem('cw-weather-city',city)}catch(_e){}}catch(err){status.textContent='Clima no disponible';result.textContent=err.message||'Intenta nuevamente más tarde.'}}
  form?.addEventListener('submit',e=>{e.preventDefault();weather(cityInput.value.trim())});if(saved)weather(saved);

  // Filtro instantáneo de los 20 módulos: solo oculta tarjetas, no altera datos ni rutas.
  const moduleSearch=$('#moduleSearch');
  const moduleCards=[...document.querySelectorAll('.ultra-module-card')];
  moduleSearch?.addEventListener('input',()=>{
    const term=moduleSearch.value.trim().toLocaleLowerCase('es');
    moduleCards.forEach(card=>{
      const text=(card.dataset.moduleSearch||card.textContent||'').toLocaleLowerCase('es');
      card.hidden=!!term&&!text.includes(term);
    });
  });

})();
