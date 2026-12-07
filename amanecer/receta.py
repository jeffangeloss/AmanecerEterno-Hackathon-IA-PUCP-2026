"""Receta del envío final (envío 6 + corrección I00, público 0.51381): qué se entrena, con qué hiperparámetros.

Reconstruida de work/jobs_*.txt, work/blend4_skip19_tau45.json, work/mos3_train.py y work/sc/backtest/armar_i00.py.
Todas las U-Net son la misma red (amanecer.unet.UNet, ctx 3, w 64) con OneCycle de lr 2e-3, AdamW (wd 1e-4), lote 32 y
EMA; cambian la semilla, las épocas, el atajo GFS y los canales de terreno.

Etapa 'full' (envío): modelos con train+val, sin validar.
    cnn   (20): full40s20_{base,c}_s0-4  --epochs 40 --stop 20 --full
                full19_{base,c}_s0-4     --epochs 19 --full
    extra (10): full19skip_{base,c}_s0-4 --epochs 19 --skip --full
Etapa 'val' (coeficientes I00): los mismos con solo t < 2024061600 y la EMA de la última época (--last).
    cnn   (10): last19_{base,c}_s0-4
    extra (10): last19skip_{base,c}_s0-4
La variante 'c' suma --wloss 1,1,2,2 y --terrain (20 canales estáticos en vez de 5).
"""
from dataclasses import dataclass

VAL0 = '2024061600'                 # validación temporal: t >= VAL0
DIA_EXCLUIDO = '20240311'           # su Y es copia exacta del 2024-03-10
TAU = 45.0                          # recencia del MOS, en días
K_MOS = 384
ALPHA_GLOBAL = 6812.920690579608
ALPHA_LOCAL = dict(RH=3.1622776601683795, T=1.0, U=316.22776601683796, V=100.0)
LAM00 = 0.01                        # ridge del especialista de las 00 UTC
SEMILLAS = tuple(range(5))
ORDEN = ('cnn', 'mos_global', 'mos_local', 'extra')
PESOS4 = {                          # blend4_skip19_tau45.json, orden [cnn, mos_global, mos_local, extra]
    'RH': [0.0, 0.4, 0.2, 0.4],
    'T': [0.0, 0.2, 0.3, 0.5],
    'U': [0.3, 0.3, 0.0, 0.4],
    'V': [0.6, 0.1, 0.1, 0.2],
}
HORAS_I00 = (12, 15, 18, 21)
FACTOR_I00 = 0.7
CC_A, CC_B = 17.67, 243.5           # Clausius-Clapeyron (Magnus): d ln es / dT = A*B/(T_C + B)^2
VARIANTES = {'base': dict(terreno=False, wloss='1,1,1,1'), 'c': dict(terreno=True, wloss='1,1,2,2')}


@dataclass(frozen=True)
class Job:
    nombre: str
    grupo: str              # 'cnn' (sin atajo) o 'extra' (con atajo GFS)
    seed: int
    epochs: int
    stop: int = 0           # corta tras N épocas sin cambiar el calendario OneCycle (0 = no corta)
    skip: bool = False      # atajo: suma la anomalía del GFS interpolado escalada por una pendiente por píxel
    terreno: bool = False   # 20 canales estáticos (DEM y relieve) en vez de 5
    wloss: str = '1,1,1,1'  # pesos MSE por variable RH,T,U,V
    full: bool = True       # True: train+val; False: solo t < VAL0 y se guarda la EMA de la última época
    tau: float = 0.0        # recencia en la pérdida (la receta final no la usa)

    @property
    def epocas_efectivas(self):
        return self.stop or self.epochs


def _grupo(prefijo, grupo, semillas, full, epochs, stop=0, skip=False):
    out = []
    for v, kw in VARIANTES.items():
        for s in semillas:
            out.append(Job(nombre=f'{prefijo}_{v}_s{s}', grupo=grupo, seed=int(s), epochs=epochs, stop=stop, skip=skip,
                           terreno=kw['terreno'], wloss=kw['wloss'], full=full))
    return out


def jobs(etapa, semillas=SEMILLAS, grupo=None):
    """Lista ordenada de Job de la etapa 'full' o 'val'. El orden es el de models/final/config.json."""
    if etapa == 'full':
        lista = (_grupo('full40s20', 'cnn', semillas, True, 40, stop=20) + _grupo('full19', 'cnn', semillas, True, 19)
                 + _grupo('full19skip', 'extra', semillas, True, 19, skip=True))
    elif etapa == 'val':
        lista = _grupo('last19', 'cnn', semillas, False, 19) + _grupo('last19skip', 'extra', semillas, False, 19, skip=True)
    else:
        raise ValueError(etapa)
    return [j for j in lista if grupo in (None, j.grupo)]


def config_i00(c_T, b_T=None, factor=FACTOR_I00, origen=''):
    """Bloque 'correccion_i00' de config.json. c_T y b_T: dict hora UTC (str o int) -> kelvin.

    A las horas de c_T: T += c; RH = clip(RH - RH * A*B/(T_antes_C + B)^2 * c, 0, 100).
    """
    c = {str(int(h)): float(v) for h, v in c_T.items()}
    return {
        'horas_utc': sorted(int(h) for h in c),
        'factor': float(factor),
        'b_T': {str(int(h)): float(v) for h, v in (b_T or {}).items()},
        'c_T': dict(sorted(c.items(), key=lambda kv: int(kv[0]))),
        'rh': {'a': CC_A, 'b': CC_B, 'min': 0.0, 'max': 100.0},
        'origen': origen or 'c(h) = factor * b_T(h); b_T(h) = media de dominio y dias de (Y - E6)[T] en val, E6 = blend con '
                            'especialista 00 UTC sin correccion; T en K',
    }
