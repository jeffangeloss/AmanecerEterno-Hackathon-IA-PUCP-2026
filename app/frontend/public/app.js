/* Rancha al día. Página estática: lee data/rancha.json (el ejemplo data/rancha_demo.json solo con ?demo).
   Sin compilación. Leaflet llega por CDN. Todas las horas se muestran en hora de Perú. */
(() => {
  'use strict';

  // ---------- Constantes ----------
  const NIVELES = ['proteja', 'revise', 'atento', 'bajo'];
  const ETIQUETA = { proteja: 'Proteja', revise: 'Revise', atento: 'Atento', bajo: 'Bajo' };
  const NIVEL_DEF = {
    proteja: { mensaje: 'Proteja el cultivo', regla: 'el modelo acumula 30 BU o más, con o sin el GFS' },
    revise: { mensaje: 'Revise su chacra esta semana', regla: 'solo el GFS tal cual acumula 30 BU o más' },
    atento: { mensaje: 'Esté atento al cultivo', regla: 'el modelo acumula de 20 a 29 BU (umbral 20 propio del equipo)' },
    bajo: { mensaje: 'Riesgo bajo por ahora', regla: 'el modelo acumula menos de 20 BU' }
  };
  const SEM_CORTO = ['dom', 'lun', 'mar', 'mié', 'jue', 'vie', 'sáb'];
  const SEM_LARGO = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado'];
  const MES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic'];
  const RAMPA = ['#DCE9F5', '#B8D3EB', '#8DB8DD', '#5E97C8', '#3A74AE', '#27528A', '#14284F'];
  const CULTIVAR = { S: 'variedad susceptible', MS: 'variedad moderadamente susceptible', MR: 'variedad moderadamente resistente' };
  const MOTIVO = { sin_lluvia_ni_viento: 'sin lluvia del GFS y con viento bajo' };
  const LO_MARCA = {
    modelo_y_gfs: 'Lo marcan el modelo y el GFS tal cual.',
    solo_modelo: 'Lo marca solo el modelo; el GFS tal cual no llega a 30 BU.',
    solo_gfs: 'Lo marca solo el GFS tal cual. El modelo no llega a 30 BU, pero nunca apaga un aviso del GFS.',
    ninguno: 'Ni el modelo ni el GFS tal cual llegan a 30 BU.'
  };
  const ZINDEX = { proteja: 3000, revise: 2000, atento: 1000, bajo: 0 };
  const MOVIL = (window.matchMedia && window.matchMedia('(max-width: 767px)').matches) || !!(window.L && window.L.Browser && window.L.Browser.mobile);
  const REDUCIDO = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const estado = { datos: null, demo: false, enCurso: false, hoyCIP: '', viejo: false, vencido: false, sel: null, dia: 0, gfs: false, celda: null, orden: [] };
  let mapa = null, capa = null, lienzo = null, marcadores = {};

  const $ = (s, r = document) => r.querySelector(s);
  const esc = (v) => String(v == null ? '' : v).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const num = (n, d = 0) => (n == null || Number.isNaN(n)) ? '—' : Number(n).toLocaleString('es-ES', { maximumFractionDigits: d, minimumFractionDigits: d });
  const icono = (nivel) => `<svg aria-hidden="true" focusable="false"><use href="#i-${nivel}"/></svg>`;
  const chip = (nivel) => `<span class="chip chip--${nivel}">${icono(nivel)}${ETIQUETA[nivel]}</span>`;

  // ---------- Fechas y horas (siempre hora de Perú) ----------
  function partesFecha(iso) { const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso || ''); return m ? { y: +m[1], m: +m[2], d: +m[3] } : null; }
  function diaSemana(iso) { const p = partesFecha(iso); return p ? new Date(Date.UTC(p.y, p.m - 1, p.d)).getUTCDay() : 0; }
  function etiquetaDia(iso, largo) {
    const p = partesFecha(iso); if (!p) return iso;
    const w = diaSemana(iso);
    return `${largo ? SEM_LARGO[w] : SEM_CORTO[w]} ${p.d} ${MES[p.m - 1]}`;
  }
  function hora12(h, mi) { return `${h % 12 || 12}:${String(mi).padStart(2, '0')}\u00A0${h < 12 ? 'a.\u00A0m.' : 'p.\u00A0m.'}`; }
  function fechaHoraUTC(iso) { // marca UTC -> 'mar 8 dic, 11:00 a. m.' en hora de Perú (UTC − 5)
    if (!iso) return 'sin dato';
    const t = new Date(iso); if (Number.isNaN(t.getTime())) return iso;
    const l = new Date(t.getTime() - 5 * 3600 * 1000);
    const f = `${l.getUTCFullYear()}-${String(l.getUTCMonth() + 1).padStart(2, '0')}-${String(l.getUTCDate()).padStart(2, '0')}`;
    return `${etiquetaDia(f, false)}, ${hora12(l.getUTCHours(), l.getUTCMinutes())}`;
  }
  function peruISO(iso) { // marca UTC -> 'YYYY-MM-DDTHH:MM' en hora de Perú
    const t = new Date(iso); if (Number.isNaN(t.getTime())) return '';
    return new Date(t.getTime() - 5 * 3600 * 1000).toISOString().slice(0, 16);
  }
  function diaCIP(t) { // el día del CIP empieza a las 13:00 de Perú
    const m = /^(\d{4})-(\d{2})-(\d{2})T(\d{2})/.exec(t || ''); if (!m) return '';
    let d = new Date(Date.UTC(+m[1], +m[2] - 1, +m[3]));
    if (+m[4] < 13) d = new Date(d.getTime() - 86400000);
    return d.toISOString().slice(0, 10);
  }
  function diaSiguiente(iso) { const p = partesFecha(iso); return new Date(Date.UTC(p.y, p.m - 1, p.d + 1)).toISOString().slice(0, 10); }
  const hoyCIP = () => diaCIP(peruISO(new Date().toISOString())); // día CIP de ahora, con el reloj
  function finCobertura() { const u = estado.datos.dias[estado.datos.dias.length - 1]; return diaSiguiente(u); } // hasta las 12:59 p. m. de Perú de ese día
  const finMs = () => { const p = partesFecha(finCobertura()); return Date.UTC(p.y, p.m - 1, p.d, 17, 59, 59); }; // 12:59 p. m. de Perú = 17:59 UTC
  const mananaVigente = (c) => !!c.manana_sugerida && (estado.demo || !(Date.parse(c.manana_sugerida) + 4 * 3600000 < Date.now())); // la ventana va de 6 a 10 a. m.; vence a las 10
  const rangoManana = (c, largo) => `${etiquetaDia(c.manana_sugerida.slice(0, 10), largo)}, de 6 a 10\u00A0a.\u00A0m.`;

  // ---------- Datos ----------
  async function pedir(url) {
    const r = await fetch(url, { cache: 'no-cache' });
    if (!r.ok) throw new Error(`${url}: ${r.status}`);
    return r.json();
  }
  function validar(d) {
    const ok = d && d.malla && Array.isArray(d.malla.lats) && Array.isArray(d.malla.lons) && Array.isArray(d.dias) &&
      d.mapas && Array.isArray(d.mapas.modelo) && Array.isArray(d.mapas.gfs) && Array.isArray(d.caserios) && d.caserios.length;
    if (!ok) throw new Error('rancha.json incompleto');
    return d;
  }
  async function cargar() {
    const forzarDemo = /[?&](?:demo(?:[=&]|$)|datos=demo\b)/.test(location.search); // el ejemplo solo se carga si se pide
    if (forzarDemo) return { datos: validar(await pedir('data/rancha_demo.json')), demo: true };
    return { datos: validar(await pedir('data/rancha.json')), demo: false }; // si falla, iniciar() muestra el error
  }

  // El día en curso sale del reloj: el día CIP va de 13:00 a 12:59 de Perú.
  const diaEnCurso = () => estado.datos.dias.includes(estado.hoyCIP);
  const esPasado = (iso) => !!estado.hoyCIP && iso < estado.hoyCIP;
  const rotuloDia = (iso, largo) => etiquetaDia(iso, largo) + (iso === estado.hoyCIP && estado.enCurso ? ' (en curso)' : esPasado(iso) ? ' (ya pasó)' : '');
  function unir(l, f = (x) => x) { const y = (x) => (/^h?i/i.test(x) ? ' e ' : ' y '); return l.length < 2 ? l.map(f).join('') : l.slice(0, -1).map(f).join(', ') + y(l[l.length - 1]) + f(l[l.length - 1]); }
  function mismoCuadro(c) { // otros caseríos en la misma fila y columna de la malla de 3 km
    if (c.fila == null || c.col == null) return '';
    const o = estado.datos.caserios.filter((x) => x.id !== c.id && x.fila === c.fila && x.col === c.col).map((x) => x.nombre);
    return o.length ? `Mismo cuadro de 3 km que ${unir(o)}` : '';
  }
  const umbral = () => (estado.datos.meta && estado.datos.meta.umbral_bu) || 30;
  const umbralAtento = () => (estado.datos.meta && estado.datos.meta.umbral_atento_bu) || 20;
  function totales(c) {
    if (c.bu_total) return c.bu_total;
    const s = (k) => (c.dias || []).reduce((a, x) => a + ((x[k] && x[k].bu) || 0), 0);
    return { modelo: s('modelo'), gfs: s('gfs'), gfs_altura: s('gfs_altura') };
  }
  function nivelDe(c) {
    if (NIVELES.includes(c.nivel)) return c.nivel;
    if (c.lo_marca === 'modelo_y_gfs' || c.lo_marca === 'solo_modelo') return 'proteja';
    if (c.lo_marca === 'solo_gfs') return 'revise';
    return totales(c).modelo >= umbralAtento() ? 'atento' : 'bajo';
  }
  function defNivel(id) {
    const m = (estado.datos.meta && estado.datos.meta.niveles) || [];
    const f = m.find((x) => x.id === id) || {};
    return { mensaje: f.mensaje || NIVEL_DEF[id].mensaje, regla: f.regla || NIVEL_DEF[id].regla };
  }
  const mensajeDe = (c) => c.mensaje || defNivel(nivelDe(c)).mensaje;
  function ordenar() {
    estado.orden = estado.datos.caserios.slice().sort((a, b) =>
      NIVELES.indexOf(nivelDe(a)) - NIVELES.indexOf(nivelDe(b)) ||
      totales(b).modelo - totales(a).modelo || a.nombre.localeCompare(b.nombre, 'es'));
  }
  const porId = (id) => estado.datos.caserios.find((c) => c.id === id);

  // ---------- Encabezado, avisos, resumen ----------
  function textoBajada(nd) {
    if (estado.enCurso && estado.datos.dias[0] === estado.hoyCIP) return nd === 1 ? 'para el día en curso' : nd === 2 ? 'para el día en curso y el siguiente' : `para el día en curso y los ${nd - 1} siguientes`;
    return nd === 1 ? 'para el próximo día' : `para los próximos ${nd} días`;
  }
  function pintarCabecera() {
    const m = estado.datos.meta || {};
    const fin = finCobertura();
    $('#ficha-linea').textContent = `Pronóstico del ${fechaHoraUTC(m.generado_utc)} · cubre hasta el ${etiquetaDia(fin, false)}, 12:59\u00A0p.\u00A0m.`;
    const nd = estado.datos.dias.length;
    $('#bajada-n').textContent = `${estado.datos.caserios.length} caseríos`;
    $('#bajada-dias').textContent = textoBajada(nd);
    $('#aviso-ejemplo').hidden = !(estado.demo || m.ejemplo === true);
    const avisos = (m.avisos || []).map((a) => (typeof a === 'string' ? a : (a && (a.texto || a.mensaje)) || '')).filter(Boolean);
    const gen = Date.parse(m.generado_utc), horas = Math.round((Date.now() - gen) / 3600000);
    estado.vencido = !estado.demo && Date.now() > finMs();
    estado.viejo = !estado.demo && (estado.vencido || (!Number.isNaN(gen) && Date.now() - gen > 24 * 3600000));
    if (estado.vencido) avisos.unshift(`Este aviso ya venció: cubría hasta el ${etiquetaDia(fin, false)}, 12:59\u00A0p.\u00A0m. No lo use para decidir hasta que se actualice.`);
    else if (estado.viejo) avisos.unshift(`Este aviso se generó el ${fechaHoraUTC(m.generado_utc)} (hace ${horas} h) y puede estar desactualizado. Úselo con cuidado hasta que se actualice.`);
    $('#avisos-datos').innerHTML = avisos.map((t) => `<p class="aviso aviso--limite" role="note"><svg class="aviso__icono" aria-hidden="true"><use href="#i-revise"/></svg><span>${esc(t)}</span></p>`).join('');
  }
  function pintarResumen() {
    const cuenta = { proteja: 0, revise: 0, atento: 0, bajo: 0 };
    estado.datos.caserios.forEach((c) => { cuenta[nivelDe(c)]++; });
    const seg = NIVELES.filter((n) => cuenta[n]).map((n) =>
      `<span class="resumen__segmento nivel--${n}" style="flex:${cuenta[n]} 1 0" title="${esc(ETIQUETA[n])}: ${cuenta[n]}">${icono(n)}${cuenta[n]}</span>`).join('');
    const texto = NIVELES.map((n) => `${ETIQUETA[n]} ${cuenta[n]}`).join(' · ');
    $('#resumen').innerHTML = `<p class="resumen__hoy">${lineaHoy(cuenta)}</p><div class="resumen__barra" role="img" aria-label="Caseríos por nivel: ${esc(texto)}">${seg}</div><p class="resumen__texto">${esc(texto)} · ${estado.datos.caserios.length} caseríos. Toque un caserío para ver su detalle.</p>`;
  }
  function lineaHoy(cuenta) { // el resultado en una línea, armada con los datos
    const de = (n) => estado.orden.filter((c) => nivelDe(c) === n);
    const nom = (c) => `<strong>${esc(c.nombre)}</strong>`;
    const pr = de('proteja'), rv = de('revise'), at = de('atento');
    const pre = estado.viejo ? `Según el aviso del ${esc(fechaHoraUTC(estado.datos.meta && estado.datos.meta.generado_utc))}:` : 'Hoy:';
    const f = [];
    pr.forEach((c, i) => {
      const m = mananaVigente(c) ? ` (buena mañana: ${esc(rangoManana(c, false))})` : '';
      f.push(`${i === 0 ? pre + ' ' : ''}${nom(c)}, proteja el cultivo${m}.`);
    });
    if (rv.length) f.push(`${pr.length ? '' : pre + ' '}Revise su chacra: ${unir(rv.map((c) => c.nombre), (x) => nom({ nombre: x }))}.`);
    if (!pr.length && !rv.length) f.push(estado.viejo ? `${pre.replace(/:$/, ',')} ningún caserío llega al aviso.` : 'Hoy ningún caserío llega al aviso.');
    if (at.length) f.push(`Atento: ${unir(at.map((c) => c.nombre), (x) => nom({ nombre: x }))}.`);
    if (cuenta.bajo) f.push(at.length || pr.length || rv.length ? (cuenta.bajo === 1 ? 'El otro caserío, riesgo bajo.' : `Los otros ${cuenta.bajo} caseríos, riesgo bajo.`) : `Los ${cuenta.bajo} caseríos, riesgo bajo.`);
    return f.join(' ');
  }

  // ---------- Semáforo ----------
  function pintarLista() {
    const escala = Math.max(umbral() + 10, ...estado.datos.caserios.map((c) => Math.max(totales(c).modelo, totales(c).gfs)));
    const marca = (umbral() / escala) * 100;
    $('#lista').innerHTML = estado.orden.map((c) => {
      const n = nivelDe(c), t = totales(c);
      const manana = (n === 'proteja' && mananaVigente(c))
        ? `<span class="fila__manana"><svg aria-hidden="true" focusable="false"><use href="#i-aplicar"/></svg> Buena mañana: <strong>${esc(rangoManana(c, false))}</strong></span>` : '';
      const cuadro = mismoCuadro(c) ? `<span class="fila__cuadro">${esc(mismoCuadro(c))}</span>` : '';
      const barra = (rot, cls, v) => `<span class="barra"><span>${rot}</span><span class="barra__pista"><i class="${cls}" style="width:${Math.min(100, (v / escala) * 100)}%"></i><b style="left:${marca}%"></b></span><span class="barra__num">${num(v)}</span></span>`;
      return `<li><button class="fila nivel--${n}" type="button" data-id="${esc(c.id)}" aria-pressed="${c.id === estado.sel}">
        <span class="fila__cabeza"><span><span class="fila__nombre">${esc(c.nombre)}</span> <span class="fila__altitud">${num(c.altitud_m)}\u00A0m</span></span>${chip(n)}</span>
        <span class="fila__mensaje">${esc(mensajeDe(c))}</span>${manana}${cuadro}
        <span class="fila__bu" aria-label="BU acumuladas en ${estado.datos.dias.length} días: modelo ${t.modelo}, GFS ${t.gfs}">${barra('Modelo', 'm', t.modelo)}${barra('GFS', 'g', t.gfs)}</span>
      </button></li>`;
    }).join('');
    $('#leyenda-lista').textContent = `Unidades de tizón (BU) acumuladas en ${estado.datos.dias.length} días, del modelo frente al GFS (pronóstico mundial del servicio meteorológico de EE. UU., en cuadros de unos 27 km) tal cual. La marca vertical es el umbral de ${umbral()} BU.`;
  }

  // ---------- Gráficas SVG ----------
  function prepararHoras(c) {
    const dias = estado.datos.dias;
    return (c.horas || []).map((h, i) => ({ i, dia: dias.indexOf(diaCIP(h.t_peru)), rh: h.rh_pct, t: h.t_c, v: h.viento_ms, ll: h.lluvia_gfs_mm }));
  }
  function ejeDias(m, innerW, innerH, hs, selDia) {
    const N = hs.length, paso = innerW / N; let s = '';
    const dias = estado.datos.dias;
    dias.forEach((d, k) => {
      const idx = hs.filter((x) => x.dia === k).map((x) => x.i); if (!idx.length) return;
      const x0 = m.l + idx[0] * paso, x1 = m.l + (idx[idx.length - 1] + 1) * paso;
      if (k === selDia) s += `<rect x="${x0}" y="${m.t}" width="${x1 - x0}" height="${innerH}" fill="#1F3A5F" opacity=".1"/>`;
      if (k > 0) s += `<line x1="${x0}" x2="${x0}" y1="${m.t}" y2="${m.t + innerH}" stroke="#CFC8B8"/>`;
    });
    return s;
  }
  function rotulosDias(m, innerW, y, hs, selDia) {
    const N = hs.length, paso = innerW / N; let s = '';
    estado.datos.dias.forEach((d, k) => {
      const idx = hs.filter((x) => x.dia === k).map((x) => x.i); if (!idx.length) return;
      const xm = m.l + idx[0] * paso + 3;
      const p = partesFecha(d), ancho = innerW / estado.datos.dias.length;
      s += `<text x="${xm}" y="${y}" text-anchor="start" class="suave"${k === selDia ? ' font-weight="700" style="fill:#17201B"' : ''}>${ancho >= 46 ? SEM_CORTO[diaSemana(d)] + ' ' : ''}${p.d}</text>`;
    });
    return s;
  }
  function graficaBU(c, w, selDia) {
    const dias = c.dias || [], n = dias.length; if (!n) return '';
    const h = 240, m = { t: 26, r: 6, b: 40, l: 28 }, iw = w - m.l - m.r, ih = h - m.t - m.b;
    const ymax = Math.max(7, ...dias.map((d) => Math.max(d.modelo.bu, d.gfs.bu, d.gfs_altura.bu)));
    const y = (v) => m.t + ih - (v / ymax) * ih, gw = iw / n;
    const bw = Math.max(6, Math.min(18, Math.floor((gw - 8) / 3))), gap = 1;
    const apl = (c.aplicaciones && c.aplicaciones.modelo) || [];
    const series = [['modelo', 'p-modelo', '#1F3A5F'], ['gfs', 'p-gfs', '#5A6068'], ['gfs_altura', 'p-altura', '#B54708']];
    let s = '';
    [0, Math.round(ymax / 2), ymax].forEach((t) => {
      s += `<line x1="${m.l}" x2="${w - m.r}" y1="${y(t)}" y2="${y(t)}" stroke="#E4DFD2"/><text x="${m.l - 6}" y="${y(t) + 4}" text-anchor="end" class="suave">${t}</text>`;
    });
    dias.forEach((d, k) => {
      const gx = m.l + k * gw;
      if (k === selDia) s += `<rect x="${gx}" y="${m.t}" width="${gw}" height="${ih}" fill="#1F3A5F" opacity=".1"/>`;
      if (apl.includes(d.fecha)) s += `<rect x="${gx}" y="${m.t}" width="${gw}" height="${ih}" fill="#B42318" opacity=".16"/><svg x="${gx + gw / 2 - 8}" y="4" width="16" height="16" style="color:#B42318"><use href="#i-aplicar"/></svg>`;
      const x0 = gx + (gw - (3 * bw + 2 * gap)) / 2;
      series.forEach(([k2, pat, borde], i) => {
        const v = d[k2].bu, top = y(v), x = x0 + i * (bw + gap);
        s += `<rect x="${x}" y="${top}" width="${bw}" height="${Math.max(0, m.t + ih - top)}" fill="url(#${pat})" stroke="${borde}" stroke-width="1"/>`;
        s += `<text x="${x + bw / 2}" y="${top - 4}" text-anchor="middle" class="valor">${v}</text>`;
      });
      const p = partesFecha(d.fecha);
      s += `<text x="${gx + gw / 2}" y="${h - 22}" text-anchor="middle" class="suave"${k === selDia ? ' font-weight="700" style="fill:#17201B"' : ''}>${SEM_CORTO[diaSemana(d.fecha)]}</text><text x="${gx + gw / 2}" y="${h - 6}" text-anchor="middle" class="suave"${k === selDia ? ' font-weight="700" style="fill:#17201B"' : ''}>${gw >= 46 ? p.d + ' ' + MES[p.m - 1] : p.d}</text>`;
    });
    const t = totales(c);
    const desc = `BU por día, modelo ${dias.map((d) => d.modelo.bu).join(', ')}; GFS tal cual ${dias.map((d) => d.gfs.bu).join(', ')}; GFS corregido por altura ${dias.map((d) => d.gfs_altura.bu).join(', ')}. Totales: modelo ${t.modelo}, GFS ${t.gfs}, GFS corregido ${t.gfs_altura}.`;
    return `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="${esc(desc)}"><title>BU por día de ${esc(c.nombre)}</title>${s}</svg>`;
  }
  function graficaHumedad(hs, w, selDia, nombre) {
    const N = hs.length; if (!N) return '';
    const h = 150, m = { t: 14, r: 6, b: 24, l: 40 }, iw = w - m.l - m.r, ih = h - m.t - m.b, paso = iw / N;
    const y = (v) => m.t + ih - (v / 100) * ih;
    let s = ejeDias(m, iw, ih, hs, selDia);
    [0, 50, 100].forEach((t) => { s += `<line x1="${m.l}" x2="${w - m.r}" y1="${y(t)}" y2="${y(t)}" stroke="#E4DFD2"/><text x="${m.l - 6}" y="${y(t) + 4}" text-anchor="end" class="suave">${t}</text>`; });
    let hum = 0;
    hs.forEach((x) => {
      if (x.rh == null) return;
      const es = x.rh >= 85; if (es) hum++;
      s += `<rect x="${m.l + x.i * paso}" y="${y(x.rh)}" width="${Math.max(1, paso - (paso > 3 ? .6 : 0))}" height="${m.t + ih - y(x.rh)}" fill="${es ? '#1F3A5F' : '#B9C4D3'}"/>`;
    });
    s += `<line x1="${m.l}" x2="${w - m.r}" y1="${y(85)}" y2="${y(85)}" stroke="#B42318" stroke-width="2" stroke-dasharray="6 4"/><text x="${m.l - 6}" y="${y(85) + 4}" text-anchor="end" style="fill:#B42318;font-weight:700">85</text>`;
    s += rotulosDias(m, iw, h - 6, hs, selDia);
    return { hum, svg: `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="Humedad relativa por hora de ${esc(nombre)} en ${estado.datos.dias.length} ${estado.datos.dias.length === 1 ? 'día' : 'días'}; ${hum} horas con 85 % o más"><title>Humedad relativa por hora</title>${s}</svg>` };
  }
  function graficaTemperatura(hs, w, selDia, nombre) {
    const v = hs.filter((x) => x.t != null).map((x) => x.t); if (!v.length) return '';
    const h = 130, m = { t: 12, r: 6, b: 24, l: 40 }, iw = w - m.l - m.r, ih = h - m.t - m.b, paso = iw / hs.length;
    const lo = Math.floor(Math.min(...v) - 1), hi = Math.ceil(Math.max(...v) + 1);
    const y = (t) => m.t + ih - ((t - lo) / (hi - lo)) * ih;
    let s = ejeDias(m, iw, ih, hs, selDia);
    [lo, Math.round((lo + hi) / 2), hi].forEach((t) => { s += `<line x1="${m.l}" x2="${w - m.r}" y1="${y(t)}" y2="${y(t)}" stroke="#E4DFD2"/><text x="${m.l - 6}" y="${y(t) + 4}" text-anchor="end" class="suave">${t} °C</text>`; });
    let d = '', pen = false;
    hs.forEach((x) => { if (x.t == null) { pen = false; return; } d += `${pen ? 'L' : 'M'}${(m.l + (x.i + .5) * paso).toFixed(1)} ${y(x.t).toFixed(1)} `; pen = true; });
    s += `<path d="${d}" fill="none" stroke="#B54708" stroke-width="2.2" stroke-linejoin="round"/>`;
    s += rotulosDias(m, iw, h - 6, hs, selDia);
    return `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="Temperatura por hora de ${esc(nombre)}, de ${Math.min(...v)} a ${Math.max(...v)} grados"><title>Temperatura por hora</title>${s}</svg>`;
  }
  function graficaLluvia(hs, w, selDia, nombre) {
    const v = hs.filter((x) => x.ll != null).map((x) => x.ll); if (!hs.length) return '';
    const h = 120, m = { t: 12, r: 6, b: 24, l: 40 }, iw = w - m.l - m.r, ih = h - m.t - m.b, paso = iw / hs.length;
    const max = Math.max(2, Math.ceil(Math.max(0, ...v)));
    const y = (q) => m.t + ih - (q / max) * ih;
    let s = ejeDias(m, iw, ih, hs, selDia);
    [0, max].forEach((t) => { s += `<line x1="${m.l}" x2="${w - m.r}" y1="${y(t)}" y2="${y(t)}" stroke="#E4DFD2"/><text x="${m.l - 6}" y="${y(t) + 4}" text-anchor="end" class="suave">${t} mm</text>`; });
    hs.forEach((x) => { if (x.ll != null && x.ll > 0) s += `<rect x="${m.l + x.i * paso}" y="${y(x.ll)}" width="${Math.max(1.5, paso - .6)}" height="${m.t + ih - y(x.ll)}" fill="#2B6F77"/>`; });
    s += rotulosDias(m, iw, h - 6, hs, selDia);
    const tot = v.reduce((a, b) => a + b, 0);
    return `<svg viewBox="0 0 ${w} ${h}" width="${w}" height="${h}" role="img" aria-label="Lluvia del GFS de 27 km por hora en ${esc(nombre)}; total ${num(tot, 1)} milímetros en la semana"><title>Lluvia del GFS de 27 km por hora</title>${s}</svg>`;
  }
  function tablaNumeros(c, hs) {
    const filas = (c.dias || []).map((d, k) => {
      const ll = hs.filter((x) => x.dia === k && x.ll != null);
      const tot = ll.length ? num(ll.reduce((a, x) => a + x.ll, 0), 1) : '—';
      return `<tr><td>${esc(rotuloDia(d.fecha, true))}</td><td>${num(d.modelo.horas_humedas)}</td><td>${num(d.modelo.t_media_c, 1)}</td><td>${num(d.modelo.bu)}</td><td>${num(d.gfs.bu)}</td><td>${num(d.gfs_altura.bu)}</td><td>${tot}</td></tr>`;
    }).join('');
    return `<details class="numeros"><summary>Ver los números de cada día</summary><div class="tabla-caja"><table class="numeros"><thead><tr><th>Día</th><th>Horas con 85 % o más</th><th>T media de esas horas (°C)</th><th>BU modelo</th><th>BU GFS</th><th>BU GFS por altura</th><th>Lluvia GFS 27 km (mm)</th></tr></thead><tbody>${filas}</tbody></table></div></details>`;
  }

  // ---------- Detalle del caserío ----------
  function anchoGrafica() {
    const el = $('#detalle .detalle__cuerpo'); if (!el) return 340;
    const cs = getComputedStyle(el);
    return Math.max(280, Math.floor(el.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight)));
  }
  function pintarDetalle() {
    const c = porId(estado.sel); if (!c) return;
    const n = nivelDe(c), t = totales(c), def = defNivel(n), hs = prepararHoras(c);
    const wa = c.parte_texto ? `https://wa.me/?text=${encodeURIComponent(parte(c))}` : '';
    const apl = (c.aplicaciones && c.aplicaciones.modelo) || [];
    const motivo = MOTIVO[c.manana_motivo];
    const manana = (n === 'proteja' && mananaVigente(c))
      ? `<div class="manana"><svg aria-hidden="true" focusable="false"><use href="#i-aplicar"/></svg><p><strong>Buena mañana para aplicar: ${esc(rangoManana(c, true))}</strong><small>Primera mañana buena entre las 6 y las 10\u00A0a.\u00A0m.${motivo ? `, ${esc(motivo)}` : ''}. Siga la etiqueta del producto y consulte al SENASA.</small></p></div>` : '';
    $('#detalle').innerHTML = `<article class="detalle__tarjeta" aria-labelledby="t-caserio">
      <header class="detalle__cabeza nivel--${n}">
        <a class="solo-movil" href="#semaforo" style="color:inherit">← Volver al semáforo</a>
        <h2 id="t-caserio">${esc(c.nombre)}</h2>
        <p class="sub">${num(c.altitud_m)}\u00A0m de altitud</p>
        ${mismoCuadro(c) ? `<p class="sub detalle__cuadro">${esc(mismoCuadro(c))}${estado.demo ? '' : ': las cifras son las mismas'}.</p>` : ''}
        <p class="detalle__mensaje">${icono(n)}<span>${esc(mensajeDe(c))}</span></p>
      </header>
      <div class="detalle__cuerpo">
        ${manana}
        <div class="regla">
          <p class="regla__nivel nivel--${n}"><strong>Nivel ${esc(ETIQUETA[n])}.</strong> Regla: ${esc(def.regla)}. ${esc(LO_MARCA[c.lo_marca] || '')}</p>
          <p>BU acumuladas en ${estado.datos.dias.length} días: <strong>${num(t.modelo)}</strong> del modelo, <strong>${num(t.gfs)}</strong> del GFS tal cual y <strong>${num(t.gfs_altura)}</strong> del GFS corregido por altura. Recomendar proteger exige llegar a ${umbral()} BU o más${estado.datos.meta && estado.datos.meta.min_dias ? `, con al menos ${estado.datos.meta.min_dias} días entre aplicaciones` : ''}.</p>
        </div>
        <div class="bloque">
          <h3>BU por día, modelo frente al GFS</h3>
          <p class="bloque__rotulo">Cuántas unidades de tizón suma cada día. Índice de condiciones favorables, no pronóstico de brotes.</p>
          <div class="grafica" id="g-bu"></div>
          <ul class="leyenda">
            <li><svg viewBox="0 0 22 22" aria-hidden="true"><rect width="22" height="22" fill="url(#p-modelo)"/></svg><span>Modelo <b>${num(t.modelo)}</b> BU</span></li>
            <li><svg viewBox="0 0 22 22" aria-hidden="true"><rect x=".5" y=".5" width="21" height="21" fill="url(#p-gfs)" stroke="#5A6068"/></svg><span>GFS tal cual <b>${num(t.gfs)}</b> BU</span></li>
            <li><svg viewBox="0 0 22 22" aria-hidden="true"><rect x=".5" y=".5" width="21" height="21" fill="url(#p-altura)" stroke="#B54708"/></svg><span>GFS corregido por altura <b>${num(t.gfs_altura)}</b> BU</span></li>
            ${apl.length ? `<li><svg viewBox="0 0 24 24" aria-hidden="true" style="color:#B42318"><use href="#i-aplicar"/></svg><span>Día en que el modelo llega a ${umbral()} BU acumuladas: <b>${esc(apl.map((f) => etiquetaDia(f, false)).join(', '))}</b></span></li>` : ''}
          </ul>
          ${(t.gfs_altura >= umbral() && (n === 'bajo' || n === 'atento')) ? `<p class="bloque__rotulo nota-altura">El GFS corregido por altura llega a ${num(t.gfs_altura)} BU. Es solo una cifra para comparar y no cambia el nivel: el nivel lo deciden el modelo y el GFS tal cual.</p>` : ''}
        </div>
        <div class="bloque">
          <h3>Horas de humedad y temperatura</h3>
          <p class="bloque__rotulo" id="r-hum"></p>
          <div class="grafica" id="g-hum"></div>
          <div class="grafica" id="g-temp"></div>
        </div>
        <div class="bloque">
          <h3>Lluvia</h3>
          <p class="bloque__rotulo bloque__rotulo--lluvia">${esc(rotuloLluvia())}</p>
          <div class="grafica" id="g-lluvia"></div>
        </div>
        ${tablaNumeros(c, hs)}
        ${compartirHTML(c, wa)}
      </div>
    </article>`;
    $('#r-hum').textContent = '';
    dibujarGraficas();
    const bc = $('#copiar-parte'); if (bc) bc.addEventListener('click', copiarParte);
  }
  function compartirHTML(c, wa) {
    const audio = (typeof c.audio === 'string' && c.audio) ? `<audio controls src="${esc(c.audio)}">Su navegador no reproduce audio.</audio>` : '';
    return `<div class="compartir">
          <h3>Parte para compartir</h3>
          ${c.parte_texto ? `<p class="parte" id="parte-texto">${esc(parte(c))}</p>
          ${estado.demo || estado.vencido ? '' : `<div class="acciones">
            <a class="boton boton--whatsapp" href="${wa}" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M3 3h18v14H9l-6 5z"/></svg>Compartir por WhatsApp</a>
            <button class="boton boton--sec" type="button" id="copiar-parte">Copiar el parte</button>
          </div>`}` : '<p>Este caserío no trae parte en el archivo de datos.</p>'}
          ${audio}
        </div>`;
  }
  // El parte que se comparte: fecha del aviso, texto del caserío y enlace directo al caserío.
  function parte(c) {
    const f = fechaHoraUTC(estado.datos.meta && estado.datos.meta.generado_utc);
    const texto = c.parte_texto.replace(/^Rancha al día,\s*/, '');
    return `${estado.demo ? 'EJEMPLO, NO USAR. ' : ''}Rancha al día · aviso del ${f} ${texto} Vea su caserío: ${location.origin}${location.pathname}#c=${c.id}`;
  }
  function rotuloLluvia() {
    const t = (estado.datos.meta && estado.datos.meta.lluvia_rotulo) || 'lluvia del GFS de 27 km, el modelo no la reduce';
    return t.charAt(0).toUpperCase() + t.slice(1) + '.';
  }
  function dibujarGraficas() {
    const c = porId(estado.sel); if (!c || !$('#g-bu')) return;
    const w = anchoGrafica(), hs = prepararHoras(c);
    $('#g-bu').innerHTML = graficaBU(c, w, estado.dia);
    if (hs.length) {
      const g = graficaHumedad(hs, w, estado.dia, c.nombre);
      $('#g-hum').innerHTML = g.svg + '<ul class="leyenda"><li><svg viewBox="0 0 22 22" aria-hidden="true"><rect width="22" height="22" fill="#1F3A5F"/></svg><span>Hora con humedad de 85 % o más</span></li><li><svg viewBox="0 0 22 22" aria-hidden="true"><rect width="22" height="22" fill="#B9C4D3"/></svg><span>Hora con menos de 85 %</span></li></ul>';
      $('#r-hum').textContent = `Humedad relativa por hora del modelo (%). ${g.hum} de ${hs.length} horas llegan a 85 % o más; esas son las que suman BU. Abajo, la temperatura (°C). Cada día empieza a la 1:00\u00A0p.\u00A0m. La franja gris marca el día elegido en el mapa.`;
      $('#g-temp').innerHTML = graficaTemperatura(hs, w, estado.dia, c.nombre);
      $('#g-lluvia').innerHTML = graficaLluvia(hs, w, estado.dia, c.nombre);
    } else {
      $('#g-hum').innerHTML = '<p>Este archivo no trae horas para este caserío.</p>';
    }
  }
  async function copiarParte() {
    const c = porId(estado.sel); if (!c || !c.parte_texto || estado.demo || estado.vencido) return;
    try { await navigator.clipboard.writeText(parte(c)); }
    catch (e) { const r = document.createRange(); r.selectNodeContents($('#parte-texto')); const s = getSelection(); s.removeAllRanges(); s.addRange(r); try { document.execCommand('copy'); } catch (e2) { /* sin permiso */ } }
    avisar('Parte copiado');
  }
  let temporizador;
  function avisar(texto) { const t = $('#toast'); t.textContent = texto; t.classList.add('visible'); clearTimeout(temporizador); temporizador = setTimeout(() => t.classList.remove('visible'), 3000); }

  // ---------- Selección ----------
  function seleccionar(id, desdeLista, mover = true, url = true) {
    if (!porId(id)) return;
    estado.sel = id;
    if (url && window.history && history.replaceState) { try { history.replaceState(null, '', '#c=' + id); } catch (e) { /* sin historial */ } }
    document.querySelectorAll('.fila').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.id === id)));
    pintarDetalle();
    marcarMarcadores();
    if (mapa && mover) { const c = porId(id); mapa.panTo([c.lat, c.lon], { animate: !REDUCIDO }); }
    if (desdeLista && window.innerWidth < 1024) {
      const sec = $('#caserio'); sec.scrollIntoView({ block: 'start', behavior: REDUCIDO ? 'auto' : 'smooth' }); sec.focus({ preventScroll: true });
    }
  }

  // ---------- Mapa ----------
  function pintarControlesMapa() {
    $('#dias').innerHTML = estado.datos.dias.map((d, k) => {
      const p = partesFecha(d), pasado = esPasado(d);
      const sem = (d === estado.hoyCIP && estado.enCurso) ? 'en curso' : pasado ? 'ya pasó' : SEM_CORTO[diaSemana(d)];
      return `<button class="dia${pasado ? ' dia--pasado' : ''}" type="button" data-dia="${k}" aria-pressed="${k === estado.dia}" aria-label="${esc(rotuloDia(d, true))}"><span class="dia__sem">${sem}</span><span class="dia__fecha">${p.d} ${MES[p.m - 1]}</span></button>`;
    }).join('');
    $('#leyenda-mapa').innerHTML = '<span style="background:#fff;border-right:1px solid #CFC8B8">BU del día</span>' +
      [0, 1, 2, 3, 4, 5, 6, 7].map((v) => v === 0 ? '<span style="background:#fff;border-right:1px solid #CFC8B8">0</span>' : `<span class="${v >= 5 ? 't' : ''}" style="background:${RAMPA[v - 1]}">${v}</span>`).join('');
    actualizarEstadoMapa();
  }
  function actualizarEstadoMapa() {
    const d = estado.datos.dias[estado.dia];
    $('#mapa-estado').textContent = `${rotuloDia(d, true)}: ${estado.gfs ? 'GFS de 27 km, sin el modelo (interpolado a cuadros de 3 km)' : 'modelo de 3 km'}.`;
    const b = $('#interruptor-gfs'); b.setAttribute('aria-pressed', String(estado.gfs));
    $('#interruptor-texto').textContent = estado.gfs ? 'Ver con el modelo de 3 km' : 'Ver con GFS de 27 km';
  }
  function limitesMalla() {
    const la = estado.datos.malla.lats, lo = estado.datos.malla.lons;
    const dlat = (la[la.length - 1] - la[0]) / (la.length - 1), dlon = (lo[lo.length - 1] - lo[0]) / (lo.length - 1);
    return { dlat, dlon, sur: la[0] - dlat / 2, norte: la[la.length - 1] + dlat / 2, oeste: lo[0] - dlon / 2, este: lo[lo.length - 1] + dlon / 2 };
  }
  function pintarCapa() {
    const mp = estado.gfs ? estado.datos.mapas.gfs : estado.datos.mapas.modelo;
    const g = mp[estado.dia] || mp[0]; if (!g || !lienzo) return;
    const S = 8, NR = g.length, NC = g[0].length;
    lienzo.width = NC * S; lienzo.height = NR * S;
    const x = lienzo.getContext('2d'); x.clearRect(0, 0, lienzo.width, lienzo.height);
    for (let r = 0; r < NR; r++) for (let c = 0; c < NC; c++) {
      const v = g[r][c]; if (v > 0) { x.fillStyle = RAMPA[Math.min(7, Math.round(v)) - 1]; x.fillRect(c * S, (NR - 1 - r) * S, S, S); } // fila 0 = sur
    }
    if (capa) capa.setUrl(lienzo.toDataURL());
  }
  function marcarMarcadores() {
    Object.keys(marcadores).forEach((id) => {
      const el = marcadores[id].getElement(); if (!el) return;
      const sel = id === estado.sel; el.firstElementChild && el.firstElementChild.classList.toggle('marcador--sel', sel);
      marcadores[id].setZIndexOffset(ZINDEX[nivelDe(porId(id))] + (sel ? 4000 : 0));
    });
  }
  function leerCelda(ll) {
    estado.celda = ll; const el = $('#mapa-celda'); if (!ll) return;
    const { lats, lons } = estado.datos.malla, L0 = limitesMalla();
    const r = Math.round((ll.lat - lats[0]) / L0.dlat), c = Math.round((ll.lng - lons[0]) / L0.dlon);
    const fin = estado.datos.mapas.modelo[estado.dia];
    if (!fin || r < 0 || c < 0 || r >= fin.length || c >= fin[0].length) { el.textContent = 'Ese punto queda fuera de la malla de 3 km.'; return; }
    const d = estado.datos.dias[estado.dia];
    el.textContent = `Cuadro de 3 km, fila ${r}, columna ${c}. ${rotuloDia(d, true)}: modelo ${estado.datos.mapas.modelo[estado.dia][r][c]} BU, GFS de 27 km ${estado.datos.mapas.gfs[estado.dia][r][c]} BU.`;
  }
  function iniciarMapa() {
    const caja = $('#mapa-lienzo');
    if (!window.L) { caja.innerHTML = '<p class="sin-mapa"><strong>No se pudo cargar el mapa.</strong> Puede que no tenga conexión. El semáforo y el detalle del caserío siguen funcionando.</p>'; return; }
    $('#mapa-movil').hidden = !MOVIL;
    const B = limitesMalla(), bounds = [[B.sur, B.oeste], [B.norte, B.este]];
    lienzo = document.createElement('canvas');
    mapa = L.map(caja, { zoomControl: true, dragging: !MOVIL, keyboard: true, zoomSnap: 0.25, maxBounds: L.latLngBounds(bounds).pad(1.5), minZoom: 7 });
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 17, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors' }).addTo(mapa);
    capa = L.imageOverlay('data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==', bounds, { opacity: .78, className: 'celdas-3km', interactive: false, alt: '' }).addTo(mapa);
    mapa.fitBounds(bounds, { padding: [4, 4] });
    pintarCapa();
    estado.datos.caserios.forEach((c) => {
      const n = nivelDe(c);
      const ic = L.divIcon({ className: '', html: `<span class="marcador nivel--${n}">${icono(n)}</span>`, iconSize: [30, 30], iconAnchor: [15, 15] });
      const mk = L.marker([c.lat, c.lon], { icon: ic, title: `${c.nombre}, ${ETIQUETA[n]}`, alt: `${c.nombre}, nivel ${ETIQUETA[n]}`, keyboard: true, zIndexOffset: ZINDEX[n] }).addTo(mapa);
      mk.bindTooltip(`${c.nombre} · ${ETIQUETA[n]}`, { direction: 'top', offset: [0, -14] });
      mk.on('click', () => { seleccionar(c.id, false); const sec = $('#caserio'); if (window.innerWidth < 1024) { sec.scrollIntoView({ block: 'start', behavior: REDUCIDO ? 'auto' : 'smooth' }); } });
      marcadores[c.id] = mk;
    });
    mapa.on('click', (e) => leerCelda(e.latlng));
    marcarMarcadores();
    setTimeout(() => mapa.invalidateSize(), 200);
  }

  // ---------- Límites ----------
  function pintarNiveles() {
    $('#niveles').innerHTML = NIVELES.map((n) => { const d = defNivel(n); return `<li class="nivel--${n}-fila">${chip(n)}<span><strong>${esc(d.mensaje)}.</strong> Cuando ${esc(d.regla)}.</span></li>`; }).join('');
    const m = estado.datos.meta || {};
    $('#cuenta-inicio').textContent = `${etiquetaDia(estado.datos.dias[0], false)}, 1:00\u00A0p.\u00A0m.`;
    $('#nota-umbral').textContent = `La regla de ${umbral()} BU o más es la del índice del CIP. El umbral de ${umbralAtento()} BU para «Atento» es propio del equipo y está sin validar con brotes observados.${m.min_dias ? ` El mínimo entre aplicaciones que se usa es de ${m.min_dias} días.` : ''}`;
  }

  // ---------- Arranque ----------
  function mostrarError() {
    $('#lista').innerHTML = '';
    $('#detalle').innerHTML = '';
    $('#resumen').innerHTML = '';
    $('#leyenda-lista').hidden = true;
    document.querySelector('.ayuda--bu').hidden = true;
    $('#avisos-datos').innerHTML = '<div class="aviso aviso--error" role="alert"><svg class="aviso__icono" aria-hidden="true"><use href="#i-proteja"/></svg><div><p><strong>No se pudo cargar el pronóstico.</strong> Revise su señal y vuelva a cargar la página.</p><button type="button" id="reintentar">Volver a cargar</button></div></div>';
    $('#reintentar').addEventListener('click', () => location.reload());
    $('#ficha-linea').textContent = 'Sin datos del pronóstico';
  }
  function enlazarEventos() {
    $('#lista').addEventListener('click', (e) => { const b = e.target.closest('.fila'); if (b) seleccionar(b.dataset.id, true); });
    $('#dias').addEventListener('click', (e) => {
      const b = e.target.closest('.dia'); if (!b) return;
      estado.dia = +b.dataset.dia;
      document.querySelectorAll('.dia').forEach((x) => x.setAttribute('aria-pressed', String(+x.dataset.dia === estado.dia)));
      actualizarEstadoMapa(); pintarCapa(); dibujarGraficas(); if (estado.celda) leerCelda(estado.celda);
    });
    $('#interruptor-gfs').addEventListener('click', () => { estado.gfs = !estado.gfs; actualizarEstadoMapa(); pintarCapa(); if (estado.celda) leerCelda(estado.celda); });
    window.addEventListener('hashchange', () => { const id = caserioDelEnlace(); if (id && id !== estado.sel) seleccionar(id, true); });
    let t; window.addEventListener('resize', () => { clearTimeout(t); t = setTimeout(() => { dibujarGraficas(); if (mapa) mapa.invalidateSize(); }, 150); });
  }
  async function iniciar() {
    let r;
    try { r = await cargar(); } catch (e) { mostrarError(); return; }
    estado.datos = r.datos; estado.demo = r.demo; estado.hoyCIP = r.demo ? r.datos.dias[0] : hoyCIP(); estado.enCurso = diaEnCurso();
    if (estado.enCurso) estado.dia = estado.datos.dias.indexOf(estado.hoyCIP);
    ordenar();
    estado.sel = estado.orden[0].id;
    pintarCabecera(); pintarResumen(); pintarLista(); pintarNiveles(); pintarControlesMapa();
    enlazarEventos();
    iniciarMapa();
    const directo = caserioDelEnlace();
    if (directo) seleccionar(directo, true); else seleccionar(estado.sel, false, false, false);
  }
  function caserioDelEnlace() { // enlace directo: #c=<id>
    const m = /^#c=([^&]+)/.exec(location.hash); if (!m) return null;
    let id = m[1]; try { id = decodeURIComponent(id); } catch (e) { /* queda tal cual */ }
    return porId(id) ? id : null;
  }
  iniciar();
})();
