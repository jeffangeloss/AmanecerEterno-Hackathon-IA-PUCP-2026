"""Verifica amanecer.final (models/final) contra lo que produjo el envío 7, sin reentrenar.

(a) unidades: datos.windows y datos.vecinos contra copias literales de train_v2.windows y
    mos3_train.neighbor_idx (test con 5 % de horas borradas, semilla 0); geometría recalculada = estaticos.npz.
(b) componentes sobre todo test.npz contra mos3*_tau45_test.npy, el promedio de los *_test.npy de las 20 + 10
    U-Net y las filas 00 UTC del CSV donante.
(c) final contra sub_s19t45_00utc_T12.csv (envío 7), sub_s19t45_00utc.csv (6) y sub_s19t45.csv (5), con el
    mismo mapeo y redondeo que blend_comp; por variable y por grupo de hora (00 / 12 / resto), y la cota
    |d score| <= sum_v RMSE_v(paquete - csv) / rmse_clim_v / 4 (rmse_clim de val).
(d) determinismo y contexto en un tramo de 60 h; el orden de las filas no importa.
(e) prueba en vivo con tmp/gfs_cache.npz (Open-Meteo), con una guardia que registra cada archivo que abre el
    paquete y falla si abre train.npz, test.npz, static.npz o sample_submission.csv.
(f) --gpu: solo (b) y (c) en cuda con uno_a_la_vez y lotes de 8 (--bs-gpu), si nvidia-smi muestra >= 2.5 GB libres.

Uso (lab): DATA=.. WORK=.. REPO=.. MODELS=.. python -I -u train/verificar_final.py [--device cpu] [--gpu]
Escribe REPO/logs/verificar_final.json (o verificar_final_gpu.json con --gpu).
"""
import argparse
import builtins
import contextlib
import io
import json
import os
import subprocess
import sys
import time
from pathlib import Path

REPO, WORK, DATA = (Path(os.environ[k]).resolve() for k in ('REPO', 'WORK', 'DATA'))
MODELS = Path(os.environ.get('MODELS', REPO / 'models' / 'final')).resolve()
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / 'train'))

import numpy as np     # noqa: E402
import pandas as pd    # noqa: E402
import torch           # noqa: E402

import envio7 as E     # noqa: E402
from amanecer import geometria, mos3                                       # noqa: E402
from amanecer.datos import VARS, cargar_oficial, climatology, hour, vecinos, windows   # noqa: E402
from amanecer.final import Pronosticador                                    # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--device', default='cpu')
ap.add_argument('--hilos', type=int, default=6)
ap.add_argument('--bs', type=int, default=64)
ap.add_argument('--gpu', action='store_true', help='solo (b) y (c) en cuda, uno_a_la_vez, bs 8')
ap.add_argument('--min-libre-mb', type=int, default=2500)
ap.add_argument('--bs-gpu', type=int, default=8, help='lote en cuda (train_v2.predict usó 128)')
args = ap.parse_args()
torch.set_num_threads(args.hilos)
T0 = time.time()
R = {'models': str(MODELS)}
TOL_UNET_RMSE = dict(RH=0.05, T=0.005, U=0.01, V=0.01)


def log(*a):
    print(f'[{time.time() - T0:6.0f}s]', *a, flush=True)


def guardar():
    (REPO / 'logs').mkdir(exist_ok=True)
    nombre = (f'verificar_final_gpu{"" if args.bs_gpu == 8 else args.bs_gpu}.json') if args.gpu else 'verificar_final.json'
    R['segundos'] = round(time.time() - T0, 1)
    (REPO / 'logs' / nombre).write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float), encoding='utf-8')


# ----------------------------------------------------------------------------- guardia de archivos
PROHIBIDOS = ('train.npz', 'test.npz', 'static.npz', 'sample_submission')


@contextlib.contextmanager
def guardia(registro):
    """Registra cada archivo que se abre y falla si es de la data de la competencia."""
    o_b, o_io = builtins.open, io.open

    def abrir(f, *a, **k):
        s = str(f)
        registro.append(s)
        if any(p in s for p in PROHIBIDOS) or (isinstance(f, (str, os.PathLike)) and str(DATA) in str(Path(s).resolve())):
            raise RuntimeError(f'el paquete intentó abrir {s}')
        return o_io(f, *a, **k)
    builtins.open = io.open = abrir
    try:
        yield
    finally:
        builtins.open, io.open = o_b, o_io


# ----------------------------------------------------------------------------- copias literales (referencia)
def windows_v2(X, t):
    """train_v2.windows con --ctx 3 y sin --init (copia literal)."""
    OFFS = [-2, -1, 0]
    ts = pd.to_datetime(t, format='%Y%m%d%H')
    pos = {k: i for i, k in enumerate(ts)}
    out = np.empty((len(X), len(OFFS) + int(False)) + X.shape[1:], np.float32)
    for i, k in enumerate(ts):
        for j, o in enumerate(OFFS):
            idx = pos.get(k + pd.Timedelta(hours=o), None)
            out[i, j] = X[idx] if idx is not None else X[i]     # relleno: la hora actual
    return out


def neighbor_idx(t, offs):
    """mos3_train.neighbor_idx (copia literal)."""
    ts = pd.to_datetime(t, format='%Y%m%d%H'); pos = {k: i for i, k in enumerate(ts)}
    out = np.empty((len(t), len(offs)), int)
    for i, k in enumerate(ts):
        for j, o in enumerate(offs):
            step = 1 if o < 0 else -1; oo = o
            while oo != 0 and pos.get(k + pd.Timedelta(hours=int(oo))) is None: oo += step
            out[i, j] = pos[k + pd.Timedelta(hours=int(oo))]
    return out


def metricas(a, b):
    d = (np.asarray(a, np.float64) - np.asarray(b, np.float64)).reshape(-1, 4)
    return {v: dict(max_abs=float(np.abs(d[:, k]).max()), rmse=float(np.sqrt((d[:, k] ** 2).mean())))
            for k, v in enumerate(VARS)}


# ----------------------------------------------------------------------------- datos (solo para comparar)
D = cargar_oficial(DATA)
Xtr, Ytr, ttr, Xte, tte, st = D['Xtr'], D['Ytr'], D['ttr'], D['Xte'], D['tte'], D['static']
hte = hour(tte)
ids, ti, rr, cc, hh = E.ids_submission(DATA / 'sample_submission.csv', tte)
val = ttr >= E.VAL0
clim_ref = climatology(Ytr[~val], ttr[~val])
hv = hour(ttr[val]); M3 = hv % 3 == 0
rmse_clim = np.sqrt(((clim_ref[hv][M3] - Ytr[val][M3]) ** 2).mean((0, 1, 2)))
R['rmse_clim_val'] = dict(zip(VARS, rmse_clim.astype(float).tolist()))
cfg = json.loads((MODELS / 'config.json').read_text(encoding='utf-8'))
nombres = {g: [m['archivo'][:-3] for m in cfg['unet'][g]] for g in ('cnn', 'extra')}
R['redes'] = nombres
assert nombres['cnn'] == E.CNN and nombres['extra'] == E.EXTRA


def ref_unet(g):
    return np.mean([np.load(WORK / f'{n}_test.npy') for n in nombres[g]], 0)


def comparar_csv(P, csv):
    """P (792,70,35,4) del paquete contra un CSV de envío, como blend_comp (mapeo de filas y round(3))."""
    df = pd.read_csv(WORK / csv)
    assert (df['id'].values == ids.values).all()
    grupos = {'00': hh == '00', '12': hh == '12', 'resto': (hh != '00') & (hh != '12'), 'todo': np.ones(len(hh), bool)}
    out, filas, filas2 = {}, np.zeros(len(hh), bool), np.zeros(len(hh), bool)
    rmse_all = np.zeros(4)
    for k, v in enumerate(VARS):
        q = np.round(P[ti, rr, cc, k].round(3).astype(np.float64), 3)
        d = np.abs(q - np.round(df[v].values, 3))
        filas |= d > 1e-4
        filas2 |= d > 2e-3 + 1e-9
        rmse_all[k] = np.sqrt((d ** 2).mean())
        out[v] = {g: dict(max_abs=float(d[m].max()), rmse=float(np.sqrt((d[m] ** 2).mean())),
                          pct_le_1e4=float(100 * (d[m] <= 1e-4).mean()), n_distintos=int((d[m] > 1e-4).sum()),
                          n_mayor_2e3=int((d[m] > 2e-3 + 1e-9).sum()))
                  for g, m in grupos.items()}
    out['filas'] = int(len(hh))
    out['filas_distintas'] = int(filas.sum())
    out['filas_con_dif_mayor_2e3'] = int(filas2.sum())
    out['cota_dscore'] = float((rmse_all / rmse_clim).mean())
    return out


def seccion_b_c(p, etiqueta, bs, registro):
    """Componentes y CSV finales; devuelve el dict de resultados y los componentes."""
    res = {}
    t = time.time()
    with guardia(registro):
        comp = p.componentes(Xte, tte, bs=bs)
    res['segundos_componentes'] = round(time.time() - t, 1)
    log(etiqueta, 'componentes en', res['segundos_componentes'], 's')
    ok = True
    for nombre, f in (('mos_global', E.MOSG), ('mos_local', E.MOSL)):
        m = metricas(comp[nombre], np.load(WORK / f))
        bien = max(x['max_abs'] for x in m.values()) <= 1e-3
        ok &= bien
        res[nombre] = dict(vs=f, ok=bool(bien), **m)
        log(etiqueta, nombre, 'OK' if bien else 'FALLA', {v: round(x['max_abs'], 6) for v, x in m.items()})
    refs = {}
    for g in ('cnn', 'extra'):
        refs[g] = ref_unet(g)
        m = metricas(comp[g], refs[g])
        bien = all(m[v]['rmse'] <= TOL_UNET_RMSE[v] and m[v]['max_abs'] <= 10 * TOL_UNET_RMSE[v] for v in VARS)
        ok &= bien
        res[g] = dict(vs=f'promedio de {len(nombres[g])} *_test.npy', ok=bool(bien), tol_rmse=TOL_UNET_RMSE, **m)
        log(etiqueta, g, 'OK' if bien else 'FALLA',
            {v: (round(x['rmse'], 5), round(x['max_abs'], 5)) for v, x in m.items()})
    # especialista contra el CSV donante (filas 00 UTC)
    don = pd.read_csv(WORK / E.DONANTE_00)
    assert (don['id'].values == ids.values).all()
    m0 = hh == '00'
    d00 = {}
    for k, v in enumerate(VARS):
        q = comp['especialista00'][ti[m0], rr[m0], cc[m0], k].round(3).astype(np.float64)
        d00[v] = float(np.abs(q - don[v].values[m0]).max())
    bien = max(d00.values()) <= 2e-3
    ok &= bien
    res['especialista00'] = dict(vs=E.DONANTE_00, filas=int(m0.sum()), ok=bool(bien), max_abs=d00)
    log(etiqueta, 'especialista00', 'OK' if bien else 'FALLA', d00)
    # finales
    with guardia(registro):
        P7 = p.combinar(comp, correccion_12utc=True)
        P6 = p.combinar(comp, correccion_12utc=False)
        P5 = p.combinar(comp, especialista_00utc=False, correccion_12utc=False)
    for nombre, P, csv in (('envio7', P7, E.CSV7), ('envio6', P6, E.CSV6), ('envio5', P5, E.CSV5)):
        res[nombre] = dict(vs=csv, **comparar_csv(P, csv))
        log(etiqueta, nombre, csv, 'filas distintas', res[nombre]['filas_distintas'], 'con |d|>0.002',
            res[nombre]['filas_con_dif_mayor_2e3'], 'max', {v: res[nombre][v]['todo']['max_abs'] for v in VARS},
            'cota dscore', round(res[nombre]['cota_dscore'], 6))
    # diagnóstico: mismo blend con las U-Net de referencia (CUDA) y el resto del paquete
    hib = dict(comp, cnn=refs['cnn'], extra=refs['extra'])
    for nombre, kw, csv in (('hibrido_envio7', dict(correccion_12utc=True), E.CSV7),
                            ('hibrido_envio6', dict(correccion_12utc=False), E.CSV6)):
        res[nombre] = dict(vs=csv, nota='U-Net = promedio de los *_test.npy; MOS, especialista y blend del paquete',
                           **comparar_csv(p.combinar(hib, **kw), csv))
        log(etiqueta, nombre, 'filas distintas', res[nombre]['filas_distintas'], 'max',
            {v: res[nombre][v]['todo']['max_abs'] for v in VARS})
    res['ok_componentes'] = bool(ok)
    return res, comp, P7


# ============================================================================= (f) GPU
if args.gpu:
    try:
        libre = int(subprocess.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'],
                                   capture_output=True, text=True, timeout=30).stdout.split()[0])
    except Exception as ex:  # noqa: BLE001
        libre = -1
        R['gpu_error'] = repr(ex)
    R['gpu_libre_mb'] = libre
    if libre < args.min_libre_mb or not torch.cuda.is_available():
        R['gpu'] = f'omitida: {libre} MB libres (< {args.min_libre_mb}) o sin cuda'
        log(R['gpu'])
        guardar()
        sys.exit(0)
    R['tf32_cudnn'] = bool(torch.backends.cudnn.allow_tf32)
    abiertos = []
    with guardia(abiertos):
        p = Pronosticador(MODELS, device='cuda', uno_a_la_vez=True)
    R['bs_gpu'] = args.bs_gpu
    R['gpu'], _, _ = seccion_b_c(p, '[gpu]', args.bs_gpu, abiertos)
    R['archivos_abiertos_por_el_paquete'] = sorted(set(abiertos))
    guardar()
    log('GPU listo', args.bs_gpu)
    sys.exit(0)

# ============================================================================= (a) unidades
rng = np.random.default_rng(0)
keep = rng.random(len(tte)) >= 0.05
Xa, ta = Xte[keep], tte[keep]
ua = {}
ua['windows_test_borrado'] = bool(np.array_equal(windows(Xa, ta), windows_v2(Xa, ta)))
ua['windows_test'] = bool(np.array_equal(windows(Xte, tte), windows_v2(Xte, tte)))
ua['vecinos_test_borrado'] = bool(np.array_equal(vecinos(ta, mos3.OFFS), neighbor_idx(ta, list(mos3.OFFS))))
ua['vecinos_test'] = bool(np.array_equal(vecinos(tte, mos3.OFFS), neighbor_idx(tte, list(mos3.OFFS))))
ua['vecinos_train'] = bool(np.array_equal(vecinos(ttr, mos3.OFFS), neighbor_idx(ttr, list(mos3.OFFS))))
ua['horas_borradas'] = int((~keep).sum())
with np.load(MODELS / 'estaticos.npz') as e:
    i0, j0, flip = geometria.celdas_especialista(st)
    ca, cb = geometria.celdas_mos_local(st)
    ua['geometria'] = {
        'grid': bool(np.array_equal(e['grid'], geometria.grid_wrf(st))),
        'est': bool(np.array_equal(e['est'], geometria.canales_estaticos(st, True))),
        'est5': bool(np.array_equal(e['est'][:5], geometria.canales_estaticos(st, False))),
        'ca_cb': bool(np.array_equal(e['ca'], ca) and np.array_equal(e['cb'], cb)),
        'esp': bool(np.array_equal(e['esp_i0'], i0) and np.array_equal(e['esp_j0'], j0) and bool(e['flip']) == flip),
        'latlon': bool(all(np.array_equal(e[k], st[k]) for k in ('gfs_lats', 'gfs_lons', 'wrf_lats', 'wrf_lons'))),
    }
ua['ok'] = bool(all(v for k, v in ua.items() if isinstance(v, bool)) and all(ua['geometria'].values()))
R['a_unidades'] = ua
log('(a)', 'OK' if ua['ok'] else 'FALLA', ua)
guardar()

# ============================================================================= (b) + (c)
abiertos = []
with guardia(abiertos):
    t = time.time()
    p = Pronosticador(MODELS, device=args.device, hilos=args.hilos)
    R['segundos_carga'] = round(time.time() - t, 1)
    log('Pronosticador cargado en', R['segundos_carga'], 's en', p.device)
R['bc'], comp, P7 = seccion_b_c(p, '[cpu]', args.bs, abiertos)
guardar()

# ============================================================================= (d) determinismo y contexto
TT = pd.to_datetime(tte, format='%Y%m%d%H')
H = pd.Timedelta(hours=1)
cuenta = [int(((TT >= a) & (TT <= a + 59 * H)).sum()) for a in TT]
a0 = TT[int(np.argmax(cuenta))]
sel = np.nonzero((TT >= a0) & (TT <= a0 + 59 * H))[0]
Xs, ts = Xte[sel], tte[sel]
with guardia(abiertos):
    t = time.time()
    Pa, ca_ = p.predecir(Xs, ts, bs=args.bs, devolver_componentes=True)
    seg_tramo = time.time() - t
    Pb = p.predecir(Xs, ts, bs=args.bs)
    perm = np.random.default_rng(1).permutation(len(sel))
    Pc = p.predecir(Xs[perm], ts[perm], salida=ts, bs=args.bs)
inter = np.asarray((TT[sel] >= a0 + 6 * H) & (TT[sel] <= a0 + 53 * H))
dd = {'tramo': [str(ts[0]), str(ts[-1])], 'horas': int(len(sel)), 'horas_interiores': int(inter.sum()),
      'segundos_tramo': round(seg_tramo, 1),
      'repetible': bool(np.array_equal(Pa, Pb)),
      'orden_no_importa_max_abs': float(np.abs(Pa - Pc).max()),
      'interior_vs_corrida_completa_max_abs': float(np.abs(Pa[inter] - P7[sel][inter]).max()),
      'interior_componentes_max_abs': {c: float(np.nanmax(np.abs(ca_[c][inter] - comp[c][sel][inter])))
                                       for c in ('cnn', 'mos_global', 'mos_local', 'extra')},
      'borde_vs_corrida_completa_max_abs': float(np.abs(Pa[~inter] - P7[sel][~inter]).max())}
dd['ok'] = bool(dd['repetible'] and dd['orden_no_importa_max_abs'] <= 1e-4 and dd['interior_vs_corrida_completa_max_abs'] <= 1e-4)
R['d_determinismo'] = dd
log('(d)', 'OK' if dd['ok'] else 'FALLA', dd)
guardar()

# ============================================================================= (e) en vivo (Open-Meteo)
cache = REPO / 'tmp' / 'gfs_cache.npz'
if cache.exists():
    with np.load(cache) as g:
        Xg, tg = g['X'], g['times'].astype(str)
    with guardia(abiertos):
        t = time.time()
        Pg = p.predecir(Xg, tg, bs=args.bs)
        seg = time.time() - t
        Pg2 = p.predecir(Xg, tg, salida=tg[2:], bs=args.bs)
    hg = hour(tg)
    ee = {'horas': int(len(tg)), 'desde': str(tg[0]), 'hasta': str(tg[-1]), 'forma': list(Pg.shape),
          'finito': bool(np.isfinite(Pg).all()), 'segundos_cpu': round(seg, 1),
          'segundos_por_hora': round(seg / max(len(tg), 1), 3),
          'horas_00utc': int((hg == 0).sum()), 'horas_12utc': int((hg == 12).sum()),
          'rango_X': {v: [float(Xg[..., k].min()), float(Xg[..., k].max())] for k, v in enumerate(VARS)},
          'rango_salida': {v: [float(Pg[..., k].min()), float(Pg[..., k].max())] for k, v in enumerate(VARS)},
          'salida_subconjunto_max_abs': float(np.abs(Pg2 - Pg[2:]).max())}
    rh_ok = Pg[..., 0].min() >= -1e-6 and Pg[..., 0].max() <= 100 + 1e-6
    t_ok = 200 < Pg[..., 1].min() and Pg[..., 1].max() < 330
    ee['ok'] = bool(ee['finito'] and list(Pg.shape) == [len(tg), 70, 35, 4] and rh_ok and t_ok
                    and ee['salida_subconjunto_max_abs'] <= 1e-4)
else:
    ee = {'ok': None, 'nota': f'no existe {cache}'}
R['e_en_vivo'] = ee
log('(e)', ee)

# ============================================================================= (d) del encargo: el paquete no abre la data
vistos = sorted(set(abiertos))
R['archivos_abiertos_por_el_paquete'] = vistos
R['no_abre_data_competencia'] = bool(not any(any(p_ in s for p_ in PROHIBIDOS) for s in vistos))
R['ok'] = bool(ua['ok'] and R['bc']['ok_componentes'] and dd['ok'] and ee.get('ok') is not False
               and R['no_abre_data_competencia'])
guardar()
log('VERIFICACION', 'OK' if R['ok'] else 'CON FALLAS', '-> logs/verificar_final.json')
