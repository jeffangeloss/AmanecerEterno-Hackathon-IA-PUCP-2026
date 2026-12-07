"""MOS lineal: PCA por lag del GFS + one-hot de hora + Ridge multisalida en forma cerrada (solo numpy)."""
import numpy as np
import pandas as pd

from .datos import climatology, hour

LAGS = (-6, -3, -2, -1, 0, 1, 2, 3, 6)
K = 128
ALPHA = 5623.0


def _vecinos(times, lags):
    """(n, len(lags)) índices de t+lag; si esa hora falta, la disponible más cercana hacia 0."""
    ts = pd.to_datetime(np.asarray(times).astype(str), format='%Y%m%d%H')
    pos = {k: i for i, k in enumerate(ts)}
    out = np.empty((len(ts), len(lags)), int)
    for i, k in enumerate(ts):
        for j, o in enumerate(lags):
            paso = 1 if o < 0 else -1
            oo = int(o)
            while oo != 0 and pos.get(k + pd.Timedelta(hours=oo)) is None:
                oo += paso
            out[i, j] = pos[k + pd.Timedelta(hours=oo)]
    return out


def _pca(A, k):
    """Componentes principales (d,k) de A (n,d) ya estandarizado."""
    C = (A.T.astype(np.float64) @ A.astype(np.float64)) / len(A)
    _, V = np.linalg.eigh(C)
    return V[:, ::-1][:, :k].astype(np.float32)


def _features(Z, idx, h):
    oh = np.eye(24, dtype=np.float32)[h]
    return np.concatenate([Z[idx[:, j]] for j in range(idx.shape[1])] + [oh, np.ones((len(h), 1), np.float32)], 1)


def _proyectar(m, X):
    A = (np.asarray(X, np.float32).reshape(len(X), -1) - m['mu']) / m['sd']
    return A @ m['V']


def ajustar(X, Y, times, k=K, alpha=ALPHA, lags=LAGS):
    """Ajusta el MOS con X (n,17,13,4) GFS, Y (n,70,35,4) WRF y times 'YYYYMMDDHH'. Devuelve dict float32."""
    times = np.asarray(times).astype(str)
    A = np.asarray(X, np.float32).reshape(len(X), -1)
    mu, sd = A.mean(0), A.std(0) + 1e-6
    V = _pca((A - mu) / sd, k)
    m = dict(mu=mu, sd=sd, V=V, lags=np.array(lags, int), alpha=np.float32(alpha))
    h = hour(times)
    clim = climatology(Y, times)
    F = _features(_proyectar(m, X), _vecinos(times, lags), h).astype(np.float64)
    T = (Y - clim[h]).reshape(len(Y), -1).astype(np.float64)
    G = F.T @ F + alpha * np.eye(F.shape[1])
    m['W'] = np.linalg.solve(G, F.T @ T).astype(np.float32)
    m['clim'] = clim.astype(np.float32)
    return {n: np.asarray(v, np.float32) if n not in ('lags',) else v for n, v in m.items()}


def predecir(m, X, times):
    """(n,70,35,4) físico. Para los lags usa las horas vecinas presentes en times."""
    times = np.asarray(times).astype(str)
    h = hour(times)
    F = _features(_proyectar(m, X), _vecinos(times, [int(l) for l in m['lags']]), h)
    return (F @ m['W']).reshape(len(F), 70, 35, 4) + m['clim'][h]


def guardar(m, ruta):
    np.savez(ruta, **m)


def cargar(ruta):
    d = np.load(ruta)
    return {n: d[n] for n in d.files}
