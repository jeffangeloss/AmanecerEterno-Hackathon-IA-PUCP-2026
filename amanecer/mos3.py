"""MOS de la ronda 3 (work/mos3_train.py): ridge global sobre PCA del GFS y ridge local por píxel, ambos
ponderados por recencia. Solo numpy.

La aritmética es copia literal de mos3_train.py (stdz, pca_scores, gbuild, eig_fit, eig_pred, gather y
local_fit_predict). La diferencia es que aquí el ajuste devuelve los coeficientes (Wg, Wl) para guardarlos
y la predicción los aplica:
  global: P = gbuild(Z, vecinos) @ Wg + clim[h],  Wg = (V @ (B / (e + alpha)[:, None])).astype(float32)
  local:  P = gather(...).astype(float64) @ Wl[p] + clim[h],  Wl[p] = V_p @ (B_p / (e_p + alpha_v))
Rasgos globales: 9 desfases x k componentes, one-hot de la hora (24) y 1. Locales por píxel: 9 desfases x
4 esquinas GFS x 4 variables (144), one-hot (24) y 1 = 169.
"""
import numpy as np

from .datos import hour, vecinos

OFFS = (-6, -3, -2, -1, 0, 1, 2, 3, 6)
OH = np.eye(24, dtype=np.float32)
NP = 2450


def media_sd(X):
    """mu, sd (884,) float32 de stdz (sd con +1e-6)."""
    A = np.asarray(X).reshape(len(X), -1)
    return A.mean(0), A.std(0) + 1e-6


def estandarizar(X, mu, sd):
    """stdz de mos3_train: (n, 884) float32."""
    return ((np.asarray(X).reshape(len(X), -1) - mu) / sd).astype(np.float32)


def pca_fit(X, k):
    """PCA del GFS estandarizado (pca_scores de mos3_train). Devuelve mu, sd, V (884,k) float32 y Z = A @ V."""
    mu, sd = media_sd(X)
    A = estandarizar(X, mu, sd)
    e, V = np.linalg.eigh((A.T @ A / len(A)).astype(np.float64))
    V = V[:, ::-1][:, :k].astype(np.float32)
    return mu, sd, V, A @ V


def gbuild(Z, idx, k, h):
    return np.concatenate([Z[idx[:, j], :k] for j in range(idx.shape[1])] + [OH[h], np.ones((len(h), 1), np.float32)], 1)


def eig_fit(F, Y, w=None):
    """Mínimos cuadrados ponderados: F'WF y F'WY (equivale a escalar filas por sqrt(w) en F y en Y)."""
    Fw = F if w is None else F * w[:, None]
    e, V = np.linalg.eigh((Fw.T @ F).astype(np.float64))
    return e, V, V.T @ (Fw.T @ Y).astype(np.float64)


def recency_w(TT_rows, t_end, tau):
    """Pesos exp(-edad_dias/tau) con edad desde t_end, normalizados a media 1; None si tau <= 0.

    TT_rows: pandas.DatetimeIndex de las filas del ajuste; t_end: pandas.Timestamp.
    """
    if tau <= 0:
        return None
    age = np.asarray((t_end - TT_rows).total_seconds()) / 86400.0
    w = np.exp(-age / tau)
    return (w / w.mean()).astype(np.float32)


def ajustar_global(Z, idx, h, Yan, w, alpha, k):
    """Wg (9k+25, 9800) float32. Yan: (n,70,35,4) anomalía Y - clim[h] de las filas de ajuste."""
    F = gbuild(Z, idx, k, h)
    e, V, B = eig_fit(F, Yan.reshape(len(Yan), -1), w)
    return (V @ (B / (e + alpha)[:, None])).astype(np.float32)


def _gather_n(Xn, h, ca, cb, p0, p1):
    """gather de mos3_train con Xn = Xs[idx] ya indexado: (P, m, 169) float32."""
    f = Xn[:, :, ca[p0:p1], cb[p0:p1], :]
    m, P = len(Xn), p1 - p0
    f = f.transpose(2, 0, 1, 3, 4).reshape(P, m, -1)
    ex = np.broadcast_to(np.concatenate([OH[h], np.ones((m, 1), np.float32)], 1), (P, m, 25))
    return np.concatenate([f, ex], 2)


def gather(Xs, idx, h, ca, cb, p0, p1):
    return _gather_n(Xs[idx], h, ca, cb, p0, p1)


def ajustar_local(Xs, idx, h, Yan, w, alpha4, ca, cb, chunk=70):
    """Wl (2450, 169, 4) float64. Xs: GFS estandarizado (n,17,13,4); Yan: (m,70,35,4) anomalía de las filas idx."""
    Xn = Xs[idx]
    Ya = Yan.reshape(len(Yan), NP, 4)
    alpha4 = np.asarray(alpha4, float)
    Wl = np.zeros((NP, Xn.shape[1] * 16 + 25, 4), np.float64)
    for p0 in range(0, NP, chunk):
        p1 = min(NP, p0 + chunk)
        F = _gather_n(Xn, h, ca, cb, p0, p1)
        Y = Ya[:, p0:p1].transpose(1, 0, 2).astype(np.float32)
        Fw = F if w is None else F * w[None, :, None]
        e, V = np.linalg.eigh(np.matmul(Fw.transpose(0, 2, 1), F).astype(np.float64))
        B = np.matmul(V.transpose(0, 2, 1), np.matmul(Fw.transpose(0, 2, 1), Y).astype(np.float64))
        Bs = B / (e[:, :, None] + alpha4[None, None, :])
        Wl[p0:p1] = np.matmul(V, Bs)
    return Wl


def predecir_global_idx(X, idx, h, mu, sd, V, Wg, clim, k):
    """MOS global (len(idx),70,35,4) float32. idx = vecinos(times, OFFS)[filas] sobre la serie completa X."""
    Z = estandarizar(X, mu, sd) @ V
    F = gbuild(Z, idx, k, h)
    return ((F @ Wg).reshape(len(F), 70, 35, 4) + clim[h]).astype(np.float32)


def predecir_local_idx(X, idx, h, mu, sd, ca, cb, Wl, clim, chunk=70):
    """MOS local (len(idx),70,35,4) float32."""
    Xs = estandarizar(X, mu, sd).reshape(np.shape(X))
    Xn = Xs[idx]
    out = np.zeros((len(idx), NP, 4), np.float32)
    for p0 in range(0, NP, chunk):
        p1 = min(NP, p0 + chunk)
        Fq = _gather_n(Xn, h, ca, cb, p0, p1)
        out[:, p0:p1] = np.matmul(Fq.astype(np.float64), Wl[p0:p1]).transpose(1, 0, 2)
    return (out.reshape(len(idx), 70, 35, 4) + clim[h]).astype(np.float32)


def predecir_global(X, times, pca, Wg, clim, k=384, filas=None):
    """pca: dict con mu, sd, V. filas: índices de times a evaluar (por defecto todas)."""
    idx, h = vecinos(times, OFFS), hour(times)
    if filas is not None:
        idx, h = idx[filas], h[filas]
    return predecir_global_idx(X, idx, h, pca['mu'], pca['sd'], pca['V'], Wg, clim, k)


def predecir_local(X, times, mu, sd, ca, cb, Wl, clim, filas=None):
    idx, h = vecinos(times, OFFS), hour(times)
    if filas is not None:
        idx, h = idx[filas], h[filas]
    return predecir_local_idx(X, idx, h, mu, sd, ca, cb, Wl, clim)
