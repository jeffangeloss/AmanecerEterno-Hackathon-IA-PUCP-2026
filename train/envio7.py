"""Receta del envío 7 (público 0.51291): nombres de las redes, archivos de WORK y constantes.

La comparten train/replay_envio7.py, train/exportar_final.py y train/verificar_final.py.
"""
import hashlib
from pathlib import Path

ENVIO = 7
PUBLICO = 0.51291
ENVIO_SIN_12UTC, PUBLICO_SIN_12UTC = 6, 0.51119

# 20 U-Net sin atajo (grupo cnn) y 10 con atajo GFS (grupo extra); "c" = --wloss 1,1,2,2 --terrain
CNN = ([f'full40s20_{v}_s{s}' for v in ('base', 'c') for s in range(5)]
       + [f'full19_{v}_s{s}' for v in ('base', 'c') for s in range(5)])
EXTRA = [f'full19skip_{v}_s{s}' for v in ('base', 'c') for s in range(5)]
TERRENO = lambda nombre: '_c_' in nombre

MOSG, MOSL = 'mos3g_tau45_test.npy', 'mos3l_tau45_test.npy'
PESOS = 'blend4_skip19_tau45.json'
BLEND3 = 'blend3.json'
DONANTE_00 = 'sub_todo20_00utc.csv'
EDA_00 = 'eda/eda_tiempo_sub_00utc.csv'
CSV5, CSV6, CSV7 = 'sub_s19t45.csv', 'sub_s19t45_00utc.csv', 'sub_s19t45_00utc_T12.csv'

TAU = 45.0
DIA_EXCLUIDO = '20240311'           # su Y es copia exacta del 2024-03-10
LAM00 = 0.01
CORRECCION_12 = dict(var='T', hora=12, delta=-0.4)
VAL0 = '2024061600'

# full19skip_c_s0.log (CUDA): pendiente media y sd residual del atajo, redondeadas a 3 decimales
LOG_SKIP = dict(slope=[1.143, 0.716, 0.878, 0.709], sd=[10.736, 0.985, 1.776, 1.587])
LOG_MOS3 = dict(alpha_global=6812.920690579608,
                alpha_local=dict(RH=3.1622776601683795, T=1.0, U=316.22776601683796, V=100.0), n_fit=2911)
PARAMS = dict(base=4129684, c=4138324)

FUENTES = dict(train_v2='train_v2.py', mos3_train='mos3_train.py', eda_tiempo_e_sub00='eda/eda_tiempo_e_sub00.py',
               blend_comp='blend_comp.py', empalmar_00utc='empalmar_00utc.py', ajustar_hora='ajustar_hora.py',
               eda_tiempo_comun='eda/eda_tiempo_comun.py')
MD5_FUENTES = dict(train_v2='dd5be723', mos3_train='a43baee2', eda_tiempo_e_sub00='31829d08', blend_comp='9e55b59d')


def md5(ruta, bloque=1 << 22):
    h = hashlib.md5()
    with open(ruta, 'rb') as f:
        for b in iter(lambda: f.read(bloque), b''):
            h.update(b)
    return h.hexdigest()


def ids_submission(sample_csv, tte):
    """Índices (ti, r, c) de cada fila de sample_submission.csv, como blend_comp.py L24-27, y la hora HH."""
    import pandas as pd
    s = pd.read_csv(sample_csv)
    p = s['id'].str.split('_', expand=True)
    ti = p[0].map({k: i for i, k in enumerate(tte)}).values
    assert not pd.isna(ti).any()
    r, c = p[1].astype(int).values, p[2].astype(int).values
    hh = s['id'].str[8:10].values
    return s['id'], ti.astype(int), r, c, hh


def ruta(base, rel):
    return Path(base) / Path(rel)
