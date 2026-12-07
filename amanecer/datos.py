"""Carga de datos oficiales, ventanas temporales y climatología."""
from pathlib import Path

import numpy as np
import pandas as pd

VARS = ['RH', 'T', 'U', 'V']
UNITS = ['%', 'K', 'm/s', 'm/s']


def hour(t):
    """Hora UTC (0-23) de cada marca 'YYYYMMDDHH'."""
    return np.array([int(k[-2:]) for k in t])


def windows(X, t, lags=(2, 1, 0)):
    """Ventanas [t-2, t-1, t] del GFS: (n, len(lags), 17, 13, 4).

    Si falta una hora previa (hueco en la data) se repite la hora actual.
    """
    ts = pd.to_datetime(np.asarray(t).astype(str), format='%Y%m%d%H')
    pos = {k: i for i, k in enumerate(ts)}
    out = np.empty((len(X), len(lags)) + X.shape[1:], np.float32)
    for i, k in enumerate(ts):
        for j, lag in enumerate(lags):
            idx = pos.get(k - pd.Timedelta(hours=lag), None)
            out[i, j] = X[idx] if idx is not None else X[i]
    return out


def vecinos(times, offs):
    """(n, len(offs)) índices de la hora t+o dentro de times.

    Si t+o falta, camina hacia 0 (o=-6 prueba -5, ..., 0; o=+6 prueba +5, ..., 0); o=0 es la propia hora.
    Es la regla de neighbor_idx de work/mos3_train.py (igual a mos._vecinos). times no debe repetir horas.
    """
    ts = pd.to_datetime(np.asarray(times).astype(str), format='%Y%m%d%H')
    pos = {k: i for i, k in enumerate(ts)}
    out = np.empty((len(ts), len(offs)), int)
    for i, k in enumerate(ts):
        for j, o in enumerate(offs):
            paso = 1 if o < 0 else -1
            oo = int(o)
            while oo != 0 and pos.get(k + pd.Timedelta(hours=oo)) is None:
                oo += paso
            out[i, j] = pos[k + pd.Timedelta(hours=oo)]
    return out


def climatology(Y, t):
    """Media del WRF por hora UTC: (24, 70, 35, 4)."""
    h = hour(t)
    return np.stack([Y[h == k].mean(0) for k in range(24)])


def cargar_oficial(data_dir):
    """Lee train.npz, test.npz y static.npz de data_dir."""
    d = Path(data_dir)
    tr, te, st = np.load(d / 'train.npz'), np.load(d / 'test.npz'), np.load(d / 'static.npz')
    return dict(Xtr=tr['X'], Ytr=tr['Y'], ttr=tr['times'].astype(str),
                Xte=te['X'], tte=te['times'].astype(str),
                static={k: st[k] for k in st.files})
