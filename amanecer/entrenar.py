"""Entrenamiento de la U-Net residual: port de work/train_v2.py sin rutas a work/ ni argparse.

    entrenar_unet(D, job, salida)   entrena una red y guarda salida/<nombre>.pt (state_dict de la EMA, el mismo
                                    formato que models/final/unet/*.pt)
    estadisticas_unet(...)          mu_x, sd_x, clim, anom_sd y, del atajo, gfs_clim, slope, anom_sd_skip
    entrenar_lote(jobs, ...)        corre una lista de jobs en 1 o 2 procesos (train/entrenar_lote.py)

D es el dict de amanecer.datos.cargar_oficial. La red es amanecer.unet.UNet, con las mismas capas y el mismo
orden de creación que la clase Net de train_v2.py, así que una semilla da los mismos pesos iniciales.
"""
import copy
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

from . import geometria
from .datos import VARS, climatology, hour, windows
from .receta import VAL0
from .unet import UNet, gfs_interp

LAGS = (2, 1, 0)


def dispositivo(device=None):
    if device in (None, 'auto'):
        return torch.device('cuda' if torch.cuda.is_available() else ('mps' if torch.backends.mps.is_available() else 'cpu'))
    return torch.device(device)


def estadisticas_unet(X, Y, t, mask, grid, skip=True, device='cpu'):
    """Estadísticas de train_v2.py (L81-83 y L140-155) con las filas `mask` como conjunto de entrenamiento.

    Devuelve dict con mu_x, sd_x (4,), clim (24,70,35,4), anom_sd (4,) y, si skip, gfs_clim (24,70,35,4),
    slope (70,35,4), anom_sd_skip (4,) y SK (n,70,35,4) = slope * anomalía del GFS interpolado de todas las filas.
    """
    h = hour(t)
    mu_x = X[mask].mean((0, 1, 2))
    sd_x = X[mask].std((0, 1, 2))
    clim = climatology(Y[mask], t[mask])
    ya = Y[mask] - clim[h[mask]]
    out = dict(mu_x=mu_x, sd_x=sd_x, clim=clim, anom_sd=ya.std((0, 1, 2)))
    if skip:
        B = gfs_interp(X, grid, device)
        gfs_clim = climatology(B[mask], t[mask])
        GA = B - gfs_clim[h]
        slope = np.clip((ya * GA[mask]).sum(0) / ((GA[mask] ** 2).sum(0) + 1e-6), 0.0, 1.5)
        SK = (slope * GA).astype(np.float32)
        out.update(gfs_clim=gfs_clim, slope=slope, anom_sd_skip=(ya - SK[mask]).std((0, 1, 2)), SK=SK)
    return out


def entrenar_unet(D, job, salida, device=None, bs=32, lr=2e-3, wd=1e-4, epocas_max=None, log=print):
    """Entrena una U-Net como `train_v2.py` con los flags de `job` y guarda salida/<nombre>.pt.

    Con job.full=False entrena con t < VAL0, evalúa en val cada época (score local contra la climatología de train)
    y guarda la EMA de la última época. epocas_max recorta las épocas (solo para pruebas rápidas).
    Devuelve dict(nombre, segundos, perdida, score_val).
    """
    t0 = time.time()
    Xtr, Ytr, ttr, st = D['Xtr'], D['Ytr'], D['ttr'], D['static']
    dev = dispositivo(device)
    val = ttr >= VAL0
    trn = np.ones_like(val) if job.full else ~val
    h_tr = hour(ttr)
    epochs, stop = job.epochs, job.stop
    if epocas_max:
        epochs, stop = min(epochs, epocas_max), min(stop or epochs, epocas_max)

    to_t = lambda a: torch.tensor(np.asarray(a), dtype=torch.float32, device=dev)

    # metrica local: siempre contra la climatologia de train (sin val)
    clim_ref = climatology(Ytr[~val], ttr[~val])
    clim_rmse_val = np.sqrt(((clim_ref[h_tr[val]] - Ytr[val]) ** 2).mean(axis=(0, 1, 2)))

    def score_local(pred, true):
        rmse = np.sqrt(((pred - true) ** 2).mean(axis=(0, 1, 2)))
        return float(1 - (rmse / clim_rmse_val).mean()), dict(zip(VARS, rmse.round(3)))

    W = windows(Xtr, ttr, LAGS)
    torch.manual_seed(job.seed)
    np.random.seed(job.seed)
    grid = geometria.grid_wrf(st)
    est = geometria.canales_estaticos(st, job.terreno)
    s = estadisticas_unet(Xtr, Ytr, ttr, trn, grid, skip=job.skip, device=dev)
    mu_x, sd_x, clim, anom_sd = s['mu_x'], s['sd_x'], s['clim'], s['anom_sd']
    SK = s['SK'] if job.skip else np.zeros(Ytr.shape, np.float32)
    if job.skip:
        anom_sd = s['anom_sd_skip']
        log('atajo GFS: pendiente media por variable', dict(zip(VARS, s['slope'].mean((0, 1)).round(3))),
            '| sd residual', dict(zip(VARS, anom_sd.round(3))))
    clim_rmse_tr = np.sqrt(((clim[h_tr[trn]] - Ytr[trn]) ** 2).mean(axis=(0, 1, 2)))
    wv = s['anom_sd'] ** 2 / clim_rmse_tr ** 2
    wv = wv / wv.mean()
    wl = np.array([float(v) for v in job.wloss.split(',')])
    assert len(wl) == 4
    wv = wv * wl
    log(f'{job.nombre} | dev={dev} full={job.full} ntrain={int(trn.sum())} nval={int(val.sum())} '
        f'pesos var={dict(zip(VARS, np.round(wv, 3).tolist()))}')

    CLIM, ASD, WV = to_t(clim), to_t(anom_sd), to_t(wv)
    WREC = np.ones(len(ttr), np.float32)
    if job.tau > 0:
        import pandas as pd
        ts = pd.to_datetime(pd.Series(ttr), format='%Y%m%d%H')
        edad = (ts[trn].max() - ts).dt.total_seconds().values / 86400.0
        WREC = np.exp(-edad / job.tau).astype(np.float32)
        WREC = WREC / WREC[trn].mean()

    def prep(Wb, tb):
        return to_t((Wb - mu_x) / sd_x), torch.tensor(hour(tb), dtype=torch.long, device=dev)

    def predecir(model, Wb, tb, SKb, bs_=128):
        model.eval()
        out = []
        with torch.no_grad():
            for i in range(0, len(Wb), bs_):
                x, hh = prep(Wb[i:i + bs_], tb[i:i + bs_])
                out.append((CLIM[hh] + to_t(SKb[i:i + bs_]) + model(x, hh.float()) * ASD).cpu().numpy())
        return np.concatenate(out)

    model = UNet(ctx=3, w=64, grid=grid, est=est).to(dev)
    ema = copy.deepcopy(model).eval()
    for p in ema.parameters():
        p.requires_grad_(False)
    itr = np.where(trn)[0]
    spe = int(np.ceil(len(itr) / bs))
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=wd)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=epochs * spe)
    step, sc, tl = 0, float('nan'), float('nan')
    for ep in range(stop or epochs):
        model.train()
        np.random.shuffle(itr)
        te = time.time()
        tl = 0.0
        for i in range(0, len(itr), bs):
            b = itr[i:i + bs]
            x, hh = prep(W[b], ttr[b])
            y = (to_t(Ytr[b]) - CLIM[hh] - to_t(SK[b])) / ASD
            loss = ((((model(x, hh.float()) - y) ** 2).mean((1, 2)) * WV).mean(1) * to_t(WREC[b])).mean()
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
            step += 1
            d = min(0.999, (1 + step) / (10 + step))
            with torch.no_grad():
                for pe, pm in zip(ema.parameters(), model.parameters()):
                    pe.mul_(d).add_(pm.detach(), alpha=1 - d)
            tl += loss.item()
        if job.full:
            log(f'  {job.nombre} epoca {ep + 1:02d} | loss {tl / spe:.4f} | {time.time() - te:.0f}s')
        else:
            sc, pv = score_local(predecir(ema, W[val], ttr[val], SK[val]), Ytr[val])
            log(f'  {job.nombre} epoca {ep + 1:02d} | loss {tl / spe:.4f} | score val {sc:.4f} | RMSE {pv} | {time.time() - te:.0f}s')
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    tmp = salida / f'{job.nombre}.pt.tmp'
    torch.save({k: v.detach().cpu().clone() for k, v in ema.state_dict().items()}, tmp)
    tmp.replace(salida / f'{job.nombre}.pt')
    log(f'guardado {salida / (job.nombre + ".pt")} ({time.time() - t0:.0f}s)')
    return dict(nombre=job.nombre, segundos=time.time() - t0, perdida=tl / spe, score_val=sc)


# ----------------------------------------------------------------------------- lotes en procesos aparte
def _a_json(j):
    return j.__dict__


def entrenar_lote(jobs, salida, data_dir, repo, procesos=2, epocas_max=None, logs=None, device=None, rehacer=False,
                  alerta=print):
    """Entrena `jobs` (lista de receta.Job) repartidos en `procesos` procesos de train/entrenar_lote.py.

    Salta los que ya tienen salida/<nombre>.pt (salvo rehacer=True), así que se puede relanzar tras un corte.
    Cada proceso escribe logs/<proceso>.log. Espera a que terminen y falla si alguno falla.
    """
    salida, repo = Path(salida), Path(repo)
    logs = Path(logs or repo / 'logs' / 'entrenar')
    salida.mkdir(parents=True, exist_ok=True)
    logs.mkdir(parents=True, exist_ok=True)
    pend = [j for j in jobs if rehacer or not (salida / f'{j.nombre}.pt').exists()]
    alerta(f'{len(jobs) - len(pend)} de {len(jobs)} redes ya estaban entrenadas; faltan {len(pend)}')
    if not pend:
        return
    procesos = max(1, min(procesos, len(pend)))
    grupos = [pend[i::procesos] for i in range(procesos)]
    hijos = []
    for i, g in enumerate(grupos):
        spec = logs / f'lote_{salida.parent.name}_{i}.json'
        spec.write_text(json.dumps([_a_json(j) for j in g]), encoding='utf-8')
        cmd = [sys.executable, '-u', str(repo / 'train' / 'entrenar_lote.py'), '--jobs', str(spec), '--salida', str(salida),
               '--data', str(data_dir)]
        if epocas_max:
            cmd += ['--epocas-max', str(epocas_max)]
        if device:
            cmd += ['--device', str(device)]
        lf = open(logs / f'lote_{salida.parent.name}_{i}.log', 'a', encoding='utf-8')
        hijos.append((subprocess.Popen(cmd, cwd=str(repo), stdout=lf, stderr=subprocess.STDOUT), lf, g))
        alerta(f'proceso {i}: {len(g)} redes, log {lf.name}')
    fallos = []
    for p, lf, g in hijos:
        rc = p.wait()
        lf.close()
        if rc:
            fallos.append((rc, [j.nombre for j in g]))
    if fallos:
        raise RuntimeError(f'fallaron procesos de entrenamiento: {fallos}')
    faltan = [j.nombre for j in jobs if not (salida / f'{j.nombre}.pt').exists()]
    if faltan:
        raise RuntimeError(f'sin .pt tras el entrenamiento: {faltan}')
