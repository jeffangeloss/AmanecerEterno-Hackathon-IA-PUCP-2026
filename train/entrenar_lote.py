"""Proceso de entrenamiento que lanza amanecer.entrenar.entrenar_lote: entrena una lista de U-Net en este proceso.

Uso: python train/entrenar_lote.py --jobs lote.json --salida models/final_reentrenado/unet --data data [--epocas-max N]
`lote.json` es una lista de campos de amanecer.receta.Job. Salta las redes cuyo .pt ya existe.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json   # noqa: E402

from amanecer import entrenar, receta    # noqa: E402
from amanecer.datos import cargar_oficial    # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--jobs', required=True)
ap.add_argument('--salida', required=True)
ap.add_argument('--data', required=True)
ap.add_argument('--epocas-max', type=int, default=0)
ap.add_argument('--device', default=None)
a = ap.parse_args()

D = cargar_oficial(a.data)
for spec in json.loads(Path(a.jobs).read_text(encoding='utf-8')):
    job = receta.Job(**spec)
    if (Path(a.salida) / f'{job.nombre}.pt').exists():
        print('ya existe', job.nombre, flush=True)
        continue
    entrenar.entrenar_unet(D, job, a.salida, device=a.device, epocas_max=a.epocas_max or None,
                           log=lambda *x: print(*x, flush=True))
