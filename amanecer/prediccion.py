"""Inferencia: GFS en unidades físicas -> WRF a 3 km en unidades físicas."""
import json
from pathlib import Path

import numpy as np
import torch

from . import mos
from .datos import VARS, hour, windows
from .modelo import Net
from .unet import UNet


def guardar_normalizacion(ruta, mu_x, sd_x, clim, anom_sd, val_desde):
    np.savez(ruta, mu_x=mu_x, sd_x=sd_x, clim=clim, anom_sd=anom_sd, val_desde=np.array(str(val_desde)))


def cargar_normalizacion(ruta):
    d = np.load(ruta)
    return dict(mu_x=d['mu_x'], sd_x=d['sd_x'], clim=d['clim'], anom_sd=d['anom_sd'],
                val_desde=str(d['val_desde']))


class Pronosticador:
    """Blend por variable de U-Net (promedio de semillas) y MOS; sin esos archivos usa el baseline modelo.pt."""

    def __init__(self, models_dir, static_path, device='cpu'):
        models_dir = Path(models_dir)
        self.device = device
        static = np.load(static_path)
        n = cargar_normalizacion(models_dir / 'normalizacion.npz')
        self.mu_x, self.sd_x = n['mu_x'], n['sd_x']
        self.val_desde = n['val_desde']
        t = lambda a: torch.tensor(a, dtype=torch.float32, device=device)
        self.clim, self.anom_sd = t(n['clim']), t(n['anom_sd'])

        pesos = sorted(models_dir.glob('unet_s*.pt'))
        self.blend = None
        if pesos and (models_dir / 'mos.npz').exists() and (models_dir / 'blend.json').exists():
            self.blend = json.loads((models_dir / 'blend.json').read_text())
            cfg = self.blend['unet']
            self.nets = []
            for p in pesos:
                net = UNet(static, cfg['ctx'], cfg['w']).to(device)
                net.load_state_dict(torch.load(p, map_location=device), strict=True)
                self.nets.append(net.eval())
            self.lags_unet = tuple(cfg['lags'])
            self.mos = mos.cargar(models_dir / 'mos.npz')
            self.w = np.array([self.blend['w'][v] for v in VARS], np.float32)
            self.lo = np.array(self.blend['clip_min'], np.float32)
            self.hi = np.array(self.blend['clip_max'], np.float32)
        else:
            self.nets = [Net(static).to(device)]
            self.nets[0].load_state_dict(torch.load(models_dir / 'modelo.pt', map_location=device), strict=True)
            self.nets[0].eval()
            self.lags_unet = (2, 1, 0)

    def _unet(self, X, times, bs):
        W = windows(np.asarray(X, np.float32), times, self.lags_unet)
        out = []
        with torch.no_grad():
            for s in range(0, len(W), bs):
                x = torch.tensor((W[s:s + bs] - self.mu_x) / self.sd_x, dtype=torch.float32, device=self.device)
                h = torch.tensor(hour(times[s:s + bs]), dtype=torch.long, device=self.device)
                a = sum(net(x, h.float()) for net in self.nets) / len(self.nets)
                out.append((self.clim[h] + a * self.anom_sd).cpu().numpy())
        return np.concatenate(out)

    def predecir(self, X, times, bs=128):
        """X (n,17,13,4) físico, times 'YYYYMMDDHH' UTC -> (n,70,35,4) físico, fila 0 = sur."""
        times = np.asarray(times).astype(str)
        P = self._unet(X, times, bs)
        if self.blend is None:
            return P
        M = mos.predecir(self.mos, X, times)
        return np.clip(self.w * P + (1 - self.w) * M, self.lo, self.hi).astype(np.float32)
