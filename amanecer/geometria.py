"""Geometría fija de la malla: rejilla de muestreo GFS -> WRF, canales estáticos del relieve y celdas GFS vecinas.

Copia literal de work/train_v2.py (L92-136), work/mos3_train.py (L104-111) y
work/eda/eda_tiempo_e_sub00.py (L20-29). Se usa para exportar models/final/estaticos.npz y para
comprobarlo; en inferencia amanecer.final lee el .npz y no necesita static.npz.
Convenciones: GFS fila 0 = norte; WRF fila 0 = sur; columna creciente = este.
"""
import numpy as np


def nz(a):
    """z-score de un campo 2D (como el lambda nz de train_v2)."""
    return (a - a.mean()) / (a.std() + 1e-8)


def grid_wrf(static):
    """Rejilla (1,70,35,2) float32 de grid_sample (x = lon, y = lat, en [-1, 1] sobre la malla GFS)."""
    glat, glon = static['gfs_lats'], static['gfs_lons']
    wlat, wlon = static['wrf_lats'], static['wrf_lons']
    LAT, LON = np.meshgrid(wlat, wlon, indexing='ij')
    gy = (LAT - glat[0]) / (glat[-1] - glat[0]) * 2 - 1
    gx = (LON - glon[0]) / (glon[-1] - glon[0]) * 2 - 1
    return np.asarray(np.stack([gx, gy], -1)[None], np.float32)


def static_base(static):
    """Los 5 canales estáticos base (5,70,35): DEM, gradientes del DEM, latitud y longitud, en z-score."""
    dem = static['dem']
    LAT, LON = np.meshgrid(static['wrf_lats'], static['wrf_lons'], indexing='ij')
    dy, dx = np.gradient(dem)
    return np.stack([nz(dem), nz(dy), nz(dx), nz(LAT), nz(LON)])


def terrain_feats(dem, lats, lons):
    """Canales de terreno (15). Fila 0 = sur (norte = +fila), columna creciente = este."""
    ny, nx = dem.shape
    dyk = np.abs(np.diff(lats)).mean() * 111000.0
    dxk = np.abs(np.diff(lons)).mean() * 111000.0 * np.cos(np.deg2rad(lats.mean()))
    def shift(a, dr, dc, fill=np.nan):          # out[i,j] = a[i+dr, j+dc]
        o = np.full(a.shape, fill, np.float64)
        r0, r1 = max(0, -dr), min(ny, ny - dr); c0, c1 = max(0, -dc), min(nx, nx - dc)
        o[r0:r1, c0:c1] = a[r0 + dr:r1 + dr, c0 + dc:c1 + dc]
        return o
    z = dem.astype(np.float64); f = []
    for r in (1, 3, 7):                          # TPI: dem - media en ventana (solo celdas validas)
        acc = np.zeros_like(z); cnt = np.zeros_like(z)
        for dr in range(-r, r + 1):
            for dc in range(-r, r + 1):
                sh = shift(z, dr, dc); ok = ~np.isnan(sh)
                acc += np.where(ok, sh, 0); cnt += ok
        f.append(z - acc / cnt)
    gN, gE = np.gradient(z, dyk, dxk)            # eje 0 crece hacia el norte, eje 1 hacia el este
    f.append(np.hypot(gN, gE))
    az = np.arctan2(-gE, -gN)                    # azimut (desde el norte, horario) de la pendiente cuesta abajo
    f += [np.sin(az), np.cos(az)]
    pad = np.pad(z, 1, mode='edge')
    f.append((pad[2:, 1:-1] + pad[:-2, 1:-1]) / dyk ** 2 + (pad[1:-1, 2:] + pad[1:-1, :-2]) / dxk ** 2 - 2 * z * (1 / dyk ** 2 + 1 / dxk ** 2))
    for dr, dc in [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]:   # N,NE,E,SE,S,SW,W,NW (hacia barlovento)
        best = np.full(z.shape, -np.inf)
        for k in range(1, 6):
            sh = shift(z, k * dr, k * dc)
            dist = np.hypot(k * dr * dyk, k * dc * dxk)
            best = np.fmax(best, np.arctan((sh - z) / dist))     # fmax ignora NaN (fuera de la grilla)
        f.append(np.where(np.isfinite(best), best, 0.0))
    return np.stack([nz(a) for a in f])


def canales_estaticos(static, terreno=False):
    """STATIC de train_v2 sin el eje de lote: (5,70,35) o, con terreno, (20,70,35); float32.

    Como en train_v2 L101 + L136-137: np.concatenate de la lista y luego cast a float32.
    Los 5 primeros canales de la versión con terreno son idénticos a la versión base.
    """
    stat = [static_base(static)]
    if terreno:
        stat.append(terrain_feats(static['dem'], static['wrf_lats'], static['wrf_lons']))
    return np.asarray(np.concatenate(stat), np.float32)


def celdas_mos_local(static):
    """Celdas GFS de las 4 esquinas de cada píxel WRF para el MOS local: CA, CB (2450,4) int (mos3_train L104-111)."""
    glat, glon, wlat, wlon = static['gfs_lats'], static['gfs_lons'], static['wrf_lats'], static['wrf_lons']
    def cell0(g, w):
        sgn = 1 if g[-1] > g[0] else -1
        fi = np.interp(w * sgn, g * sgn, np.arange(len(g)))
        return np.clip(np.floor(fi).astype(int), 0, len(g) - 2)
    ia, ib = cell0(glat, wlat), cell0(glon, wlon)
    ny, nx = len(wlat), len(wlon)
    pa = np.broadcast_to(ia[:, None], (ny, nx)).reshape(-1); pb = np.broadcast_to(ib[None, :], (ny, nx)).reshape(-1)
    CA = np.stack([pa, pa, pa + 1, pa + 1], 1); CB = np.stack([pb, pb + 1, pb, pb + 1], 1)
    return CA, CB


def celdas_especialista(static):
    """Esquina inferior (i0, j0) (70,35) de la celda GFS de cada píxel, sobre el GFS volteado a fila 0 = sur,
    y si hay que voltear (eda_tiempo_e_sub00 L20-29)."""
    glat = np.asarray(static['gfs_lats'], float)
    flip = bool(glat[0] > glat[-1])
    ga = np.sort(glat)
    glon = np.asarray(static['gfs_lons'], float)
    LAT, LON = np.meshgrid(np.asarray(static['wrf_lats'], float), np.asarray(static['wrf_lons'], float), indexing='ij')
    i0 = np.clip(np.floor(np.interp(LAT, ga, np.arange(len(ga)))).astype(int), 0, len(ga) - 2)
    j0 = np.clip(np.floor(np.interp(LON, glon, np.arange(len(glon)))).astype(int), 0, len(glon) - 2)
    return i0, j0, flip
