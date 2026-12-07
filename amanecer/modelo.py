"""Red CNN de downscaling (baseline del starter)."""
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


def _grid_y_dem(static):
    """GRID (1,70,35,2) para grid_sample y DEM normalizado (1,1,70,35), desde static.npz."""
    glat, glon = static['gfs_lats'], static['gfs_lons']   # GFS: fila 0 = norte
    wlat, wlon = static['wrf_lats'], static['wrf_lons']   # WRF: fila 0 = sur
    LAT, LON = np.meshgrid(wlat, wlon, indexing='ij')
    gy = (LAT - glat[0]) / (glat[-1] - glat[0]) * 2 - 1
    gx = (LON - glon[0]) / (glon[-1] - glon[0]) * 2 - 1
    dem = static['dem']
    grid = torch.tensor(np.stack([gx, gy], -1)[None], dtype=torch.float32)
    dem_n = torch.tensor((dem - dem.mean()) / dem.std(), dtype=torch.float32)[None, None]
    return grid, dem_n


class Net(nn.Module):
    def __init__(self, static, w=64):
        super().__init__()
        grid, dem = _grid_y_dem(static)
        self.register_buffer('GRID', grid, persistent=False)
        self.register_buffer('DEM', dem, persistent=False)
        self.enc = nn.Sequential(nn.Conv2d(14, w, 3, padding=1), nn.GELU(), nn.Conv2d(w, w, 3, padding=1), nn.GELU())
        self.static = nn.Parameter(torch.zeros(1, 8, 70, 35))
        self.dec = nn.Sequential(
            nn.Conv2d(w + 9, w, 3, padding=1), nn.GELU(),
            nn.Conv2d(w, w, 3, padding=1), nn.GELU(),
            nn.Conv2d(w, 4, 1))

    def forward(self, x, h):                     # x: (B,3,17,13,4), h: (B,) hora UTC
        B = x.shape[0]
        x = x.permute(0, 1, 4, 2, 3).reshape(B, 12, 17, 13)
        ang = 2 * np.pi * h / 24
        hh = torch.stack([torch.sin(ang), torch.cos(ang)], 1)[..., None, None].expand(B, 2, 17, 13)
        f = self.enc(torch.cat([x, hh], 1))
        f = F.grid_sample(f, self.GRID.expand(B, -1, -1, -1), align_corners=True)   # (B,w,70,35)
        f = torch.cat([f, self.DEM.expand(B, -1, -1, -1), self.static.expand(B, -1, -1, -1)], 1)
        return self.dec(f).permute(0, 2, 3, 1)  # (B,70,35,4) anomalía normalizada
