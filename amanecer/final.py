"""Modelo final del equipo (envío 6 + corrección I00 de Kaggle, público 0.51381) para correrlo sobre GFS en vivo.

    from amanecer.final import Pronosticador
    p = Pronosticador('models/final')                 # una vez (carga 30 U-Net, 2 MOS y el especialista)
    Y = p.predecir(X, times)                          # X (n,17,13,4) GFS físico, times 'YYYYMMDDHH' UTC
    Y = p.predecir(X, times, salida=horas_a_mostrar)  # solo esas horas; el resto de X sirve de contexto
    Y = p.predecir(X, times, correccion_i00=False)    # envío 6 (sin I00)

Salida: (n_salida,70,35,4) float32 en unidades físicas (RH %, T K, U, V m/s), fila 0 = sur.
Receta (work/blend_comp.py + empalmar_00utc.py + ajustar_hora.py):
  1. cnn   = promedio de 20 U-Net sin atajo; extra = promedio de 10 U-Net con el atajo de anomalía GFS.
  2. mos_global y mos_local (amanecer.mos3).
  3. Blend por variable con pesos4 [cnn, mos_global, mos_local, extra] y recorte al rango de Y de train.
  4. Filas de las 00 UTC: el especialista de las 00 UTC (después del recorte; solo RH a [0, 100]).
  5. Corrección I00 (config.json, 'correccion_i00'): en las horas UTC h de horas_utc (12, 15, 18, 21),
     T += c(h) y RH = clip(RH - RH * A*B/(T_antes - 273.15 + B)**2 * c(h), 0, 100), con A = 17.67 y B = 243.5
     (Clausius-Clapeyron: el cambio de T a RH relativa constante en la humedad específica). c(h) = 0.7 * b_T(h) y
     b_T(h) es el sesgo medio de T del envío 6 en val por hora UTC. Sin este paso es el envío 6 (público 0.51119).
Contexto: la U-Net usa t-2 y t-1 (si falta, repite t); el MOS usa t-6..t+6 (si falta, camina hacia t).
Solo lee models/final/; no necesita train.npz, test.npz ni static.npz.
Reproducibilidad (train/verificar_final.py): en CUDA con lotes de 128, el valor por defecto en GPU, los cinco
componentes coinciden bit a bit con los del envío; en CPU la U-Net corre en FP32 y difiere del TF32 de cuDNN
del envío en RMSE <= 0,001 (RH), con una cota de cambio del puntaje de 8,4e-5.
"""
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from . import especialista00 as esp
from . import mos3
from .datos import VARS, hour, vecinos, windows
from .unet import UNet, gfs_interp

COMPONENTES = ('cnn', 'mos_global', 'mos_local', 'extra')


def aplicar_i00(P, h, i00):
    """Corrección I00 sobre P (n,70,35,4) en sitio, para las filas con hora UTC h en i00['c_T'].

    i00 es el bloque 'correccion_i00' de config.json (None = no hace nada). Calcula en float64 con los valores de P
    antes de corregir: T_nuevo = T + c; RH_nuevo = clip(RH - RH * A*B/(T - 273.15 + B)**2 * c, rh.min, rh.max).
    """
    if not i00:
        return P
    a, b, lo, hi = (float(i00['rh'][k]) for k in ('a', 'b', 'min', 'max'))
    h = np.asarray(h)
    for hora, c in i00['c_T'].items():
        k = np.nonzero(h == int(hora))[0]
        if len(k) == 0:
            continue
        T0 = P[k][..., 1].astype(np.float64)
        RH0 = P[k][..., 0].astype(np.float64)
        P[k, ..., 1] = T0 + float(c)
        P[k, ..., 0] = np.clip(RH0 - RH0 * a * b / (T0 - 273.15 + b) ** 2 * float(c), lo, hi)
    return P


def _dispositivo(device):
    if device in (None, 'auto'):
        return torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    return torch.device(device)


class Pronosticador:
    """Envío final (envío 6 + I00) empaquetado. device: 'auto' (cuda si hay, si no cpu), 'cpu', 'cuda' o 'mps' (solo si se pide).

    uno_a_la_vez=True deja las U-Net en la CPU y sube una por vez al dispositivo (para una GPU ocupada).
    hilos: si se da, torch.set_num_threads(hilos).
    """

    contexto_horas = {'unet': (-2, 0), 'mos': (-6, 6)}

    def __init__(self, models_dir='models/final', device='auto', hilos=None, uno_a_la_vez=False):
        d = Path(models_dir)
        self.dir = d
        if hilos:
            torch.set_num_threads(int(hilos))
        self.device = _dispositivo(device)
        self.uno_a_la_vez = bool(uno_a_la_vez) and self.device.type != 'cpu'
        self.cfg = cfg = json.loads((d / 'config.json').read_text(encoding='utf-8'))

        with np.load(d / 'estaticos.npz') as e:
            self.grid, self.est = e['grid'], e['est']
            self.ca, self.cb = e['ca'], e['cb']
            self.gfs_lats, self.gfs_lons = e['gfs_lats'], e['gfs_lons']
            self.wrf_lats, self.wrf_lons = e['wrf_lats'], e['wrf_lons']
            i0, j0, flip = e['esp_i0'], e['esp_j0'], bool(e['flip'])
        with np.load(d / 'unet_stats.npz') as s:
            self.mu_x, self.sd_x = s['mu_x'], s['sd_x']
            self.clim, self.anom_sd, self.anom_sd_skip = s['clim'], s['anom_sd'], s['anom_sd_skip']
            self.gfs_clim, self.slope = s['gfs_clim'], s['slope']

        u = cfg['unet']
        self.lags = tuple(int(v) for v in u['lags'])
        self.grupos = {}
        for g in ('cnn', 'extra'):
            nets = []
            for m in u[g]:
                est = self.est if m['terreno'] else self.est[:5]
                net = UNet(ctx=u['ctx'], w=u['w'], grid=self.grid, est=est)
                sd = torch.load(d / 'unet' / m['archivo'], map_location='cpu', weights_only=True)
                net.load_state_dict(sd, strict=True)
                net.eval()
                if not self.uno_a_la_vez:
                    net.to(self.device)
                nets.append((net, bool(m['atajo'])))
            self.grupos[g] = nets

        mg = cfg['mos_global']
        with np.load(d / 'mos_global_pca.npz') as z:
            self.mos_mu, self.mos_sd, self.mos_V = z['mu'], z['sd'], z['V']
        self.Wg = np.concatenate([np.load(d / f) for f in mg['archivos_W']], 0)
        self.k = int(mg['k'])
        assert self.Wg.shape == (9 * self.k + 25, 70 * 35 * 4), self.Wg.shape
        with np.load(d / 'mos_local.npz') as z:
            self.Wl = z['W']
            assert np.array_equal(z['mu'], self.mos_mu) and np.array_equal(z['sd'], self.mos_sd)

        ce = cfg['especialista_00utc']
        with np.load(d / 'especialista00.npz') as z:
            self.esp = dict(mu=z['mu'], sd=z['sd'], W=z['W'], Tm=z['Tm'], i0=i0, j0=j0, flip=flip)
        self.esp_hora, self.esp_clip_rh = int(ce['hora']), tuple(ce['clip_rh'])

        b = cfg['blend']
        assert tuple(b['orden']) == COMPONENTES, b['orden']
        self.Wt = np.array([b['pesos4'][v] for v in VARS], np.float32)          # (4 variables, 4 componentes)
        self.lo = np.array(b['clip_min'], np.float32)
        self.hi = np.array(b['clip_max'], np.float32)
        self.i00 = cfg.get('correccion_i00') or None
        # Constante heredada del envío 7 (T - 0.4 K a las 12 UTC). El paquete ya no la aplica; la lee app/backend para su
        # corrección estacional propia sobre combinar(..., correccion_i00=False).
        self.c12 = (12, VARS.index('T'), np.float32(-0.4))

        t = lambda a: torch.tensor(np.asarray(a, np.float32), device=self.device)
        self._CLIM, self._ASD, self._ASD_skip = t(self.clim), t(self.anom_sd), t(self.anom_sd_skip)

    # ------------------------------------------------------------------ entrada
    def _validar(self, X, times):
        """Valida forma, unidades y orientación de X. Lanza ValueError con la causa probable si algo no cuadra."""
        X = np.asarray(X, dtype=np.float32)
        if X.ndim != 4 or X.shape[1:] != (17, 13, 4):
            raise ValueError(f'X debe ser (n,17,13,4); llegó {X.shape}')
        if not np.isfinite(X).all():
            raise ValueError('X tiene valores no finitos')
        times = np.asarray(times).astype(str)
        if times.shape != (len(X),):
            raise ValueError(f'times debe ser ({len(X)},); llegó {times.shape}')
        pd.to_datetime(times, format='%Y%m%d%H')                                  # ValueError si el formato no es YYYYMMDDHH
        if len(np.unique(times)) != len(times):
            raise ValueError('times tiene horas repetidas')
        if len(X):
            t_media = float(X[..., 1].mean())
            if not 200.0 < t_media < 350.0:
                raise ValueError(f'T media {t_media:.1f}: T debe venir en kelvin (¿llegó en °C?)')
            if float(X[..., 0].max()) <= 1.5:
                raise ValueError(f'RH máx {float(X[..., 0].max()):.2f}: RH debe venir en % (0-100), no como fracción')
            # Orientación: el campo medio de T debe parecerse al campo medio del GFS guardado en el paquete
            # (fila 0 = norte). Con la orientación correcta r ~ 0.8-0.99; con el eje norte-sur invertido r ~ 0.
            ref = np.asarray(self.mos_mu, np.float64).reshape(17, 13, 4)[..., 1]
            m = X[..., 1].astype(np.float64).mean(0)
            r = float(np.corrcoef(m.ravel(), ref.ravel())[0, 1])
            r_ns = float(np.corrcoef(m[::-1].ravel(), ref.ravel())[0, 1])
            if not r > 0.5:
                causa = ('¿X viene con el eje norte-sur invertido (fila 0 debe ser el NORTE)?' if r_ns > r else
                         '¿es de otra región o se mezclaron los ejes?')
                raise ValueError(f'el campo medio de T de X no coincide con el GFS del paquete '
                                 f'(r={r:.2f}, invertido norte-sur r={r_ns:.2f}). {causa}')
        return X, times

    @staticmethod
    def _filas(times, salida):
        if salida is None:
            return np.arange(len(times))
        s = np.asarray(salida)
        if s.dtype == bool:
            if s.shape != times.shape:
                raise ValueError('la máscara salida debe tener la forma de times')
            return np.nonzero(s)[0]
        pos = {k: i for i, k in enumerate(times)}
        falta = [k for k in s.astype(str) if k not in pos]
        if falta:
            raise ValueError(f'salida pide horas que no están en times: {falta[:5]}')
        return np.array([pos[k] for k in s.astype(str)], int)

    def _avisar_contexto(self, times, filas):
        """warnings.warn si alguna hora de salida no tiene su contexto t-6..t+6 en times (el MOS lo completa caminando
        hacia t y la U-Net repite t, pero la calidad baja)."""
        if len(filas) == 0:
            return
        ts = pd.to_datetime(times, format='%Y%m%d%H').values
        hay = set(ts.tolist())
        h = np.timedelta64(1, 'h')
        a, b = self.contexto_horas['mos']
        falta = [str(times[i]) for i in filas
                 if any((ts[i] + k * h).tolist() not in hay for k in range(a, b + 1))]
        if falta:
            warnings.warn(f'{len(falta)} de {len(filas)} horas de salida no tienen el contexto t{a:+d}..t{b:+d} h '
                          f'en X (p. ej. {falta[:3]}): el pronóstico ahí es menos confiable. Descarga GFS desde '
                          f'{-a} h antes hasta {b} h después de las horas pedidas.', UserWarning, stacklevel=3)

    # ------------------------------------------------------------------ componentes
    def _unet(self, X, times, filas, grupo, bs):
        nets = self.grupos[grupo]
        dev = self.device
        n = len(filas)
        xn = (windows(X, times, self.lags)[filas] - self.mu_x) / self.sd_x                  # float32
        h = hour(times)[filas]
        SK = None
        if any(at for _, at in nets):
            B = gfs_interp(X[filas], self.grid, dev)
            SK = (self.slope * (B - self.gfs_clim[h])).astype(np.float32)
        # Promedio de las redes con la misma aritmética que np.mean(lista, 0) de blend_comp.py: suma corrida en
        # float32 en el orden de config.json y división en float64 con cast a float32 (comprobado bit a bit).
        acc = None
        with torch.inference_mode():
            for net, atajo in nets:
                if self.uno_a_la_vez:
                    net.to(dev)
                asd = self._ASD_skip if atajo else self._ASD
                out = np.empty((n, 70, 35, 4), np.float32)
                for s in range(0, n, bs):
                    x = torch.tensor(xn[s:s + bs], dtype=torch.float32, device=dev)
                    hh = torch.tensor(h[s:s + bs], dtype=torch.long, device=dev)
                    base = self._CLIM[hh]
                    if atajo:
                        base = base + torch.tensor(SK[s:s + bs], dtype=torch.float32, device=dev)
                    out[s:s + bs] = (base + net(x, hh.float()) * asd).cpu().numpy()
                if acc is None:
                    acc = out
                else:
                    acc += out
                if self.uno_a_la_vez:
                    net.to('cpu')
                    if dev.type == 'cuda':
                        torch.cuda.empty_cache()
        return (acc.astype(np.float64) / len(nets)).astype(np.float32)

    def _bs(self, bs):
        """Lote por defecto: 128 en GPU (el de train_v2.predict, con el que cuDNN elige los mismos algoritmos TF32
        que produjeron el envío) y 64 en CPU (en CPU el resultado no depende del lote)."""
        if bs:
            return int(bs)
        return 64 if self.device.type == 'cpu' else 128

    def componentes(self, X, times, salida=None, bs=None):
        """Dict con cnn, mos_global, mos_local, extra y especialista00 (n_salida,70,35,4) float32, más h y times.

        especialista00 vale NaN en las filas que no son de las 00 UTC. El contexto (t-2..t para la U-Net,
        t-6..t+6 para el MOS) se busca en toda la serie X/times; solo se evalúan las filas de salida.
        """
        X, times = self._validar(X, times)
        filas = self._filas(times, salida)
        self._avisar_contexto(times, filas)
        bs = self._bs(bs)
        h = hour(times)[filas].astype(int)
        comp = {'h': h, 'times': times[filas]}
        if len(filas) == 0:                     # X o salida vacíos: el MOS local no admite 0 filas
            for c in COMPONENTES + ('especialista00',):
                comp[c] = np.zeros((0, 70, 35, 4), np.float32)
            return comp
        comp['cnn'] = self._unet(X, times, filas, 'cnn', bs)
        idx = vecinos(times, mos3.OFFS)[filas]
        comp['mos_global'] = mos3.predecir_global_idx(X, idx, h, self.mos_mu, self.mos_sd, self.mos_V, self.Wg,
                                                      self.clim, self.k)
        comp['mos_local'] = mos3.predecir_local_idx(X, idx, h, self.mos_mu, self.mos_sd, self.ca, self.cb, self.Wl,
                                                    self.clim)
        comp['extra'] = self._unet(X, times, filas, 'extra', bs)
        e = np.full((len(filas), 70, 35, 4), np.nan, np.float32)
        k0 = np.nonzero(h == self.esp_hora)[0]
        if len(k0):
            e[k0] = esp.predecir(X[filas[k0]], self.esp, self.esp_clip_rh)
        comp['especialista00'] = e
        return comp

    # ------------------------------------------------------------------ blend
    def combinar(self, comp, h=None, especialista_00utc=True, correccion_i00=True, correccion_12utc=None):
        """Blend de envío desde componentes(): (n,70,35,4) float32.

        correccion_12utc es el nombre anterior de correccion_i00 (si se da, manda).
        """
        if correccion_12utc is not None:
            correccion_i00 = correccion_12utc
        h = comp['h'] if h is None else np.asarray(h)
        P = sum(self.Wt[:, j] * comp[c] for j, c in enumerate(COMPONENTES) if self.Wt[:, j].any())
        P = np.clip(P, self.lo, self.hi)
        if especialista_00utc:
            k0 = h == self.esp_hora
            P[k0] = comp['especialista00'][k0]
        if correccion_i00:
            aplicar_i00(P, h, self.i00)
        return P.astype(np.float32)

    def predecir(self, X, times, correccion_i00=True, especialista_00utc=True, salida=None, bs=None,
                 devolver_componentes=False, correccion_12utc=None):
        """X (n,17,13,4) GFS físico (fila 0 = norte), times 'YYYYMMDDHH' UTC sin repetir, en cualquier orden.

        Devuelve (n_salida,70,35,4) float32 físico, fila 0 = sur, en el orden de salida (o de times).
        correccion_i00=False da el envío 6; además especialista_00utc=False da el blend sin especialista.
        """
        comp = self.componentes(X, times, salida=salida, bs=bs)
        P = self.combinar(comp, None, especialista_00utc, correccion_i00, correccion_12utc)
        return (P, comp) if devolver_componentes else P
