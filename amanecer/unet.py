"""U-Net residual de downscaling (encoder conv + grid_sample + U-Net), idéntica a la clase Net de work/train_v2.py sin --init.

Admite los 5 canales estáticos base o los 20 de --terrain, y trae gfs_interp (el GFS interpolado del atajo --skip).
"""
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from .geometria import canales_estaticos, grid_wrf


def _geometria(static, terrain=False):
    """GRID (1,70,35,2) para grid_sample y STATIC (1,5|20,70,35) como tensores float32, desde static.npz."""
    grid = torch.tensor(grid_wrf(static), dtype=torch.float32)
    est = torch.tensor(canales_estaticos(static, terrain)[None], dtype=torch.float32)
    return grid, est


def gfs_interp(X, grid, device='cpu', chunk=256):
    """GFS (n,17,13,4) -> malla WRF (n,70,35,4) por interpolación bilineal, como train_v2.gfs_interp.

    grid: (1,70,35,2) o (70,35,2), la rejilla de grid_sample (estaticos.npz['grid']). Devuelve float32 numpy.
    """
    G = torch.as_tensor(np.asarray(grid, np.float32), device=device)
    if G.dim() == 3:
        G = G[None]
    out = []
    with torch.no_grad():
        for s in range(0, len(X), chunk):
            x = torch.tensor(np.asarray(X[s:s + chunk]), dtype=torch.float32, device=device).permute(0, 3, 1, 2)
            out.append(F.grid_sample(x, G.expand(len(x), -1, -1, -1), align_corners=True).permute(0, 2, 3, 1).cpu().numpy())
    if not out:
        return np.zeros((0,) + tuple(G.shape[1:3]) + (np.shape(X)[-1],), np.float32)
    return np.concatenate(out)


class Res(nn.Module):
    def __init__(self, cin, cout, p=0.0):
        super().__init__()
        self.dp = nn.Dropout(p)
        self.n1 = nn.GroupNorm(8, cin); self.c1 = nn.Conv2d(cin, cout, 3, padding=1)
        self.n2 = nn.GroupNorm(8, cout); self.c2 = nn.Conv2d(cout, cout, 3, padding=1)
        self.sk = nn.Conv2d(cin, cout, 1) if cin != cout else nn.Identity()

    def forward(self, x):
        h = self.c1(F.gelu(self.n1(x)))
        h = self.c2(self.dp(F.gelu(self.n2(h))))
        return h + self.sk(x)


class UNet(nn.Module):
    """Entrada: x (B,ctx,17,13,4) GFS normalizado y h (B,) hora UTC; salida (B,70,35,4) anomalía normalizada.

    UNet(static, ctx=3, w=64) calcula GRID y STATIC desde static.npz (5 canales, o 20 con terrain=True).
    Con grid=(1,70,35,2) y est=(Cs,70,35) usa esos arreglos tal cual (amanecer.final los lee de estaticos.npz);
    el número de canales estáticos sale de est. GRID y STATIC son buffers no persistentes: el state_dict
    tiene las mismas claves que la Net de train_v2 y carga con strict=True.
    """

    def __init__(self, static=None, ctx=3, w=64, drop=0.0, terrain=False, grid=None, est=None):
        super().__init__()
        C = 4 * ctx
        self.C = C
        if grid is None or est is None:
            if static is None:
                raise ValueError('UNet necesita static o bien grid y est')
            grid = grid_wrf(static) if grid is None else grid
            est = canales_estaticos(static, terrain) if est is None else est
        grid = np.asarray(grid, np.float32)
        est = np.asarray(est, np.float32)
        grid = grid.reshape((1,) + grid.shape[-3:])
        est = est.reshape((1,) + est.shape[-3:])
        self.register_buffer('GRID', torch.tensor(grid, dtype=torch.float32), persistent=False)
        self.register_buffer('STATIC', torch.tensor(est, dtype=torch.float32), persistent=False)
        self.enc = nn.Sequential(nn.Conv2d(C + 2, w, 3, padding=1), Res(w, w), Res(w, w))
        self.emb = nn.Parameter(torch.zeros(1, 8, 70, 35))
        cin = w + C + est.shape[1] + 8
        self.inp = nn.Conv2d(cin, w, 3, padding=1)
        self.d0 = Res(w, w)
        self.dn1 = nn.Conv2d(w, 2 * w, 3, stride=2, padding=1); self.d1 = Res(2 * w, 2 * w)
        self.dn2 = nn.Conv2d(2 * w, 4 * w, 3, stride=2, padding=1)
        self.mid = nn.Sequential(Res(4 * w, 4 * w), Res(4 * w, 4 * w))
        self.u1 = Res(4 * w + 2 * w, 2 * w, drop)
        self.u0 = Res(2 * w + w, w, drop)
        self.head = nn.Sequential(nn.GroupNorm(8, w), nn.GELU(), nn.Conv2d(w, 4, 1))

    def forward(self, x, h):
        B = x.shape[0]
        x = x.permute(0, 1, 4, 2, 3).reshape(B, self.C, 17, 13)
        ang = 2 * np.pi * h / 24
        hh = torch.stack([torch.sin(ang), torch.cos(ang)], 1)[..., None, None].expand(B, 2, 17, 13)
        f = F.grid_sample(self.enc(torch.cat([x, hh], 1)), self.GRID.expand(B, -1, -1, -1), align_corners=True)
        raw = F.grid_sample(x, self.GRID.expand(B, -1, -1, -1), align_corners=True)
        z = torch.cat([f, raw, self.STATIC.expand(B, -1, -1, -1), self.emb.expand(B, -1, -1, -1)], 1)
        s0 = self.d0(self.inp(z))
        s1 = self.d1(self.dn1(s0))
        m = self.mid(self.dn2(s1))
        u = F.interpolate(m, size=s1.shape[-2:], mode='bilinear', align_corners=False)
        u = self.u1(torch.cat([u, s1], 1))
        u = F.interpolate(u, size=s0.shape[-2:], mode='bilinear', align_corners=False)
        u = self.u0(torch.cat([u, s0], 1))
        return self.head(u).permute(0, 2, 3, 1)
