"""Exporta a models/final/ todo lo que amanecer.final necesita para reproducir el envío 7 sin la data de Kaggle.

Recalcula, con la aritmética literal de los guiones de WORK, las estadísticas de las U-Net (train_v2.py con
--full: mu_x, sd_x, clim, anom_sd y, del atajo, gfs_clim, slope y anom_sd_skip), los canales estáticos, el
MOS global y el local (mos3_train.py --tau 45, ajuste de test) y el especialista de las 00 UTC
(eda_tiempo_e_sub00.py), y copia byte a byte los 30 .pt. Cada pieza se comprueba contra lo que produjo el
envío (logs de entrenamiento, mos3*_tau45_test.npy y el CSV donante de las 00 UTC). No guarda X, Y ni
series temporales.

Uso (lab): DATA=.. WORK=.. REPO=.. python -I -u train/exportar_final.py [--out REPO/models/final] [--hilos 6] [--interp cuda]
Lee solo WORK y DATA; escribe solo en --out. Todo en CPU salvo, con --interp cuda, la interpolación del GFS que
alimenta gfs_clim y slope (así se calculó en train_v2; necesita >= 2.5 GB libres en la GPU).
"""
import argparse
import json
import os
import platform
import shutil
import sys
import time
from pathlib import Path

REPO, WORK, DATA = (Path(os.environ[k]).resolve() for k in ('REPO', 'WORK', 'DATA'))
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / 'train'))

import numpy as np     # noqa: E402
import pandas as pd    # noqa: E402
import torch           # noqa: E402

import envio7 as E     # noqa: E402
from amanecer import especialista00 as esp     # noqa: E402
from amanecer import geometria, mos3           # noqa: E402
from amanecer.datos import VARS, cargar_oficial, climatology, hour, vecinos   # noqa: E402
from amanecer.unet import UNet, gfs_interp     # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--out', default=str(REPO / 'models' / 'final'))
ap.add_argument('--hilos', type=int, default=6)
ap.add_argument('--interp', default='cpu', choices=['cpu', 'cuda'],
                help='dispositivo de gfs_interp para gfs_clim/slope (train_v2 usó cuda); el resto va en CPU')
args = ap.parse_args()
OUT = Path(args.out).resolve()
for prohibida in (WORK, DATA):
    if OUT == prohibida or prohibida in OUT.parents:
        sys.exit(f'--out no puede estar dentro de {prohibida}')
torch.set_num_threads(args.hilos)
(OUT / 'unet').mkdir(parents=True, exist_ok=True)
T0 = time.time()
chequeos = {}


def log(*a):
    print(f'[{time.time() - T0:6.0f}s]', *a, flush=True)


def chequear(nombre, valor, ok, detalle=None):
    chequeos[nombre] = dict(valor=valor, ok=bool(ok), **({'detalle': detalle} if detalle else {}))
    log(('OK   ' if ok else 'FALLA'), nombre, valor)
    if not ok:
        raise SystemExit(f'chequeo fallido: {nombre} = {valor}')


# ======================================================================= datos
D = cargar_oficial(DATA)
Xtr, Ytr, ttr, Xte, tte, st = D['Xtr'], D['Ytr'], D['ttr'], D['Xte'], D['tte'], D['static']
htr, hte = hour(ttr), hour(tte)
log('datos', Xtr.shape, Ytr.shape, Xte.shape, Xtr.dtype, Ytr.dtype)

# ======================================================================= 1) U-Net: estadísticas (train_v2 L81-83, --full)
trn = np.ones(len(ttr), bool)
mu_x = Xtr[trn].mean((0, 1, 2)); sd_x = Xtr[trn].std((0, 1, 2))
clim = climatology(Ytr[trn], ttr[trn])
anom_sd = (Ytr[trn] - clim[hour(ttr[trn])]).std((0, 1, 2))
clim_full = climatology(Ytr, ttr)                                   # mos3_train L27
chequear('clim_unet_igual_clim_mos3', True, np.array_equal(clim, clim_full))

# ======================================================================= 2) geometría (train_v2 L92-137, mos3 L104-111, eda L20-29)
grid = geometria.grid_wrf(st)
est5 = geometria.canales_estaticos(st, False)
est = geometria.canales_estaticos(st, True)
chequear('est20_primeros5_igual_base', True, np.array_equal(est[:5], est5))
ca, cb = geometria.celdas_mos_local(st)
i0, j0, flip = geometria.celdas_especialista(st)
log('geometria', grid.shape, est.shape, ca.shape, i0.shape, 'flip', flip)

# ======================================================================= 3) atajo GFS (train_v2 L140-155)
if args.interp == 'cuda':
    assert torch.cuda.is_available()
    libre_mb = torch.cuda.mem_get_info()[0] / 2 ** 20
    assert libre_mb >= 2500, f'GPU con {libre_mb:.0f} MB libres'
Btr = gfs_interp(Xtr, grid, args.interp)
if args.interp == 'cuda':                                           # cuánto cambia frente a la interpolación en CPU
    Bcpu = gfs_interp(Xtr, grid, 'cpu')
    chequeos['gfs_interp_cuda_vs_cpu_max_abs'] = dict(valor=float(np.abs(Btr - Bcpu).max()), ok=True)
    log('gfs_interp cuda vs cpu max |dif|', chequeos['gfs_interp_cuda_vs_cpu_max_abs']['valor'])
    Bclim_c = climatology(Bcpu[trn], ttr[trn])
    GA_c = Bcpu - Bclim_c[hour(ttr)]
    ya_c = Ytr[trn] - clim[hour(ttr[trn])]
    slope_c = np.clip((ya_c * GA_c[trn]).sum(0) / ((GA_c[trn] ** 2).sum(0) + 1e-6), 0.0, 1.5)
    del Bcpu, GA_c, ya_c
Bclim = climatology(Btr[trn], ttr[trn])
GAtr = Btr - Bclim[hour(ttr)]
ya = Ytr[trn] - clim[hour(ttr[trn])]
slope = np.clip((ya * GAtr[trn]).sum(0) / ((GAtr[trn] ** 2).sum(0) + 1e-6), 0.0, 1.5)
SKtr = (slope * GAtr).astype(np.float32)
anom_sd_skip = (ya - SKtr[trn]).std((0, 1, 2))
sm = slope.mean((0, 1))
chequear('atajo_pendiente_media_vs_log', dict(zip(VARS, np.round(sm.astype(float), 5).tolist())),
         np.abs(sm - np.array(E.LOG_SKIP['slope'])).max() <= 2e-3, f"log {E.LOG_SKIP['slope']}")
chequear('atajo_sd_residual_vs_log', dict(zip(VARS, np.round(anom_sd_skip.astype(float), 5).tolist())),
         np.abs(anom_sd_skip - np.array(E.LOG_SKIP['sd'])).max() <= 2e-3, f"log {E.LOG_SKIP['sd']}")
if args.interp == 'cuda':
    chequeos['slope_cuda_vs_cpu_max_abs'] = dict(valor=float(np.abs(slope - slope_c).max()), ok=True)
    chequeos['gfs_clim_cuda_vs_cpu_max_abs'] = dict(valor=float(np.abs(Bclim - Bclim_c).max()), ok=True)
    log('slope cuda vs cpu', chequeos['slope_cuda_vs_cpu_max_abs']['valor'], 'gfs_clim', chequeos['gfs_clim_cuda_vs_cpu_max_abs']['valor'])
del Btr, GAtr, ya, SKtr

# ======================================================================= 4) MOS global (mos3_train L26-40, L66-70, L95-98)
cfg3 = json.load(open(WORK / E.BLEND3))
K, A_G = int(cfg3['global_cfg']['k']), float(cfg3['global_cfg']['alpha'])
A_L = np.array([cfg3['alpha_local'][v] for v in VARS], float)
chequear('blend3_k_alphas', dict(k=K, alpha_global=A_G, alpha_local=dict(zip(VARS, A_L.tolist()))),
         K == 384 and A_G == E.LOG_MOS3['alpha_global']
         and all(A_L[i] == E.LOG_MOS3['alpha_local'][v] for i, v in enumerate(VARS)))
ok = np.array([t[:8] != E.DIA_EXCLUIDO for t in ttr])
iall = np.where(ok)[0]
TT = pd.to_datetime(ttr, format='%Y%m%d%H')
t_end = TT.max()
w_full = mos3.recency_w(TT[iall], t_end, E.TAU)
chequear('mos_filas_ajuste', int(len(iall)), len(iall) == E.LOG_MOS3['n_fit'])
mu, sd, V, Zf = mos3.pca_fit(Xtr, K)
IDX_TR, IDX_TE = vecinos(ttr, mos3.OFFS), vecinos(tte, mos3.OFFS)
Yan = Ytr[iall] - clim_full[htr[iall]]
Wg = mos3.ajustar_global(Zf, IDX_TR[iall], htr[iall], Yan, w_full, A_G, K)
del Zf
log('MOS global ajustado', Wg.shape, Wg.dtype)
Pg = mos3.predecir_global_idx(Xte, IDX_TE, hte, mu, sd, V, Wg, clim_full, K)
dg = float(np.abs(Pg - np.load(WORK / E.MOSG)).max())
chequear('mos_global_vs_' + E.MOSG, dg, dg <= 1e-3)
del Pg

# ======================================================================= 5) MOS local (mos3_train L104-135, L145-147)
mu2, sd2 = mos3.media_sd(Xtr)
chequear('mos_local_mu_sd_iguales_global', True, np.array_equal(mu2, mu) and np.array_equal(sd2, sd))
Xs_f = mos3.estandarizar(Xtr, mu, sd).reshape(Xtr.shape)
Wl = mos3.ajustar_local(Xs_f, IDX_TR[iall], htr[iall], Yan, w_full, A_L, ca, cb)
del Xs_f, Yan
log('MOS local ajustado', Wl.shape, Wl.dtype)
Pl = mos3.predecir_local_idx(Xte, IDX_TE, hte, mu, sd, ca, cb, Wl, clim_full)
dl = float(np.abs(Pl - np.load(WORK / E.MOSL)).max())
chequear('mos_local_vs_' + E.MOSL, dl, dl <= 1e-3)
del Pl

# ======================================================================= 6) especialista 00 UTC (eda_tiempo_e_sub00 L32-50, L100-103)
dia = np.array([k[:8] for k in ttr])
r_all = np.array([i for i in range(len(ttr)) if htr[i] == 0 and dia[i] != E.DIA_EXCLUIDO])
par = esp.ajustar(Xtr[r_all], Ytr[r_all].astype(np.float32), i0, j0, flip, E.LAM00)
k_te = np.nonzero(hte == 0)[0]
P00 = esp.predecir(Xte[k_te], par)
don = pd.read_csv(WORK / E.DONANTE_00)
m = (don['id'].str[8:10] == '00').values
pp = don.loc[m, 'id'].str.split('_', expand=True)
jj = pp[0].map({tte[k]: j for j, k in enumerate(k_te)}).values
assert not pd.isna(jj).any()
jj, rr, cc = jj.astype(int), pp[1].astype(int).values, pp[2].astype(int).values
d00 = {v: float(np.abs(P00[jj, rr, cc, k].round(3).astype(np.float64) - don.loc[m, v].values).max())
       for k, v in enumerate(VARS)}
chequear('especialista00_vs_' + E.DONANTE_00, d00, max(d00.values()) <= 2e-3, f'{int(m.sum())} filas 00 UTC')
del don, P00

# ======================================================================= 7) blend (blend_comp L15-22)
pes = json.load(open(WORK / E.PESOS))['pesos4']
Wt = np.array([pes[v] for v in VARS], np.float32)
assert np.allclose(Wt.sum(1), 1), Wt
lo, hi = Ytr.min((0, 1, 2)), Ytr.max((0, 1, 2))

# ======================================================================= 8) U-Net: copia de los .pt y carga strict
redes = {'cnn': [], 'extra': []}
for g, nombres, atajo in (('cnn', E.CNN, False), ('extra', E.EXTRA, True)):
    for n in nombres:
        src, dst = WORK / f'{n}.pt', OUT / 'unet' / f'{n}.pt'
        shutil.copyfile(src, dst)
        h_src, h_dst = E.md5(src), E.md5(dst)
        assert h_src == h_dst, (n, h_src, h_dst)
        ter = E.TERRENO(n)
        net = UNet(ctx=3, w=64, grid=grid, est=est if ter else est5)
        net.load_state_dict(torch.load(dst, map_location='cpu', weights_only=True), strict=True)
        npar = sum(p.numel() for p in net.parameters())
        assert npar == E.PARAMS['c' if ter else 'base'], (n, npar)
        redes[g].append(dict(archivo=f'{n}.pt', terreno=bool(ter), atajo=bool(atajo)))
chequear('unet_copiadas_y_cargadas_strict', {g: len(v) for g, v in redes.items()},
         len(redes['cnn']) == 20 and len(redes['extra']) == 10)

# ======================================================================= 9) guardar
PROHIBIDO = {len(Xtr), len(Xte), len(iall), len(r_all)}


def revisar(nombre, arrs):
    for k, a in arrs.items():
        a = np.asarray(a)
        if a.dtype.kind in 'OUS':
            raise SystemExit(f'{nombre}:{k} es texto/objeto; no se guardan series de tiempo')
        if a.ndim and a.shape[0] in PROHIBIDO:
            raise SystemExit(f'{nombre}:{k} tiene shape {a.shape}: parece una serie de filas de train/test')


def guardar_npz(nombre, **arrs):
    revisar(nombre, arrs)
    np.savez(OUT / nombre, **arrs)


def guardar_npy(nombre, a):
    revisar(nombre, {'a': a})
    np.save(OUT / nombre, a)


f32 = lambda a: np.asarray(a, np.float32)
guardar_npz('unet_stats.npz', mu_x=f32(mu_x), sd_x=f32(sd_x), clim=f32(clim), anom_sd=f32(anom_sd),
            anom_sd_skip=f32(anom_sd_skip), gfs_clim=f32(Bclim), slope=f32(slope))
guardar_npz('estaticos.npz', grid=f32(grid), est=f32(est),
            gfs_lats=f32(st['gfs_lats']), gfs_lons=f32(st['gfs_lons']),
            wrf_lats=f32(st['wrf_lats']), wrf_lons=f32(st['wrf_lons']),
            ca=ca.astype(np.int32), cb=cb.astype(np.int32),
            esp_i0=i0.astype(np.int32), esp_j0=j0.astype(np.int32), flip=np.bool_(flip))
guardar_npz('mos_global_pca.npz', mu=f32(mu), sd=f32(sd), V=f32(V))
cortes = [(0, 1152), (1152, 2304), (2304, Wg.shape[0])]
archivos_W = []
for q, (a, b) in enumerate(cortes):
    guardar_npy(f'mos_global_W{q}.npy', np.ascontiguousarray(Wg[a:b]))
    archivos_W.append(f'mos_global_W{q}.npy')
guardar_npz('mos_local.npz', W=Wl.astype(np.float64), mu=f32(mu), sd=f32(sd))
guardar_npz('especialista00.npz', mu=par['mu'], sd=par['sd'], W=par['W'], Tm=par['Tm'])

fl = lambda a: [float(np.float32(x)) for x in np.asarray(a).ravel()]
config = {
    'modelo': 'AmanecerEterno, envio 7 de Kaggle (hackathon-ia-pucp-2026)',
    'envio': dict(numero=E.ENVIO, publico=E.PUBLICO,
                  sin_correccion_12utc=dict(numero=E.ENVIO_SIN_12UTC, publico=E.PUBLICO_SIN_12UTC)),
    'vars': VARS, 'unidades': ['%', 'K', 'm/s', 'm/s'],
    'convenciones': 'X GFS (n,17,13,4) fila 0 = norte; salida WRF (n,70,35,4) fila 0 = sur; times YYYYMMDDHH UTC',
    'unet': dict(ctx=3, lags=[2, 1, 0], w=64, cnn=redes['cnn'], extra=redes['extra'],
                 salida='clim[h] + atajo + red(x, h) * anom_sd (atajo y anom_sd_skip solo en extra)'),
    'mos_global': dict(k=K, alpha=A_G, tau_dias=E.TAU, offs=list(mos3.OFFS), archivos_W=archivos_W,
                       filas_W=[list(c) for c in cortes], excluye_dia=E.DIA_EXCLUIDO, t_end=str(t_end),
                       n_ajuste=int(len(iall))),
    'mos_local': dict(alpha=dict(zip(VARS, A_L.tolist())), tau_dias=E.TAU, offs=list(mos3.OFFS), chunk=70,
                      n_ajuste=int(len(iall))),
    'especialista_00utc': dict(hora=0, lam=E.LAM00, n_dias=int(len(r_all)), clip_rh=[0.0, 100.0],
                               excluye_dia=E.DIA_EXCLUIDO),
    'blend': dict(orden=['cnn', 'mos_global', 'mos_local', 'extra'],
                  pesos4={v: [float(x) for x in pes[v]] for v in VARS}, clip_min=fl(lo), clip_max=fl(hi)),
    'correccion_12utc': dict(E.CORRECCION_12),
}
assert np.array_equal(np.array(config['blend']['clip_min'], np.float32), lo)
assert np.array_equal(np.array(config['blend']['clip_max'], np.float32), hi)
(OUT / 'config.json').write_text(json.dumps(config, indent=1, ensure_ascii=False), encoding='utf-8')

# ======================================================================= 10) manifiesto
fuentes = {}
for k, rel in E.FUENTES.items():
    h = E.md5(WORK / rel)
    fuentes[k] = dict(archivo=rel, md5=h, coincide_plan=(h.startswith(E.MD5_FUENTES[k]) if k in E.MD5_FUENTES else None))
    if k in E.MD5_FUENTES and not h.startswith(E.MD5_FUENTES[k]):
        log('AVISO: el md5 de', rel, 'no empieza por', E.MD5_FUENTES[k], h)
archivos = {}
for f in sorted(OUT.rglob('*')):
    if f.is_file() and f.name not in ('manifest.json', 'README.md'):
        archivos[f.relative_to(OUT).as_posix()] = dict(bytes=f.stat().st_size, md5=E.md5(f))
manifest = dict(
    generado=time.strftime('%Y-%m-%d %H:%M:%S'), script='train/exportar_final.py',
    versiones=dict(python=platform.python_version(), numpy=np.__version__, pandas=pd.__version__,
                   torch=torch.__version__, hilos_torch=torch.get_num_threads(),
                   omp=os.environ.get('OMP_NUM_THREADS')),
    dispositivo_gfs_interp=args.interp + ' (train_v2 uso cuda)',
    n_train=int(len(ttr)), n_fit_mos=int(len(iall)), n_dias_00=int(len(r_all)), t_end=str(t_end),
    fuentes=fuentes, chequeos=chequeos, archivos=archivos,
    total_bytes=int(sum(a['bytes'] for a in archivos.values())),
    segundos=round(time.time() - T0, 1))
(OUT / 'manifest.json').write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding='utf-8')
log('EXPORT OK', len(archivos), 'archivos', round(manifest['total_bytes'] / 1e6, 1), 'MB ->', OUT)
