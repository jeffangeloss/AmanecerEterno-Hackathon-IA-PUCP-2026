"""Prueba de la validación de entrada de amanecer.final (X invertido N-S, T en °C, RH fracción, contexto faltante).

Uso (lab): DATA=.. REPO=.. MODELS=.. python -I -u train/probar_validacion.py
Usa un tramo de 30 h de test.npz solo para tener un X real; no escribe nada.
"""
import os
import sys
import warnings
from pathlib import Path

import numpy as np

REPO, DATA = Path(os.environ['REPO']).resolve(), Path(os.environ['DATA']).resolve()
MODELS = Path(os.environ.get('MODELS', REPO / 'models' / 'final'))
sys.path.insert(0, str(REPO))
from amanecer.final import Pronosticador  # noqa: E402

z = np.load(DATA / 'test.npz')
X, t = z['X'][:30].astype(np.float32), z['times'][:30].astype(str)
p = Pronosticador(MODELS, device='cpu')


def debe_fallar(nombre, Xm, frag):
    try:
        p.predecir(Xm, t, salida=t[10:11])
    except ValueError as e:
        assert frag in str(e), (nombre, str(e))
        print('OK', nombre, '->', str(e)[:110])
        return
    raise AssertionError(f'{nombre}: no lanzó ValueError')


debe_fallar('norte-sur invertido', X[:, ::-1].copy(), 'norte-sur')
c = X.copy(); c[..., 1] -= 273.15
debe_fallar('T en °C', c, 'kelvin')
c = X.copy(); c[..., 0] /= 100
debe_fallar('RH fraccion', c, 'fracción')

with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    Y = p.predecir(X, t, salida=t[10:12])
assert not [x for x in w if 'contexto' in str(x.message)], 'aviso falso con contexto completo'
assert Y.shape == (2, 70, 35, 4) and np.isfinite(Y).all()
print('OK entrada válida', Y.shape)

with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    p.predecir(X, t, salida=t[:2])                 # las 2 primeras horas no tienen t-6
av = [x for x in w if 'contexto' in str(x.message)]
assert len(av) == 1 and '2 de 2' in str(av[0].message), [str(x.message) for x in w]
print('OK aviso de contexto:', str(av[0].message)[:100])
print('TODO OK')
