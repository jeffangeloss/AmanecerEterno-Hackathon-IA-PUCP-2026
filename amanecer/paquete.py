"""Arma un paquete con el formato de models/final/ (el que lee amanecer.final.Pronosticador) a partir de las
U-Net entrenadas por amanecer.entrenar y de la data oficial.

    exportar_paquete(out, D, mask, jobs, unet_dir, i00)   estadísticas de las U-Net, MOS global y local (tau 45),
                                                          especialista de las 00 UTC, blend y config.json
    coeficientes_i00(Yv, E6, hv)                          c(h) de la corrección I00 desde los residuos en val
    score_oficial(Y, P, t, ref)                           score de Kaggle de P frente a Y (horas 00, 03, ..., 21)

`mask` marca las filas de ajuste: ~val (t < 2024061600) para la etapa de validación y todas para la final. La
aritmética del MOS y del especialista es la de work/mos3_train.py y work/eda/eda_tiempo_e_sub00.py (amanecer.mos3 y
amanecer.especialista00); el atajo y las estadísticas, la de work/train_v2.py (amanecer.entrenar).
"""
import hashlib
import json
import shutil
import time
from pathlib import Path

import numpy as np
import pandas as pd

from . import especialista00 as esp
from . import geometria, mos3, receta
from .datos import VARS, climatology, hour, vecinos
from .entrenar import estadisticas_unet


def _md5(ruta, bloque=1 << 22):
    h = hashlib.md5()
    with open(ruta, 'rb') as f:
        for b in iter(lambda: f.read(bloque), b''):
            h.update(b)
    return h.hexdigest()


def ajustar_mos(X, Y, t, mask, static, tau=receta.TAU, log=print):
    """MOS global (k=384) y local por píxel con recencia tau, como work/mos3_train.py.

    El PCA y la estandarización salen de X[mask]; el ajuste usa las filas de `mask` sin el día duplicado 2024-03-11,
    con pesos exp(-edad/tau) medidos desde la última hora de `mask`. El contexto (t-6..t+6) se busca en toda la serie.
    Devuelve dict con mu, sd, V, Wg (3481, 9800) float32, Wl (2450, 169, 4) float64, ca, cb, clim y n_ajuste.
    """
    K = receta.K_MOS
    h = hour(t)
    ok = np.array([k[:8] != receta.DIA_EXCLUIDO for k in t])
    fit = np.where(mask & ok)[0]
    TT = pd.to_datetime(t, format='%Y%m%d%H')
    w = mos3.recency_w(TT[fit], TT[mask].max(), tau)
    clim = climatology(Y[mask], t[mask])
    mu, sd, V, _ = mos3.pca_fit(X[mask], K)
    Z = mos3.estandarizar(X, mu, sd) @ V
    IDX = vecinos(t, mos3.OFFS)
    Yan = Y[fit] - clim[h[fit]]
    Wg = mos3.ajustar_global(Z, IDX[fit], h[fit], Yan, w, receta.ALPHA_GLOBAL, K)
    del Z
    log(f'MOS global ajustado {Wg.shape} con {len(fit)} filas')
    ca, cb = geometria.celdas_mos_local(static)
    Xs = mos3.estandarizar(X, mu, sd).reshape(X.shape)
    A_L = np.array([receta.ALPHA_LOCAL[v] for v in VARS], float)
    Wl = mos3.ajustar_local(Xs, IDX[fit], h[fit], Yan, w, A_L, ca, cb)
    log(f'MOS local ajustado {Wl.shape}')
    return dict(mu=mu, sd=sd, V=V, Wg=Wg, Wl=Wl, ca=ca, cb=cb, clim=clim, n_ajuste=int(len(fit)))


def ajustar_especialista(X, Y, t, mask, static):
    """Especialista de las 00 UTC con los días de `mask` a las 00 UTC, sin 2024-03-11 (eda_tiempo_e_sub00.py)."""
    h = hour(t)
    dia = np.array([k[:8] for k in t])
    r = np.array([i for i in np.nonzero(mask)[0] if h[i] == 0 and dia[i] != receta.DIA_EXCLUIDO])
    i0, j0, flip = geometria.celdas_especialista(static)
    par = esp.ajustar(X[r], Y[r].astype(np.float32), i0, j0, flip, receta.LAM00)
    return par, len(r)


def exportar_paquete(out, D, mask, jobs, unet_dir, i00=None, pesos4=None, device='cpu', etiqueta='', log=print):
    """Escribe en `out` un paquete listo para amanecer.final.Pronosticador(out).

    jobs: lista de receta.Job ya entrenados (sus .pt están en unet_dir); i00: bloque de receta.config_i00 o None.
    """
    t0 = time.time()
    out, unet_dir = Path(out), Path(unet_dir)
    (out / 'unet').mkdir(parents=True, exist_ok=True)
    X, Y, t, st = D['Xtr'], D['Ytr'], D['ttr'], D['static']
    mask = np.asarray(mask, bool)
    pesos4 = pesos4 or receta.PESOS4
    grid = geometria.grid_wrf(st)
    est = geometria.canales_estaticos(st, True)
    s = estadisticas_unet(X, Y, t, mask, grid, skip=True, device=device)
    log(f'estadisticas de las U-Net listas ({time.time() - t0:.0f}s)')
    m = ajustar_mos(X, Y, t, mask, st, log=log)
    par, n00 = ajustar_especialista(X, Y, t, mask, st)
    i0, j0, flip = geometria.celdas_especialista(st)
    lo, hi = Y[mask].min((0, 1, 2)), Y[mask].max((0, 1, 2))
    log(f'MOS y especialista listos ({time.time() - t0:.0f}s)')

    f32 = lambda a: np.asarray(a, np.float32)
    np.savez(out / 'unet_stats.npz', mu_x=f32(s['mu_x']), sd_x=f32(s['sd_x']), clim=f32(s['clim']),
             anom_sd=f32(s['anom_sd']), anom_sd_skip=f32(s['anom_sd_skip']), gfs_clim=f32(s['gfs_clim']),
             slope=f32(s['slope']))
    np.savez(out / 'estaticos.npz', grid=f32(grid), est=f32(est), gfs_lats=f32(st['gfs_lats']), gfs_lons=f32(st['gfs_lons']),
             wrf_lats=f32(st['wrf_lats']), wrf_lons=f32(st['wrf_lons']), ca=m['ca'].astype(np.int32),
             cb=m['cb'].astype(np.int32), esp_i0=i0.astype(np.int32), esp_j0=j0.astype(np.int32), flip=np.bool_(flip))
    np.savez(out / 'mos_global_pca.npz', mu=f32(m['mu']), sd=f32(m['sd']), V=f32(m['V']))
    Wg = m['Wg']
    cortes = [(0, 1152), (1152, 2304), (2304, Wg.shape[0])]
    archivos_W = []
    for q, (a, b) in enumerate(cortes):
        np.save(out / f'mos_global_W{q}.npy', np.ascontiguousarray(Wg[a:b]))
        archivos_W.append(f'mos_global_W{q}.npy')
    np.savez(out / 'mos_local.npz', W=m['Wl'].astype(np.float64), mu=f32(m['mu']), sd=f32(m['sd']))
    np.savez(out / 'especialista00.npz', mu=par['mu'], sd=par['sd'], W=par['W'], Tm=par['Tm'])

    redes = {'cnn': [], 'extra': []}
    for j in jobs:
        if (unet_dir / f'{j.nombre}.pt').resolve() != (out / 'unet' / f'{j.nombre}.pt').resolve():   # unet_dir puede ser out/unet
            shutil.copyfile(unet_dir / f'{j.nombre}.pt', out / 'unet' / f'{j.nombre}.pt')
        redes[j.grupo].append(dict(archivo=f'{j.nombre}.pt', terreno=bool(j.terreno), atajo=bool(j.skip)))
    fl = lambda a: [float(np.float32(x)) for x in np.asarray(a).ravel()]
    t_end = pd.to_datetime(t[mask], format='%Y%m%d%H').max()
    config = {
        'modelo': 'AmanecerEterno, envio final de Kaggle (hackathon-ia-pucp-2026)' + (f' | {etiqueta}' if etiqueta else ''),
        'vars': VARS, 'unidades': ['%', 'K', 'm/s', 'm/s'],
        'convenciones': 'X GFS (n,17,13,4) fila 0 = norte; salida WRF (n,70,35,4) fila 0 = sur; times YYYYMMDDHH UTC',
        'unet': dict(ctx=3, lags=[2, 1, 0], w=64, cnn=redes['cnn'], extra=redes['extra'],
                     salida='clim[h] + atajo + red(x, h) * anom_sd (atajo y anom_sd_skip solo en extra)'),
        'mos_global': dict(k=receta.K_MOS, alpha=receta.ALPHA_GLOBAL, tau_dias=receta.TAU, offs=list(mos3.OFFS),
                           archivos_W=archivos_W, filas_W=[list(c) for c in cortes], excluye_dia=receta.DIA_EXCLUIDO,
                           t_end=str(t_end), n_ajuste=m['n_ajuste']),
        'mos_local': dict(alpha={v: float(receta.ALPHA_LOCAL[v]) for v in VARS}, tau_dias=receta.TAU,
                          offs=list(mos3.OFFS), chunk=70, n_ajuste=m['n_ajuste']),
        'especialista_00utc': dict(hora=0, lam=receta.LAM00, n_dias=n00, clip_rh=[0.0, 100.0],
                                   excluye_dia=receta.DIA_EXCLUIDO),
        'blend': dict(orden=list(receta.ORDEN), pesos4={v: [float(x) for x in pesos4[v]] for v in VARS},
                      clip_min=fl(lo), clip_max=fl(hi)),
        'correccion_i00': i00,
    }
    (out / 'config.json').write_text(json.dumps(config, indent=1, ensure_ascii=False), encoding='utf-8')
    archivos = {f.relative_to(out).as_posix(): dict(bytes=f.stat().st_size, md5=_md5(f))
                for f in sorted(out.rglob('*')) if f.is_file() and f.name not in ('manifest.json', 'README.md')}
    (out / 'manifest.json').write_text(json.dumps(dict(
        generado=time.strftime('%Y-%m-%d %H:%M:%S'), script='amanecer/paquete.py', etiqueta=etiqueta,
        n_filas_ajuste=int(mask.sum()), n_fit_mos=m['n_ajuste'], n_dias_00=n00, t_end=str(t_end), archivos=archivos,
        total_bytes=int(sum(a['bytes'] for a in archivos.values())), segundos=round(time.time() - t0, 1)),
        indent=1, ensure_ascii=False), encoding='utf-8')
    log(f'paquete en {out}: {len(archivos)} archivos, {sum(a["bytes"] for a in archivos.values()) / 1e6:.0f} MB '
        f'({time.time() - t0:.0f}s)')
    return config


def coeficientes_i00(Yv, E6, hv, horas=receta.HORAS_I00, factor=receta.FACTOR_I00, origen=''):
    """Bloque 'correccion_i00': b_T(h) = media de dominio y días de (Yv - E6)[T] a la hora UTC h; c(h) = factor * b_T(h).

    Yv, E6: (n,70,35,4) en val (E6 = blend con especialista de las 00 UTC, sin corrección); hv: hora UTC de cada fila.
    """
    assert Yv[..., 1].mean() > 200, 'T no esta en K'
    res = Yv[..., 1].astype(np.float64) - E6[..., 1].astype(np.float64)
    b = {h: float(res[hv == h].mean()) for h in horas}
    return receta.config_i00({h: factor * v for h, v in b.items()}, b, factor, origen)


def score_oficial(Y, P, t, ref, lo=None, hi=None):
    """Score de Kaggle sobre las horas 00, 03, ..., 21: 1 - promedio sobre variables de RMSE(P) / RMSE(ref).

    Y, P, ref: (n,70,35,4); t: marcas de las filas; P se recorta a [lo, hi] si se dan.
    """
    m3 = hour(t) % 3 == 0
    Pm = P[m3] if lo is None else np.clip(P[m3], lo, hi)
    r = np.sqrt(((Pm - Y[m3]) ** 2).mean((0, 1, 2)))
    rc = np.sqrt(((ref[m3] - Y[m3]) ** 2).mean((0, 1, 2)))
    return float(1 - (r / rc).mean()), dict(zip(VARS, (r / rc).round(4).tolist()))
