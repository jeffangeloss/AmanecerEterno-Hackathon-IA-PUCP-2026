"""Verifica, sin reentrenar la U-Net, que amanecer.unet y amanecer.mos reproducen los scores de Kaggle.

Esperado en validación (±0.002): U-Net 0.3606, MOS 0.3475, blend 0.3843.
Uso: python train/verificar_blend.py [ruta/a/v2_ctx3_s0.pt]   (CPU)
"""
import os
import sys
from pathlib import Path

import numpy as np
import torch

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from amanecer import UNet, VARS, cargar_oficial, climatology, hour, mos, windows   # noqa: E402

PESOS = Path(sys.argv[1] if len(sys.argv) > 1 else
             os.environ.get('V2_PT', RAIZ.parents[1] / 'work' / 'v2_ctx3_s0.pt'))
W_BLEND = dict(RH=0.5, T=0.3, U=0.6, V=0.7)
ESPERADO = dict(unet=0.3606, mos=0.3475, blend=0.3843)

d = cargar_oficial(RAIZ / 'data')
Xtr, Ytr, ttr, static = d['Xtr'], d['Ytr'], d['ttr'], d['static']
val = ttr >= '2024061600'
trn = ~val
h = hour(ttr)

clim = climatology(Ytr[trn], ttr[trn])
clim_rmse = np.sqrt(((clim[h[val]] - Ytr[val]) ** 2).mean(axis=(0, 1, 2)))
score = lambda P: 1 - (np.sqrt(((P - Ytr[val]) ** 2).mean(axis=(0, 1, 2))) / clim_rmse).mean()

# U-Net: estadísticas de train (sin val), pesos cargados con strict=True
mu_x, sd_x = Xtr[trn].mean((0, 1, 2)), Xtr[trn].std((0, 1, 2))
anom_sd = (Ytr[trn] - clim[h[trn]]).std((0, 1, 2))
net = UNet(static, ctx=3, w=64)
net.load_state_dict(torch.load(PESOS, map_location='cpu'), strict=True)
net.eval()
W = windows(Xtr[val], ttr[val])
out = []
with torch.no_grad():
    for s in range(0, len(W), 64):
        x = torch.tensor((W[s:s + 64] - mu_x) / sd_x, dtype=torch.float32)
        hh = torch.tensor(h[val][s:s + 64], dtype=torch.long)
        out.append(clim[hh.numpy()] + net(x, hh.float()).numpy() * anom_sd)
P_u = np.concatenate(out)

# MOS: ajustado en trn; las horas vecinas se toman de toda la serie, como en work/train_mos.py
m = mos.ajustar(Xtr[trn], Ytr[trn], ttr[trn])
P_m = mos.predecir(m, Xtr, ttr)[val]

w = np.array([W_BLEND[v] for v in VARS], np.float32)
P_b = np.clip(w * P_u + (1 - w) * P_m, Ytr[trn].min((0, 1, 2)), Ytr[trn].max((0, 1, 2)))

ok = True
for nombre, P in [('unet', P_u), ('mos', P_m), ('blend', P_b)]:
    s = float(score(P))
    bien = abs(s - ESPERADO[nombre]) <= 0.002
    ok &= bien
    print(f'{nombre:6s} val {s:.4f} (esperado {ESPERADO[nombre]:.4f}) {"OK" if bien else "FALLA"}')
sys.exit(0 if ok else 1)
