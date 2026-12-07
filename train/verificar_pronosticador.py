"""Recalcula el score de validación con Pronosticador (CPU) y los archivos de models/.

Debe coincidir (±0.005) con 'Mejor score en validación' del notebook.
Uso: python train/verificar_pronosticador.py
"""
import sys
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from amanecer import VARS, Pronosticador, cargar_oficial, climatology, hour   # noqa: E402

d = cargar_oficial(RAIZ / 'data')
Xtr, Ytr, ttr = d['Xtr'], d['Ytr'], d['ttr']
p = Pronosticador(RAIZ / 'models', RAIZ / 'data' / 'static.npz', device='cpu')

val = ttr >= p.val_desde
clim_trn = climatology(Ytr[~val], ttr[~val])
clim_rmse = np.sqrt(((clim_trn[hour(ttr[val])] - Ytr[val]) ** 2).mean(axis=(0, 1, 2)))

# Se incluyen 2 horas previas a la validación como contexto de la ventana y luego se descartan
i0 = max(int(np.argmax(val)) - 2, 0)
off = int(np.argmax(val)) - i0
P = p.predecir(Xtr[i0:], ttr[i0:])[off:][val[i0 + off:]]
rmse = np.sqrt(((P - Ytr[val]) ** 2).mean(axis=(0, 1, 2)))
score = 1 - (rmse / clim_rmse).mean()
print('Score val (Pronosticador, CPU):', round(float(score), 4), dict(zip(VARS, rmse.round(3))))
