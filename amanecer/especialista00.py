"""Especialista de las 00 UTC (work/eda/eda_tiempo_e_sub00.py): ridge por píxel Y(00) ~ los 16 valores del
GFS(00) en las 4 esquinas de su celda (4 esquinas x 4 variables), con intercepto; sin contexto temporal.

La aritmética es copia literal de especialista() de ese guion; aquí el ajuste devuelve los coeficientes
(mu, sd, W, Tm) y la predicción los aplica. Solo RH se recorta a [0, 100]; T, U y V no se recortan.
"""
import numpy as np


def _voltear(G, flip):
    return np.ascontiguousarray(G[:, ::-1]) if flip else G


def esquinas(Xs, i0, j0):
    """(n, 2450, 16) float64: las 4 esquinas (a, b) en (0,0), (0,1), (1,0), (1,1) concatenadas en el eje de variables."""
    c = [Xs[:, i0 + a, j0 + b] for a in (0, 1) for b in (0, 1)]
    return np.concatenate(c, axis=3).reshape(len(Xs), i0.size, -1).astype(np.float64)


def ajustar(X00, Y00, i0, j0, flip, lam):
    """X00 (n,17,13,4) GFS de las 00 UTC (fila 0 = norte), Y00 (n,70,35,4). Devuelve dict con mu, sd (2450,16),
    W (2450,16,4) y Tm (2450,4) en float64, más i0, j0, flip, lam y n."""
    Ftr = esquinas(_voltear(X00, flip), i0, j0)
    mu, sd = Ftr.mean(0, keepdims=True), Ftr.std(0, keepdims=True) + 1e-6
    A = ((Ftr - mu) / sd).transpose(1, 0, 2)
    T = np.asarray(Y00, np.float32).reshape(len(Y00), i0.size, 4).astype(np.float64)
    Tm = T.mean(0)
    Tc = (T - Tm).transpose(1, 0, 2)
    G = np.einsum('pni,pnj->pij', A, A) + lam * len(Y00) * np.eye(A.shape[2])
    W = np.linalg.solve(G, np.einsum('pni,pnv->piv', A, Tc))
    return dict(mu=mu[0], sd=sd[0], W=W, Tm=Tm, i0=i0, j0=j0, flip=bool(flip), lam=float(lam), n=int(len(Y00)))


def predecir(X00, par, clip_rh=(0.0, 100.0)):
    """X00 (n,17,13,4) GFS de horas 00 UTC -> (n,70,35,4) float32, con RH recortada a clip_rh."""
    Fte = esquinas(_voltear(np.asarray(X00), par['flip']), par['i0'], par['j0'])
    Ae = ((Fte - par['mu'][None]) / par['sd'][None]).transpose(1, 0, 2)
    out = np.einsum('pni,piv->pnv', Ae, par['W']) + par['Tm'][:, None, :]
    ny, nx = par['i0'].shape
    P = out.transpose(1, 0, 2).reshape(len(Fte), ny, nx, 4).astype(np.float32)
    if clip_rh is not None:
        P[..., 0] = np.clip(P[..., 0], clip_rh[0], clip_rh[1])
    return P
