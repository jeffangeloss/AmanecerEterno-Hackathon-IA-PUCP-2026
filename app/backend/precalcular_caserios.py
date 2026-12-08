"""Precalcula, una sola vez, el cuadro de 3 km y el dz de cada uno de los 18 caseríos y escribe app/backend/caserios.json.

Necesita data/static.npz de la competencia (el DEM), que no se redistribuye: el script lo lee y NO lo guarda. caserios.json solo lleva la fila
(0 a 69, fila 0 al sur), la columna (0 a 34) y dz en metros, junto al nombre, las coordenadas, la altitud del caserío y la fuente.
No lleva la altura del cuadro ni su diferencia con el caserío.

dz = altura del cuadro de 3 km elegido menos la orografía del GFS (estimada en cajas de 0,25°, rancha_indice.dz_orografia).
El cuadro elegido es, dentro de 3 x 3 cuadros alrededor del más cercano, el de altura más parecida a la del caserío.

Uso (desde la raíz del repo, en una máquina con data/static.npz):
    python app/backend/precalcular_caserios.py [--estaticos data/static.npz] [--salida app/backend/caserios.json]
"""
import argparse
import json
import sys
import unicodedata
from pathlib import Path

import numpy as np

APP = Path(__file__).resolve().parent
RAIZ = APP.parent.parent
sys.path.insert(0, str(APP))
import rancha_indice as RI  # noqa: E402

WIKI = 'Wikipedia, cuadro de información del distrito, consultado el 27-nov-2026; capital distrital, altitud referencial'
WIKI_MEDIA = 'Wikipedia, cuadro de información del distrito (media distrital), consultado el 27-nov-2026; altitud referencial'
OSM = 'OpenStreetMap (Nominatim), 5-dic-2026; altitud del DEM Copernicus de 90 m vía la API de elevación de Open-Meteo, no oficial'

# (nombre, lat, lon, altitud en m, fuente). Los 8 primeros salen de generar_alertas.py; el resto, de OpenStreetMap.
CASERIOS = [
    ('Huaraz', -9.5333, -77.5333, 3052, WIKI + ' (distrito)'),
    ('Olleros', -9.66697, -77.46587, 3336, WIKI + ' (distrito)'),
    ('Recuay', -9.7169, -77.4669, 3394, WIKI + ' (distrito)'),
    ('Cátac', -9.8, -77.4369, 3566, WIKI_MEDIA),
    ('Ticapampa', -9.75851, -77.44376, 3465, WIKI + ' (distrito)'),
    ('Chavín', -9.58865, -77.17719, 3137, WIKI_MEDIA + '; Chavín de Huántar'),
    ('Marcará', -9.32261, -77.60441, 2757, WIKI + ' (distrito)'),
    ('Yungay', -9.1393, -77.7455, 2458, WIKI + ' (distrito)'),
    ('Pisha', -9.222187, -77.924631, 3543, OSM + '; Pamparomás'),
    ('Huáscar', -9.1923691, -77.9812479, 3447, OSM + '; Pamparomás'),
    ('Nununga', -9.2267051, -77.9028929, 3758, OSM + '; Pamparomás'),
    ('Antaracá', -9.2190076, -77.9120102, 3554, OSM + '; Pamparomás'),
    ('Ocshapampa', -9.2201763, -77.9046444, 3627, OSM + '; Pamparomás'),
    ('Huarac Hurán', -9.2374559, -77.969082, 3581, OSM + '; Pamparomás'),
    ('Carachuco', -9.1907381, -77.9977566, 2899, OSM + '; Pamparomás'),
    ('Vicos', -9.3284958, -77.5533058, 3007, OSM + '; Marcará'),
    ('Huayllabamba', -8.5345307, -77.5670096, 3309, OSM + '; Sihuas, capital distrital como referencia'),
    ('Collahuasi', -9.6712367, -77.4860778, 3436, OSM.replace('5-dic-2026', '8-dic-2026') + '; Recuay'),
]


def identificador(nombre):
    s = unicodedata.normalize('NFKD', nombre).encode('ascii', 'ignore').decode()
    return s.lower().replace(' ', '_')


def main():
    ap = argparse.ArgumentParser(description='Cuadro de 3 km y dz de cada caserío')
    ap.add_argument('--estaticos', default=str(RAIZ / 'data' / 'static.npz'))
    ap.add_argument('--salida', default=str(APP / 'caserios.json'))
    a = ap.parse_args()

    st = np.load(a.estaticos)
    dem, wl, wo, gl, go = (st[k].astype(np.float64) for k in ('dem', 'wrf_lats', 'wrf_lons', 'gfs_lats', 'gfs_lons'))
    dz = RI.dz_orografia(dem, wl, wo, gl, go)
    print('dz medio del dominio: %.1f m' % dz.mean())

    salida = []
    for nombre, lat, lon, alt, fuente in CASERIOS:
        i0, j0 = RI.cuadro_mas_cercano(wl, wo, lat, lon)
        i, j = RI.elegir_cuadro(dem, wl, wo, lat, lon, alt)
        # Solo en pantalla, nunca en el archivo: dz del cuadro más cercano y del elegido
        print('%-13s cuadro más cercano (%2d,%2d) dz %6.0f m | elegido (%2d,%2d) dz %6.0f m' % (nombre, i0, j0, dz[i0, j0], i, j, dz[i, j]))
        salida.append({'id': identificador(nombre), 'nombre': nombre, 'lat': lat, 'lon': lon, 'altitud_m': alt,
                       'fila': int(i), 'col': int(j), 'dz_m': int(round(float(dz[i, j]))), 'fuente': fuente})
    Path(a.salida).write_text(json.dumps(salida, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('escrito', a.salida, len(salida), 'caseríos')


if __name__ == '__main__':
    main()
