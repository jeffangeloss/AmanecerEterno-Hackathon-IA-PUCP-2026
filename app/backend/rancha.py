"""
Rancha al día: GFS actual (Open-Meteo) -> modelo final (models/final) -> cip_85 -> piso de seguridad -> app/frontend/public/data/rancha.json

Uso (desde la raíz del repo):
    python app/backend/rancha.py [--device auto|cpu|cuda] [--dias 7] [--salida RUTA] [--models models/final]
                                 [--sin-lluvia] [--entrada gfs.npz --ahora YYYYMMDDHH]

Pasos
  1. Baja el GFS de Open-Meteo (get_gfs_forecast): 7 días de 13:00 a 12:59 hora de Perú (los días del cip_85), desde el último inicio de día
     (13:00 de Perú) hasta 7 días después, con 6 h de contexto a cada lado (el modelo usa de t-6 a t+6). Caché de 1 h en app/backend/gfs_cache_rancha.npz.
  2. Corre el envío final, amanecer.final.Pronosticador, con los valores por defecto de predecir (envío 6 + ajuste por hora I00).
     Si falta contexto, el modelo avisa (UserWarning) y el aviso queda en meta.avisos.
  3. Suaviza la hora de las 7 p. m. (00 UTC) solo en la salida del modelo.
  4. cip_85 (variedad S, 85 % de humedad, 30 BU o más, 5 días entre aplicaciones) por cuadro de 3 km para el modelo y el GFS tal cual, y por caserío
     para el modelo, el GFS tal cual y el GFS corregido por altura (dz de caserios.json).
  5. Piso de seguridad y niveles (rancha_indice.clasificar), mañana sugerida y parte de texto.
  6. La lluvia del GFS se pide por punto a Open-Meteo, con el rótulo «lluvia del GFS de 27 km, el modelo no la reduce».
Convenciones: GFS con fila 0 al norte; malla de 3 km con fila 0 al sur; tiempos 'YYYYMMDDHH' en UTC; horas de Perú = UTC - 5.
No escribe el DEM de la competencia ni valores derivados de él salvo dz por caserío (caserios.json).
"""
import argparse
import json
import sys
import time
import warnings
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

APP = Path(__file__).resolve().parent
RAIZ = APP.parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(APP))

import rancha_indice as RI  # noqa: E402
from gfs_forecast import API, get_gfs_forecast, requests  # noqa: E402

SALIDA = RAIZ / 'app' / 'frontend' / 'public' / 'data' / 'rancha.json'
MODELOS = RAIZ / 'models' / 'final'
CASERIOS = APP / 'caserios.json'
CACHE = APP / 'gfs_cache_rancha.npz'
CONTEXTO_H = 6                       # el modelo usa t-6..t+6
META_GFS = 'https://api.open-meteo.com/data/ncep_gfs025/static/meta.json'
MODELO = 'sub_i00: envío 6 + ajuste por hora I00 (models/final), uno de los 2 envíos finales de Kaggle'
ENVIO_KAGGLE = 'sub_i00 (ref 59374878, público 0,51381)'
LLUVIA_ROTULO = 'lluvia del GFS de 27 km, el modelo no la reduce'


def hora_peru(t_utc):
    """'2026120618' -> '2026-12-06T13:00-05:00'."""
    return (datetime.strptime(str(t_utc), '%Y%m%d%H') - timedelta(hours=RI.UTC_A_PERU_H)).strftime('%Y-%m-%dT%H:00-05:00')


def corrida_gfs_utc():
    """Inicialización de la última corrida GFS publicada por Open-Meteo (mejor esfuerzo; None si no responde)."""
    try:
        ts = requests.get(META_GFS, timeout=15).json()['last_run_initialisation_time']
        return datetime.fromtimestamp(ts, timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    except Exception:
        return None


def inicio_ventana(ahora):
    """Último inicio de día cip_85 (13:00 de Perú = 18 UTC) que no pasa de `ahora` (UTC, hora entera)."""
    s = ahora.replace(hour=18, minute=0, second=0, microsecond=0)
    return s - timedelta(days=1) if s > ahora else s


def horas_de(s0, n):
    return [(s0 + timedelta(hours=k)).strftime('%Y%m%d%H') for k in range(n)]


def dias_completos(times, s0, ndias):
    """Cuántos días cip_85 seguidos desde s0 tienen sus 24 horas en times."""
    hay = set(str(t) for t in times)
    n = 0
    for d in range(ndias):
        if all(h in hay for h in horas_de(s0 + timedelta(days=d), 24)):
            n += 1
        else:
            break
    return n


def bajar_gfs(s0, ndias, ahora, cache=CACHE):
    past = int((ahora - s0).total_seconds() // 3600) + CONTEXTO_H
    fin = s0 + timedelta(hours=24 * ndias + CONTEXTO_H)
    fh = int((fin - ahora).total_seconds() // 3600) + 1
    desde = (s0 - timedelta(hours=CONTEXTO_H)).strftime('%Y%m%d%H')
    hasta = (s0 + timedelta(hours=24 * ndias + CONTEXTO_H - 1)).strftime('%Y%m%d%H')     # contexto t+6 de la última hora
    for edad in (1.0, 0.0):                                     # la caché solo vale si cubre el pedido; si no, vuelve a bajar
        X, times = get_gfs_forecast(forecast_hours=fh, past_hours=past, cache_path=str(cache), cache_max_age_h=edad)
        times = np.asarray(times).astype(str)
        if dias_completos(times, s0, ndias) == ndias and RI.cubre(times, desde, hasta):
            break
    return X, times, past, fh


def bajar_lluvia(caserios, past, fh, retries=4):
    """Lluvia horaria del GFS (mm) en cada caserío: dict 'YYYYMMDDHH' -> array (n_caserios,). Devuelve (dict, None) o (None, motivo)."""
    params = {'latitude': ','.join(str(c['lat']) for c in caserios), 'longitude': ','.join(str(c['lon']) for c in caserios),
              'hourly': 'precipitation', 'models': 'gfs_global', 'timezone': 'GMT', 'past_hours': past, 'forecast_hours': fh}
    ultimo = None
    for intento in range(retries):
        try:
            r = requests.get(API, params=params, timeout=60)
            if r.status_code == 200:
                js = r.json()
                js = js if isinstance(js, list) else [js]
                out = {}
                for k, j in enumerate(js):
                    h = j['hourly']
                    for t, v in zip(h['time'], h['precipitation']):
                        key = t.replace('-', '').replace('T', '')[:10]
                        out.setdefault(key, np.full(len(caserios), np.nan))[k] = np.nan if v is None else float(v)
                return out, None
            ultimo = 'HTTP %s' % r.status_code
            if r.status_code == 429:
                time.sleep(20 * (intento + 1))
                continue
            break
        except Exception as e:                                  # sin red o respuesta rara: no se detiene el producto
            ultimo = str(e)[:120]
            time.sleep(3)
    return None, ultimo


def _r(x, nd=1):
    return None if x is None or not np.isfinite(x) else round(float(x), nd)


def armar_documento(P, G, tt, caserios, wrf_lats, wrf_lons, lluvia, ahora_utc, gfs_corrida, avisos):
    """P y G: (n, 70, 35, 4) del modelo (con 00 UTC suavizado) y del GFS tal cual en la malla de 3 km (RH %, T K, U, V m/s; fila 0 al sur).
    tt: n tiempos 'YYYYMMDDHH'. lluvia: (n, n_caserios) en mm o None. Devuelve el diccionario de rancha.json."""
    tt = [str(t) for t in tt]
    avisos = list(avisos)
    nc = len(caserios)
    fi = np.array([c['fila'] for c in caserios])
    co = np.array([c['col'] for c in caserios])
    dz = np.array([c['dz_m'] for c in caserios], float)

    fechas, bu_m, _, _ = RI.bu_horario(P[..., 0], P[..., 1] - 273.15, tt)
    fe_g, bu_g, _, _ = RI.bu_horario(G[..., 0], G[..., 1] - 273.15, tt)
    assert fechas == fe_g
    nd = len(fechas)
    ap_m = np.array([[len(RI.aplicaciones(bu_m[:, i, j])) for j in range(bu_m.shape[2])] for i in range(bu_m.shape[1])], int)
    ap_g = np.array([[len(RI.aplicaciones(bu_g[:, i, j])) for j in range(bu_g.shape[2])] for i in range(bu_g.shape[1])], int)

    # series por caserío en el cuadro elegido: (n, nc, 4)
    PC, GC = P[:, fi, co, :].astype(np.float64), G[:, fi, co, :].astype(np.float64)
    rh_a, t_a = RI.gfs_altura(GC[..., 0], GC[..., 1], dz[None, :])
    src = {'modelo': (PC[..., 0], PC[..., 1]), 'gfs': (GC[..., 0], GC[..., 1]), 'gfs_altura': (rh_a, t_a)}
    cip = {k: RI.bu_horario(rh, t - 273.15, tt) for k, (rh, t) in src.items()}        # fechas, BU (nd, nc), n, Tm

    t_peru = [datetime.strptime(t, '%Y%m%d%H') - timedelta(hours=RI.UTC_A_PERU_H) for t in tt]
    ahora_peru = ahora_utc - timedelta(hours=RI.UTC_A_PERU_H)
    viento = np.hypot(PC[..., 2], PC[..., 3])

    total_m = [int(cip['modelo'][1][:, k].sum()) for k in range(nc)]
    total_g = [int(cip['gfs'][1][:, k].sum()) for k in range(nc)]
    orden = sorted(range(nc), key=lambda k: (-total_m[k], -total_g[k], caserios[k]['id']))
    rango = {k: r + 1 for r, k in enumerate(orden)}

    salida = []
    for k, c in enumerate(caserios):
        cl = RI.clasificar(list(cip['modelo'][1][:, k]), list(cip['gfs'][1][:, k]))
        dias = []
        for d in range(nd):
            e = {'fecha': fechas[d]}
            for s in ('modelo', 'gfs', 'gfs_altura'):
                _, b, n, Tm = cip[s]
                e[s] = {'horas_humedas': int(n[d, k]), 't_media_c': _r(Tm[d, k]), 'bu': int(b[d, k])}
            dias.append(e)
        ll = lluvia[:, k] if lluvia is not None else np.full(len(tt), np.nan)
        manana = motivo = fecha_cruce = None
        if cl['nivel'] == 'proteja':
            fecha_cruce = fechas[cl['idx_cruce']]
            manana, motivo = RI.manana_sugerida(t_peru, viento[:, k], ll, fecha_cruce, ahora_peru)
        horas = [{'t_peru': hora_peru(tt[i]), 'rh_pct': int(round(float(PC[i, k, 0]))), 't_c': _r(PC[i, k, 1] - 273.15),
                  'viento_ms': _r(viento[i, k]), 'lluvia_gfs_mm': _r(ll[i])} for i in range(len(tt))]
        salida.append({
            'id': c['id'], 'nombre': c['nombre'], 'lat': c['lat'], 'lon': c['lon'], 'altitud_m': c['altitud_m'],
            'fila': int(c['fila']), 'col': int(c['col']), 'dz_m': int(c['dz_m']),
            'dias': dias,
            'bu_total': {'modelo': total_m[k], 'gfs': total_g[k], 'gfs_altura': int(cip['gfs_altura'][1][:, k].sum())},
            'aplicaciones': {'modelo': [fechas[i] for i in cl['ap_modelo']], 'gfs': [fechas[i] for i in cl['ap_gfs']],
                             'gfs_altura': [fechas[i] for i in RI.aplicaciones(list(cip['gfs_altura'][1][:, k]))]},
            'lo_marca': cl['lo_marca'], 'nivel': cl['nivel'], 'mensaje': cl['mensaje'],
            'orden_bu_modelo': rango[k],
            'manana_sugerida': manana, 'manana_motivo': motivo,
            'horas': horas,
            'parte_texto': RI.parte_texto(c['nombre'], cl['nivel'], total_m[k], fecha_cruce, manana, motivo, total_g[k], nd,
                                       fechas[cl['ap_gfs'][0]] if cl['ap_gfs'] else None),
            'audio': None,
        })

    meta = {
        'generado_utc': ahora_utc.strftime('%Y-%m-%dT%H:%M:%SZ'),
        'gfs_corrida_utc': gfs_corrida,
        'modelo': MODELO, 'envio_kaggle': ENVIO_KAGGLE, 'indice': 'cip_85', 'cultivar': 'S',
        'umbral_bu': RI.UMBRAL_BU, 'umbral_atento_bu': RI.UMBRAL_ATENTO_BU, 'nota_umbral_atento': 'umbral 20 propio del equipo',
        'min_dias': RI.MIN_DIAS_ENTRE_APLICACIONES, 'piso': 'gfs_tal_cual', 'periodo': 'pronostico',
        'dia_cip': '13:00 a 12:59 hora de Perú; la fecha de cada día es la de su inicio',
        'n_dias': nd,
        'suavizado_00utc': 'la hora de las 7 p. m. (00 UTC) del modelo es el promedio de las 6 p. m. y las 8 p. m.',
        'lluvia_rotulo': LLUVIA_ROTULO,
        'niveles': RI.NIVELES,
        'avisos': avisos + ([] if nd >= RI.MIN_DIAS_ENTRE_APLICACIONES else [
            'con %d días (menos de %d) el índice suma como máximo 7·%d BU y no puede llegar a %d; los niveles Proteja y Revise no se activan' % (
                nd, RI.MIN_DIAS_ENTRE_APLICACIONES, nd, RI.UMBRAL_BU)]),
    }
    assert tuple(meta) == RI.CLAVES_META, tuple(meta)
    return {
        'version': 1,
        'meta': meta,
        'malla': {'lats': [round(float(x), 4) for x in wrf_lats], 'lons': [round(float(x), 4) for x in wrf_lons]},
        'dias': fechas,
        'mapas': {'modelo': bu_m.astype(int).tolist(), 'gfs': bu_g.astype(int).tolist(),
                  'aplicaciones_modelo': ap_m.tolist(), 'aplicaciones_gfs': ap_g.tolist()},
        'caserios': salida,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description='Rancha al día: GFS de hoy -> modelo -> cip_85 -> rancha.json')
    ap.add_argument('--device', default='auto')
    ap.add_argument('--dias', type=int, default=7)
    ap.add_argument('--salida', default=str(SALIDA))
    ap.add_argument('--models', default=str(MODELOS))
    ap.add_argument('--caserios', default=str(CASERIOS))
    ap.add_argument('--sin-lluvia', action='store_true', help='no pide la lluvia del GFS (queda en null)')
    ap.add_argument('--entrada', help='npz con X y times ya bajados (en vez de descargar); pide --ahora')
    ap.add_argument('--ahora', help='YYYYMMDDHH en UTC; con --entrada fija la hora de la corrida')
    a = ap.parse_args(argv)
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')

    t0 = time.time()
    caserios = json.loads(Path(a.caserios).read_text(encoding='utf-8'))
    if a.entrada:
        if not a.ahora:
            sys.exit('--entrada necesita --ahora YYYYMMDDHH')
        ahora = datetime.strptime(a.ahora, '%Y%m%d%H')
        d = np.load(a.entrada)
        X, times = d['X'], d['times'].astype(str)
        s0 = inicio_ventana(ahora)
        past = int((ahora - s0).total_seconds() // 3600) + CONTEXTO_H
        fh = int((s0 + timedelta(hours=24 * a.dias + CONTEXTO_H) - ahora).total_seconds() // 3600) + 1
    else:
        ahora = datetime.now(timezone.utc).replace(tzinfo=None, minute=0, second=0, microsecond=0)
        s0 = inicio_ventana(ahora)
        X, times, past, fh = bajar_gfs(s0, a.dias, ahora)
    nd = dias_completos(times, s0, a.dias)
    if nd == 0:
        sys.exit('el GFS no trae ni un día completo desde %s UTC (llegó %s..%s)' % (s0.strftime('%Y%m%d%H'), times[0], times[-1]))
    avisos = []
    if nd < a.dias:
        avisos.append('el GFS solo trae %d de %d días completos; se calcula con los que hay' % (nd, a.dias))
    salida = horas_de(s0, 24 * nd)
    print('GFS: %s..%s UTC, %d horas | salida %s..%s (%d días) | %.0f s' % (times[0], times[-1], len(times), salida[0], salida[-1], nd, time.time() - t0), flush=True)

    from amanecer.final import Pronosticador                   # aquí se importa torch
    p = Pronosticador(a.models, device=a.device)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter('always')
        P = p.predecir(X, times, salida=salida)                # valores por defecto: envío 6 + ajuste por hora I00
    for x in w:
        if issubclass(x.category, UserWarning):
            avisos.append('modelo: ' + str(x.message)[:300])
    print('modelo %s en %s | %.0f s' % (P.shape, p.device, time.time() - t0), flush=True)
    P = RI.suavizar(P, salida)

    a_malla = RI.hacer_a_malla(p.gfs_lats, p.gfs_lons, p.wrf_lats, p.wrf_lons)
    pos = {t: i for i, t in enumerate(times)}
    Xs = X[[pos[t] for t in salida]]
    G = a_malla(Xs.transpose(0, 3, 1, 2)).transpose(0, 2, 3, 1)

    lluvia = None
    if not a.sin_lluvia and not a.entrada:
        ll, motivo = bajar_lluvia(caserios, past, fh)
        if ll is None:
            avisos.append('sin la lluvia del GFS (%s): las mañanas se eligen solo con el viento' % motivo)
        else:
            lluvia = np.stack([ll.get(t, np.full(len(caserios), np.nan)) for t in salida])
            if np.isnan(lluvia).all():
                lluvia = None
                avisos.append('la lluvia del GFS llegó vacía')
    elif not a.sin_lluvia:
        avisos.append('sin la lluvia del GFS (modo --entrada)')
    else:
        avisos.append('sin la lluvia del GFS (--sin-lluvia)')

    doc = armar_documento(P, G, salida, caserios, p.wrf_lats, p.wrf_lons, lluvia, ahora, corrida_gfs_utc() if not a.entrada else None, avisos)
    out = Path(a.salida)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('%s | %.2f MB | %d caseríos, %d días | %.0f s' % (out, out.stat().st_size / 1e6, len(doc['caserios']), len(doc['dias']), time.time() - t0))
    for c in doc['caserios']:
        print('  %-13s %-8s %-13s BU modelo %3d | GFS %3d | GFS altura %3d  %s' % (
            c['nombre'], c['nivel'], c['lo_marca'], c['bu_total']['modelo'], c['bu_total']['gfs'], c['bu_total']['gfs_altura'], c['manana_sugerida'] or ''))
    for v in avisos:
        print('  AVISO:', v)
    return doc


if __name__ == '__main__':
    main()
