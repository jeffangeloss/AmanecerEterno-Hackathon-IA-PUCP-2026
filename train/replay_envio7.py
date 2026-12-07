"""Reproduce los CSV de los envíos 5, 6 y 7 desde los *_test.npy de WORK, sin el paquete.

Receta de work/blend_comp.py (MOSG=mos3g_tau45_test.npy MOSL=mos3l_tau45_test.npy, pesos4 de
blend4_skip19_tau45.json, --cnn 20 redes --extra 10 redes), work/empalmar_00utc.py (donante
sub_todo20_00utc.csv) y work/ajustar_hora.py (T -0.4 a las 12 UTC). Confirma la lista de 20 + 10 redes antes
de exportar. Solo lee WORK y DATA; escribe REPO/logs/replay_envio7.json. CPU, ~1 min.

Uso: DATA=.. WORK=.. REPO=.. python -I -u train/replay_envio7.py
"""
import json
import os
import sys
import time
from pathlib import Path

REPO, WORK, DATA = (Path(os.environ[k]).resolve() for k in ('REPO', 'WORK', 'DATA'))
sys.path.insert(0, str(REPO / 'train'))

import numpy as np    # noqa: E402
import pandas as pd   # noqa: E402

import envio7 as E    # noqa: E402

VARS = ['RH', 'T', 'U', 'V']
T0 = time.time()


def log(*a):
    print(f'[{time.time() - T0:5.0f}s]', *a, flush=True)


def comparar(a, b, hh):
    """a, b: dict var -> float64 con 3 decimales. Cuenta valores y filas distintos y el máximo |dif| por variable."""
    res, filas = {}, np.zeros(len(hh), bool)
    for v in VARS:
        d = np.abs(a[v] - b[v])
        dist = d > 1e-9
        filas |= dist
        res[v] = dict(max_abs=float(d.max()), n_distintos=int(dist.sum()), n_mayor_2e3=int((d > 2e-3 + 1e-9).sum()))
    res['filas_distintas'] = int(filas.sum())
    res['filas'] = int(len(hh))
    return res


# ---- componentes, como blend_comp.py
mean = lambda fs: np.mean([np.load(WORK / f'{f}_test.npy') for f in fs], 0)
cnn, extra = mean(E.CNN), mean(E.EXTRA)
mg, ml = np.load(WORK / E.MOSG), np.load(WORK / E.MOSL)
log('componentes', cnn.shape, cnn.dtype, extra.shape, mg.shape, ml.shape)
pes = json.load(open(WORK / E.PESOS))['pesos4']
Wt = np.array([pes[v] for v in VARS], np.float32)
assert np.allclose(Wt.sum(1), 1), Wt
comps = [cnn, mg, ml, extra]
P = sum(Wt[:, j] * comps[j] for j in range(4) if Wt[:, j].any())
Y = np.load(DATA / 'train.npz')['Y']
lo, hi = Y.min((0, 1, 2)), Y.max((0, 1, 2))
del Y
P = np.clip(P, lo, hi)
tte = np.load(DATA / 'test.npz')['times'].astype(str)
ids, ti, r, c, hh = E.ids_submission(DATA / 'sample_submission.csv', tte)
P5 = {v: P[ti, r, c, k].round(3) for k, v in enumerate(VARS)}                     # float32, como blend_comp
v5 = {v: np.round(P5[v].astype(np.float64), 3) for v in VARS}                       # = lo que se lee del CSV

leer = lambda f: pd.read_csv(WORK / f)
res = {'pesos4': Wt.tolist(), 'clip_min': lo.tolist(), 'clip_max': hi.tolist(), 'cnn': E.CNN, 'extra': E.EXTRA}

# ---- envío 5: sub_s19t45.csv
d5 = leer(E.CSV5)
assert (d5['id'].values == ids.values).all()
c5 = {v: np.round(d5[v].values, 3) for v in VARS}
res['envio5_vs_' + E.CSV5] = comparar(v5, c5, hh)
res['envio5_max_abs_sin_redondear'] = {v: float(np.abs(P[ti, r, c, k].astype(np.float64) - d5[v].values).max())
                                       for k, v in enumerate(VARS)}
log(E.CSV5, res['envio5_vs_' + E.CSV5])

# ---- envío 6: filas 00 UTC del donante
md5_don, md5_eda = E.md5(WORK / E.DONANTE_00), E.md5(WORK / E.EDA_00)
res['donante_md5'] = md5_don
res['donante_igual_a_eda'] = md5_don == md5_eda
don = leer(E.DONANTE_00)
assert (don['id'].values == ids.values).all()
m00 = hh == '00'
v6 = {v: v5[v].copy() for v in VARS}
for v in VARS:
    v6[v][m00] = np.round(don[v].values[m00], 3)
d6 = leer(E.CSV6)
assert (d6['id'].values == ids.values).all()
c6 = {v: np.round(d6[v].values, 3) for v in VARS}
res['envio6_vs_' + E.CSV6] = comparar(v6, c6, hh)
res['envio6_filas_00'] = int(m00.sum())
log(E.CSV6, res['envio6_vs_' + E.CSV6])

# ---- envío 7: T - 0.4 a las 12 UTC
m12 = hh == f"{E.CORRECCION_12['hora']:02d}"
v7 = {v: v6[v].copy() for v in VARS}
v7['T'][m12] = np.round(v6['T'][m12] + E.CORRECCION_12['delta'], 3)
d7 = leer(E.CSV7)
assert (d7['id'].values == ids.values).all()
c7 = {v: np.round(d7[v].values, 3) for v in VARS}
res['envio7_vs_' + E.CSV7] = comparar(v7, c7, hh)
res['envio7_filas_12'] = int(m12.sum())
log(E.CSV7, res['envio7_vs_' + E.CSV7])

ok = all(res[k]['filas_distintas'] == 0 for k in res if k.startswith('envio') and isinstance(res[k], dict)
         and 'filas_distintas' in res[k])
res['ok'] = bool(ok and res['donante_igual_a_eda'])
res['segundos'] = round(time.time() - T0, 1)
(REPO / 'logs').mkdir(exist_ok=True)
(REPO / 'logs' / 'replay_envio7.json').write_text(json.dumps(res, indent=1), encoding='utf-8')
log('REPLAY', 'OK' if res['ok'] else 'FALLA', '-> logs/replay_envio7.json')
sys.exit(0 if res['ok'] else 1)
