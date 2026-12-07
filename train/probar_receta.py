"""Pruebas de la receta final con datos sintéticos (no lee data/). Corre en minutos en CPU o GPU:

    python train/probar_receta.py            # o: python -m pytest train/probar_receta.py -q

1. La receta de amanecer.receta lista las mismas 30 U-Net, en el mismo orden, que models/final/config.json.
2. aplicar_i00 reproduce la fórmula de work/sc/backtest/armar_i00.py.
3. coeficientes_i00 da c(h) = 0.7 * media(Y - E6)[T] por hora UTC.
4. De punta a punta con datos al azar: entrenar una U-Net, exportar un paquete y predecir con Pronosticador.
"""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

from amanecer import paquete, receta                      # noqa: E402
from amanecer.final import Pronosticador, aplicar_i00     # noqa: E402


def test_receta_igual_a_config_final():
    cfg = json.loads((REPO / 'models' / 'final' / 'config.json').read_text(encoding='utf-8'))
    for g in ('cnn', 'extra'):
        esperado = [(m['archivo'], m['terreno'], m['atajo']) for m in cfg['unet'][g]]
        obtenido = [(j.nombre + '.pt', j.terreno, j.skip) for j in receta.jobs('full', grupo=g)]
        assert esperado == obtenido, g
    assert len(receta.jobs('val')) == 20
    assert [j.nombre for j in receta.jobs('val', semillas=[0], grupo='extra')] == ['last19skip_base_s0', 'last19skip_c_s0']
    j = {j.nombre: j for j in receta.jobs('full')}
    assert (j['full40s20_c_s3'].epochs, j['full40s20_c_s3'].stop, j['full40s20_c_s3'].wloss) == (40, 20, '1,1,2,2')
    assert (j['full19_base_s2'].epochs, j['full19_base_s2'].stop, j['full19_base_s2'].seed) == (19, 0, 2)
    assert j['full19skip_c_s4'].skip and j['full19skip_c_s4'].terreno and j['full19skip_c_s4'].full


def test_i00_formula():
    rng = np.random.default_rng(0)
    n = 24
    h = np.arange(n) % 24
    P = np.empty((n, 70, 35, 4), np.float32)
    P[..., 0] = rng.uniform(0, 100, P.shape[:3])
    P[..., 1] = rng.uniform(260, 300, P.shape[:3])
    P[..., 2:] = rng.normal(size=P[..., 2:].shape)
    c = {12: -0.30923497974629305, 15: -0.24114938292211413, 18: -0.1942198866240832, 21: -0.11209272236726721}
    i00 = receta.config_i00({str(k): v for k, v in c.items()}, {str(k): v / 0.7 for k, v in c.items()})
    Q = aplicar_i00(P.copy(), h, i00)
    for k in range(n):
        if h[k] in c:
            T0, RH0 = P[k, ..., 1].astype(np.float64), P[k, ..., 0].astype(np.float64)
            rh = np.clip(RH0 - RH0 * 17.67 * 243.5 / (T0 - 273.15 + 243.5) ** 2 * c[h[k]], 0, 100)
            assert np.abs(Q[k, ..., 1] - (T0 + c[h[k]])).max() < 1e-4
            assert np.abs(Q[k, ..., 0] - rh).max() < 1e-4
            assert np.array_equal(Q[k, ..., 2:], P[k, ..., 2:])
        else:
            assert np.array_equal(Q[k], P[k])
    assert Q[..., 0].min() >= 0 and Q[..., 0].max() <= 100
    assert aplicar_i00(P.copy(), h, None).tolist() == P.tolist()


def test_coeficientes_i00():
    rng = np.random.default_rng(1)
    hv = np.tile(np.arange(24), 5)
    E = rng.normal(280, 2, (len(hv), 70, 35, 4)).astype(np.float32)
    Y = E.copy()
    Y[..., 1] += (hv[:, None, None] / 10.0).astype(np.float32)          # sesgo 0.1 K por cada 1 h... = h/10
    r = paquete.coeficientes_i00(Y, E, hv)
    assert r['horas_utc'] == [12, 15, 18, 21] and abs(r['factor'] - 0.7) < 1e-12
    for h in (12, 15, 18, 21):
        assert abs(r['b_T'][str(h)] - h / 10.0) < 1e-4
        assert abs(r['c_T'][str(h)] - 0.7 * h / 10.0) < 1e-4


def _sintetico():
    rng = np.random.default_rng(2)
    t = np.array([f'{d}{h:02d}' for d in range(20240610, 20240621) for h in range(24)])
    n = len(t)
    X = np.empty((n, 17, 13, 4), np.float32)
    base = 270 + 8 * np.linspace(0, 1, 17)[:, None] + 5 * np.linspace(0, 1, 13)[None, :]      # campo medio con estructura
    X[..., 0] = rng.uniform(20, 90, X.shape[:3]); X[..., 1] = base[None] + rng.normal(0, 1, X.shape[:3])
    X[..., 2:] = rng.normal(0, 3, X[..., 2:].shape)
    gl, go = np.linspace(-9.6, -10.9, 17), np.linspace(-77.9, -77.2, 13)
    wl, wo = np.linspace(-10.8, -9.7, 70), np.linspace(-77.8, -77.3, 35)
    ig = np.interp(wl, gl[::-1], np.arange(17)[::-1]); jg = np.interp(wo, go, np.arange(13))
    Xi = X[:, np.clip(ig.round().astype(int), 0, 16)][:, :, np.clip(jg.round().astype(int), 0, 12)]
    Y = (Xi + rng.normal(0, 1, Xi.shape)).astype(np.float32)
    Y[..., 0] = np.clip(Y[..., 0], 0, 100)
    st = dict(dem=rng.uniform(3000, 6000, (70, 35)).astype(np.float32), gfs_lats=gl, gfs_lons=go,
              wrf_lats=wl, wrf_lons=wo)
    return dict(Xtr=X, Ytr=Y, ttr=t, static=st)


def test_entrenar_exportar_predecir():
    D = _sintetico()
    from amanecer import entrenar
    val = D['ttr'] >= receta.VAL0
    assert val.any() and (~val).any()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        jobs = receta.jobs('val', semillas=[0], grupo='cnn')[:1] + receta.jobs('val', semillas=[0], grupo='extra')[:1]
        for j in jobs:
            r = entrenar.entrenar_unet(D, j, tmp / 'unet', epocas_max=1, log=lambda *a: None)
            assert (tmp / 'unet' / f'{j.nombre}.pt').exists() and np.isfinite(r['score_val'])
        paquete.exportar_paquete(tmp / 'pkg', D, ~val, jobs, tmp / 'unet', i00=None, log=lambda *a: None)
        p = Pronosticador(tmp / 'pkg', device='cpu')
        assert p.i00 is None
        iv = np.nonzero(val)[0]
        Y = p.predecir(D['Xtr'], D['ttr'], salida=D['ttr'][iv])
        assert Y.shape == (len(iv), 70, 35, 4) and np.isfinite(Y).all()
        i00 = receta.config_i00({'12': -0.3, '15': -0.2, '18': -0.2, '21': -0.1}, {'12': -0.4, '15': -0.3, '18': -0.3, '21': -0.1})
        paquete.exportar_paquete(tmp / 'pkg2', D, np.ones(len(val), bool), jobs, tmp / 'unet', i00=i00, log=lambda *a: None)
        p2 = Pronosticador(tmp / 'pkg2', device='cpu')
        assert p2.i00 is not None
        Ya = p2.predecir(D['Xtr'], D['ttr'], salida=D['ttr'][iv])
        Yb = p2.predecir(D['Xtr'], D['ttr'], salida=D['ttr'][iv], correccion_i00=False)
        h = np.array([int(k[-2:]) for k in D['ttr'][iv]])
        assert np.abs(Ya - Yb)[~np.isin(h, [12, 15, 18, 21])].max() == 0
        assert np.abs((Ya - Yb)[h == 12][..., 1] + 0.3).max() < 1e-3


if __name__ == '__main__':
    for nombre, f in list(globals().items()):
        if nombre.startswith('test_'):
            f()
            print('OK', nombre, flush=True)
