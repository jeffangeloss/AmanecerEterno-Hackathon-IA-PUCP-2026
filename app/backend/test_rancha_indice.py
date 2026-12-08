"""Pruebas de rancha_indice.py y de la forma de rancha.json (tabla de Fry, regla de 30 BU o más, piso, mañana sugerida).
Solo usan numpy y pandas. Correr, desde la raíz del repo:
    python3 -I -m unittest discover -s app/backend -p "test_*.py"
    python3 app/backend/test_rancha_indice.py
"""
import json
import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import rancha_indice as RI  # noqa: E402


def horas_utc(n, inicio='2024-06-16 05:00'):
    """n horas UTC consecutivas; desde las 05 UTC es la hora 0 del día local de Perú."""
    import pandas as pd
    return [t.strftime('%Y%m%d%H') for t in pd.date_range(inicio, periods=n, freq='h')]


class TablaDeFry(unittest.TestCase):
    def test_tabla_completa(self):
        self.assertTrue(RI.comprobar_tabla())

    def test_tm_15_variedad_s(self):
        # 13-22 °C, S: 6 h = 0; 7-9 h = 5; 10-12 h = 6; 13-24 h = 7 (Fry, 1983; UC IPM Tabla 1)
        n = list(range(0, 25))
        bu = [RI.bu(h, 15.0, 'S') for h in n]
        self.assertEqual(bu[6], 0)
        self.assertEqual([bu[h] for h in (7, 8, 9)], [5, 5, 5])
        self.assertEqual([bu[h] for h in (10, 11, 12)], [6, 6, 6])
        self.assertEqual([bu[h] for h in range(13, 25)], [7] * 12)
        self.assertEqual(bu[0], 0)

    def test_otras_celdas(self):
        self.assertEqual((RI.bu(12, 5.0, 'S'), RI.bu(12, 5.0, 'MS'), RI.bu(12, 5.0, 'MR')), (1, 0, 0))
        self.assertEqual((RI.bu(9, 10.0, 'MR'), RI.bu(10, 10.0, 'MR'), RI.bu(16, 10.0, 'MR'), RI.bu(24, 10.0, 'MR')), (0, 1, 3, 3))
        self.assertEqual((RI.bu(24, 2.9, 'S'), RI.bu(24, 27.5, 'S'), RI.bu(0, 15.0, 'S')), (0, 0, 0))

    def test_bandas(self):
        esperado = ['<3', '3-7', '3-7', '8-12', '8-12', '13-22', '13-22', '23-27', '23-27', '>27']
        t = (2.99, 3.0, 7.5, 7.51, 12.5, 12.51, 22.5, 22.51, 27.0, 27.01)
        self.assertEqual([RI.nombre_banda(x) for x in t], esperado)


class DiaCipYConteo(unittest.TestCase):
    def test_dia_cip_empieza_a_las_13_locales(self):
        tt = horas_utc(48, '2024-06-16 18:00')        # 13:00 de Perú
        dias, inc = RI.ventanas(tt, h0=13)
        self.assertEqual([d for d, _ in dias], ['2024-06-16', '2024-06-17'])
        self.assertEqual(inc, {})
        self.assertEqual(list(dias[0][1]), list(range(24)))

    def test_bloques_incompletos_no_cuentan(self):
        tt = horas_utc(30, '2024-06-16 18:00')
        dias, inc = RI.ventanas(tt, h0=13)
        self.assertEqual(len(dias), 1)
        self.assertEqual(inc, {'2024-06-17': 6})

    def test_suma_de_horas_con_hr_85_y_tm_de_esas_horas(self):
        # 12 horas separadas con HR 90 a 5 °C y el resto seco: la suma cuenta 12 h aunque no sean seguidas -> 1 BU en S
        tt = horas_utc(24, '2024-06-16 18:00')
        RH = np.full((24, 1), 50.0)
        T = np.full((24, 1), 5.0)
        RH[0:6] = 90
        RH[8:14] = 90
        fechas, bu, n, Tm = RI.bu_horario(RH, T, tt, h0=13, thr=85, conteo='suma', tmed='humedas', cult='S')
        self.assertEqual((int(n[0, 0]), int(bu[0, 0])), (12, 1))
        self.assertAlmostEqual(float(Tm[0, 0]), 5.0)

    def test_umbral_85_incluye_85(self):
        tt = horas_utc(24, '2024-06-16 18:00')
        RH = np.full((24, 1), 85.0)
        T = np.full((24, 1), 15.0)
        _, bu, n, _ = RI.bu_horario(RH, T, tt, h0=13, thr=85, conteo='suma', tmed='humedas', cult='S')
        self.assertEqual((int(n[0, 0]), int(bu[0, 0])), (24, 7))


class ReglaDe30(unittest.TestCase):
    def test_exactamente_30_aplican(self):
        self.assertEqual(RI.aplicaciones([6, 6, 6, 6, 6, 0, 0], umbral=30), [4])

    def test_29_no_aplican(self):
        self.assertEqual(RI.aplicaciones([6, 6, 6, 6, 5, 0, 0], umbral=30), [])

    def test_minimo_de_dias(self):
        # 40 BU el primer día: no se puede aplicar antes del día 4 (5 días desde la aplicación supuesta del día -1)
        self.assertEqual(RI.aplicaciones([40, 0, 0, 0, 0, 0, 0], umbral=30), [4])
        self.assertEqual(RI.aplicaciones([40, 0, 0, 0, 0, 0, 0], umbral=30, min_dias=7), [6])

    def test_reinicio_tras_aplicar(self):
        self.assertEqual(RI.aplicaciones([40, 0, 0, 0, 0, 40, 0, 0, 0, 0, 0], umbral=30), [4, 9])
        # tras aplicar el acumulado vuelve a 0: 20 + 20 no suman si hubo aplicación en medio
        self.assertEqual(RI.aplicaciones([7, 7, 7, 7, 7, 7, 7, 7, 7, 7], umbral=30), [4, 9])

    def test_nunca_supera(self):
        self.assertEqual(RI.aplicaciones([1, 0, 2, 0], umbral=30), [])


class Suavizar(unittest.TestCase):
    def test_00utc_es_el_promedio_de_23_y_01(self):
        tt = horas_utc(5, '2024-06-16 22:00')          # 22, 23, 00, 01, 02 UTC
        X = np.array([1.0, 2.0, 100.0, 4.0, 5.0])[:, None]
        Y = RI.suavizar(X, tt)
        self.assertEqual(Y[2, 0], 3.0)
        self.assertEqual(list(Y[[0, 1, 3, 4], 0]), [1.0, 2.0, 4.0, 5.0])
        self.assertEqual(X[2, 0], 100.0)               # no modifica la entrada

    def test_sin_vecinos_no_cambia(self):
        tt = ['2024061622', '2024061700', '2024061702']
        X = np.array([1.0, 100.0, 5.0])[:, None]
        self.assertEqual(RI.suavizar(X, tt)[1, 0], 100.0)
        tt0 = ['2024061700', '2024061701']
        self.assertEqual(RI.suavizar(np.array([[100.0], [4.0]]), tt0)[0, 0], 100.0)


class Malla(unittest.TestCase):
    def test_bilineal_reproduce_un_plano_y_fila_0_es_sur(self):
        gl = np.round(np.arange(-7.25, -11.25 - 1e-9, -0.25), 2)       # fila 0 = norte
        go = np.round(np.arange(-79.0, -76.0 + 1e-9, 0.25), 2)
        wl = np.linspace(-11.0, -7.6, 70)                                # fila 0 = sur
        wo = np.linspace(-78.7, -76.4, 35)
        f = 2.0 * gl[:, None] + 3.0 * go[None, :]
        a = RI.hacer_a_malla(gl, go, wl, wo)
        g = a(f)
        esperado = 2.0 * wl[:, None] + 3.0 * wo[None, :]
        self.assertEqual(g.shape, (70, 35))
        self.assertLess(float(np.abs(g - esperado).max()), 1e-9)
        # con un eje delante de otras dimensiones
        h = a(np.stack([f, f + 1.0]))
        self.assertEqual(h.shape, (2, 70, 35))
        self.assertLess(float(np.abs(h[1] - esperado - 1.0).max()), 1e-9)


class GfsPorAltura(unittest.TestCase):
    def test_dz_negativo_sube_t_y_baja_rh(self):
        RH, T = np.array([80.0]), np.array([280.0])
        rh2, t2 = RI.gfs_altura(RH, T, np.array([-500.0]))
        self.assertAlmostEqual(float(t2[0]), 280.0 + 3.25, places=6)
        self.assertLess(float(rh2[0]), 80.0)
        self.assertGreaterEqual(float(rh2[0]), 0.0)

    def test_dz_cero_no_cambia(self):
        rh2, t2 = RI.gfs_altura(np.array([70.0]), np.array([283.0]), np.array([0.0]))
        self.assertAlmostEqual(float(rh2[0]), 70.0, places=6)
        self.assertAlmostEqual(float(t2[0]), 283.0, places=6)


class CuadroDelCaserio(unittest.TestCase):
    def test_elige_el_de_altura_mas_parecida_en_3x3(self):
        wl = np.linspace(-9.5, -9.4, 5)
        wo = np.linspace(-77.6, -77.5, 5)
        dem = np.full((5, 5), 4000.0)
        dem[2, 2] = 3500.0               # el más cercano
        dem[2, 3] = 3010.0               # vecino con altura casi igual a la del caserío
        dem[0, 0] = 3000.0               # fuera del 3 x 3: no cuenta
        i, j = RI.elegir_cuadro(dem, wl, wo, wl[2], wo[2], 3000)
        self.assertEqual((i, j), (2, 3))

    def test_borde_de_la_malla(self):
        wl = np.linspace(-9.5, -9.4, 5)
        wo = np.linspace(-77.6, -77.5, 5)
        dem = np.full((5, 5), 3000.0)
        i, j = RI.elegir_cuadro(dem, wl, wo, wl[0], wo[0], 3000)
        self.assertEqual((i, j), (0, 0))      # empate: gana el más cercano

    def test_orografia_plana_da_dz_cero(self):
        gl = np.round(np.arange(-7.25, -11.25 - 1e-9, -0.25), 2)
        go = np.round(np.arange(-79.0, -76.0 + 1e-9, 0.25), 2)
        wl = np.linspace(-11.0, -9.0, 70)
        wo = np.linspace(-78.7, -76.4, 35)
        dem = np.full((70, 35), 3200.0)
        dz = RI.dz_orografia(dem, wl, wo, gl, go)
        self.assertLess(float(np.abs(dz).max()), 1e-6)


class PisoYNiveles(unittest.TestCase):
    def test_modelo_y_gfs(self):
        r = RI.clasificar([7, 7, 7, 7, 7, 7, 7], [6, 6, 6, 6, 6, 6, 6])
        self.assertEqual((r['lo_marca'], r['nivel'], r['mensaje']), ('modelo_y_gfs', 'proteja', 'Proteja el cultivo'))
        self.assertEqual(r['idx_cruce'], 4)

    def test_solo_modelo(self):
        r = RI.clasificar([7, 7, 7, 7, 7, 7, 7], [1, 0, 0, 0, 0, 0, 0])
        self.assertEqual((r['lo_marca'], r['nivel'], r['mensaje']), ('solo_modelo', 'proteja', 'Proteja el cultivo'))

    def test_solo_gfs_nunca_apaga_el_aviso(self):
        r = RI.clasificar([0, 0, 0, 0, 0, 0, 0], [7, 7, 7, 7, 7, 7, 7])
        self.assertEqual((r['lo_marca'], r['nivel'], r['mensaje']),
                         ('solo_gfs', 'revise', 'Revise su chacra esta semana'))
        self.assertIsNone(r['idx_cruce'])

    def test_ninguno_atento_y_bajo(self):
        r = RI.clasificar([3, 3, 3, 3, 3, 3, 3], [0] * 7)             # 21 BU
        self.assertEqual((r['lo_marca'], r['nivel']), ('ninguno', 'atento'))
        r = RI.clasificar([3, 3, 3, 3, 3, 3, 1], [0] * 7)             # 19 BU
        self.assertEqual((r['lo_marca'], r['nivel']), ('ninguno', 'bajo'))
        r = RI.clasificar([4, 4, 4, 4, 4, 4, 3], [0] * 7)             # 27 BU
        self.assertEqual(r['nivel'], 'atento')
        r = RI.clasificar([0] * 7, [0] * 7)
        self.assertEqual(r['nivel'], 'bajo')

    def test_umbral_20_es_inclusivo(self):
        self.assertEqual(RI.clasificar([2, 2, 2, 2, 2, 2, 8], [0] * 7)['nivel'], 'atento')   # 20 BU

    def test_gfs_solo_con_30_exactos(self):
        r = RI.clasificar([0] * 7, [6, 6, 6, 6, 6, 0, 0])
        self.assertEqual(r['nivel'], 'revise')

    def test_menos_de_5_dias_el_acumulado_de_30_cuenta_como_cruce(self):
        # con la tabla de Fry un día da 7 BU como máximo (4 días = 28), así que se prueba con cifras sueltas
        self.assertEqual(RI.aplicaciones([10, 10, 10, 10]), [2])
        self.assertEqual(RI.aplicaciones([10, 10, 9, 0]), [])             # 29 BU
        self.assertEqual(RI.aplicaciones([10, 10, 9, 1]), [3])            # 30 BU exactos
        r = RI.clasificar([10, 10, 10, 10], [10, 10, 10, 10])
        self.assertEqual((r['lo_marca'], r['nivel'], r['idx_cruce']), ('modelo_y_gfs', 'proteja', 2))
        r = RI.clasificar([0, 0, 0, 0], [10, 10, 10, 10])
        self.assertEqual((r['lo_marca'], r['nivel']), ('solo_gfs', 'revise'))
        r = RI.clasificar([2, 2, 2, 2], [0] * 4)
        self.assertEqual(r['nivel'], 'bajo')

    def test_cubre_exige_inicio_y_final(self):
        t = ['2026120812', '2026120813', '2026120814']
        self.assertTrue(RI.cubre(t, '2026120812', '2026120814'))
        self.assertFalse(RI.cubre(t, '2026120811', '2026120814'))
        self.assertFalse(RI.cubre(t, '2026120812', '2026120815'))
        self.assertFalse(RI.cubre([], '2026120812', '2026120814'))

    def test_textos_sin_palabras_prohibidas(self):
        fuente = (AQUI / 'rancha_indice.py').read_text(encoding='utf-8').lower()
        self.assertNotIn('no fumigue', fuente)
        self.assertNotIn('brote', fuente)


def _horas_manana(dias_n=6, viento=1.0, lluvia=0.0):
    """Horas de Perú desde 13:00 del 2026-12-08 con viento y lluvia constantes."""
    ini = datetime(2026, 12, 8, 13)
    t = [ini + timedelta(hours=k) for k in range(24 * dias_n)]
    return t, np.full(len(t), viento), np.full(len(t), lluvia)


class MananaSugerida(unittest.TestCase):
    ahora = datetime(2026, 12, 8, 14)

    def test_primera_manana_buena(self):
        t, v, ll = _horas_manana()
        r = RI.manana_sugerida(t, v, ll, '2026-12-12', self.ahora)
        self.assertEqual(r, ('2026-12-09T06:00-05:00', 'sin_lluvia_ni_viento'))

    def test_salta_la_manana_con_lluvia_del_gfs(self):
        t, v, ll = _horas_manana()
        k = t.index(datetime(2026, 12, 9, 8))
        ll[k] = 1.0
        r = RI.manana_sugerida(t, v, ll, '2026-12-12', self.ahora)
        self.assertEqual(r, ('2026-12-10T06:00-05:00', 'sin_lluvia_ni_viento'))
        ll[k] = 0.9                                    # bajo 1 mm no cuenta
        self.assertEqual(RI.manana_sugerida(t, v, ll, '2026-12-12', self.ahora)[0], '2026-12-09T06:00-05:00')

    def test_ventana_de_lluvia_es_de_las_7_a_las_10(self):
        # Open-Meteo: precipitation de las 10:00 es la suma de 9 a 10; la de las 6:00 es de 5 a 6 (fuera de la mañana)
        t, v, ll = _horas_manana()
        ll[t.index(datetime(2026, 12, 9, 6))] = 5.0
        self.assertEqual(RI.manana_sugerida(t, v, ll, '2026-12-12', self.ahora)[0], '2026-12-09T06:00-05:00')
        ll[t.index(datetime(2026, 12, 9, 10))] = 1.0
        self.assertEqual(RI.manana_sugerida(t, v, ll, '2026-12-12', self.ahora)[0], '2026-12-10T06:00-05:00')

    def test_viento_se_mira_de_las_6_a_las_9(self):
        t, v, ll = _horas_manana()
        v[t.index(datetime(2026, 12, 9, 10))] = 9.0                  # fuera de la ventana de viento
        self.assertEqual(RI.manana_sugerida(t, v, ll, '2026-12-12', self.ahora)[0], '2026-12-09T06:00-05:00')
        v[t.index(datetime(2026, 12, 9, 6))] = 9.0
        self.assertEqual(RI.manana_sugerida(t, v, ll, '2026-12-12', self.ahora)[0], '2026-12-10T06:00-05:00')

    def test_salta_la_manana_con_viento_fuerte(self):
        t, v, ll = _horas_manana()
        v[t.index(datetime(2026, 12, 9, 7))] = 4.0     # 4 m/s no es menor que 4
        r = RI.manana_sugerida(t, v, ll, '2026-12-12', self.ahora)
        self.assertEqual(r[0], '2026-12-10T06:00-05:00')

    def test_sin_manana_buena_da_la_del_dia_del_cruce(self):
        t, v, ll = _horas_manana(viento=6.0)
        r = RI.manana_sugerida(t, v, ll, '2026-12-12', self.ahora)
        self.assertEqual(r, ('2026-12-12T06:00-05:00', 'dia_del_cruce'))

    def test_no_pasa_del_dia_del_cruce(self):
        t, v, ll = _horas_manana()
        for d in (9, 10, 11, 12):
            ll[[k for k, x in enumerate(t) if x.date().day == d and 7 <= x.hour <= 10]] = 5.0
        r = RI.manana_sugerida(t, v, ll, '2026-12-12', self.ahora)
        self.assertEqual(r, ('2026-12-12T06:00-05:00', 'dia_del_cruce'))

    def test_lluvia_desconocida_no_bloquea(self):
        t, v, _ = _horas_manana()
        ll = np.full(len(t), np.nan)
        self.assertEqual(RI.manana_sugerida(t, v, ll, '2026-12-12', self.ahora)[0], '2026-12-09T06:00-05:00')


class ParteTexto(unittest.TestCase):
    def test_remite_a_etiqueta_y_senasa_sin_dosis(self):
        for nivel in ('proteja', 'revise', 'atento', 'bajo'):
            t = RI.parte_texto('Carachuco', nivel, bu_modelo=33, fecha_cruce='2026-12-12',
                               manana='2026-12-11T06:00-05:00', motivo='sin_lluvia_ni_viento')
            self.assertIn('SENASA', t, nivel)
            self.assertIn('etiqueta', t, nivel)
            self.assertNotRegex(t.lower(), r'\b\d+\s*(ml|l|g|kg|cc)\b', nivel)
            self.assertNotIn('brote', t.lower())
            self.assertNotIn('no fumigue', t.lower())
            self.assertIn('Carachuco', t)


    def test_revise_nombra_el_dia_del_gfs(self):
        t = RI.parte_texto('Huáscar', 'revise', bu_modelo=10, bu_gfs=33, fecha_gfs='2026-12-10')
        self.assertIn('Solo el pronóstico general del GFS, de 27 km, llega a las 30 unidades de tizón (BU) hacia el jueves 10 de diciembre; '
                      'nuestro modelo de 3 km no lo ve, pero por precaución recorra su papa esta semana.', t)
        self.assertIn('revise su chacra esta semana', t)
        s = RI.parte_texto('Huáscar', 'revise', bu_modelo=10, bu_gfs=33)
        self.assertNotIn('hacia el', s)
        self.assertIn('llega a las 30 unidades de tizón (BU); nuestro modelo de 3 km no lo ve', s)

    def test_frases_nuevas_de_proteja_y_atento(self):
        p = RI.parte_texto('Huáscar', 'proteja', bu_modelo=33, fecha_cruce='2026-12-12')
        self.assertIn('varios días con muchas horas húmedas, que favorecen la rancha. Se llegaría a las 30', p)
        a = RI.parte_texto('Huáscar', 'atento', bu_modelo=25)
        self.assertIn('Vuelva a mirar el aviso cuando se actualice.', a)
        self.assertNotIn('mañana', a)

    def test_ningun_parte_dice_noches_y_mananas(self):
        for nivel in ('proteja', 'revise', 'atento', 'bajo'):
            t = RI.parte_texto('Huáscar', nivel, bu_modelo=33, fecha_cruce='2026-12-12', fecha_gfs='2026-12-10')
            self.assertNotIn('noches y mañanas', t, nivel)

    def test_bajo_con_gfs_cerca_nombra_las_dos_cifras(self):
        t = RI.parte_texto('Huáscar', 'bajo', bu_modelo=19, bu_gfs=28)
        self.assertIn('El modelo suma 19 unidades de tizón (BU), bajo las 30 que piden proteger; el GFS de 27 km suma 28.', t)
        self.assertNotIn('lejos', t)
        t = RI.parte_texto('Huáscar', 'atento', bu_modelo=25, bu_gfs=28)
        self.assertIn('el GFS de 27 km suma 28.', t)
        self.assertNotIn('lejos', t)
        # con el GFS bajo de 20 queda el texto de siempre
        self.assertIn('lejos de las 30', RI.parte_texto('Huáscar', 'bajo', bu_modelo=5, bu_gfs=12))
        self.assertIn('lejos de las 30', RI.parte_texto('Huáscar', 'bajo', bu_modelo=5))

    def test_una_unidad_en_singular_y_sin_decir_semana_con_pocos_dias(self):
        t = RI.parte_texto('Huáscar', 'bajo', bu_modelo=1)
        self.assertIn('La semana suma 1 unidad de tizón (BU), lejos', t)
        self.assertNotIn('1 unidades', t)
        t = RI.parte_texto('Huáscar', 'atento', bu_modelo=1, n_dias=3)
        self.assertIn('En estos 3 días el modelo suma 1 unidad de tizón (BU), todavía', t)
        self.assertNotIn('semana', t)
        self.assertIn('suma 2 unidades de tizón (BU)', RI.parte_texto('Huáscar', 'bajo', bu_modelo=2, n_dias=2))
        self.assertIn('El modelo suma 1 unidad de tizón (BU), bajo', RI.parte_texto('Huáscar', 'bajo', bu_modelo=1, bu_gfs=28))

    def test_fecha_en_castellano(self):
        self.assertEqual(RI.fecha_texto('2026-12-11'), 'viernes 11 de diciembre')


class FormaDelJson(unittest.TestCase):
    """rancha_ejemplo.json y la salida real comparten las mismas claves."""

    def test_ejemplo_tiene_las_claves_del_esquema(self):
        d = json.loads((AQUI / 'formato' / 'rancha_ejemplo.json').read_text(encoding='utf-8'))
        self.assertEqual(d['version'], 1)
        self.assertEqual(set(d['mapas']), {'modelo', 'gfs', 'aplicaciones_modelo', 'aplicaciones_gfs'})
        for c in d['caserios']:
            self.assertEqual(set(c), set(RI.CLAVES_CASERIO))
            self.assertEqual(set(c['dias'][0]), {'fecha', 'modelo', 'gfs', 'gfs_altura'})
            self.assertEqual(set(c['dias'][0]['modelo']), {'horas_humedas', 't_media_c', 'bu'})
            self.assertEqual(set(c['horas'][0]), {'t_peru', 'rh_pct', 't_c', 'viento_ms', 'lluvia_gfs_mm'})
        self.assertEqual(set(d['meta']), set(RI.CLAVES_META))

    def test_caserios_json(self):
        c = json.loads((AQUI / 'caserios.json').read_text(encoding='utf-8'))
        self.assertEqual(len(c), 18)
        self.assertTrue(all(0 <= x['fila'] < 70 and 0 <= x['col'] < 35 and 'dz_m' in x for x in c))
        # nunca el DEM: ni la altura del cuadro ni su diferencia con el caserío
        for x in c:
            self.assertFalse({'dem', 'dem_m', 'altura_cuadro_m', 'dif_altura_m'} & set(x))


class DocumentoSintetico(unittest.TestCase):
    """armar_documento con datos inventados: mismas claves que rancha_ejemplo.json y los cuatro niveles."""

    def test_claves_y_niveles(self):
        import rancha as RA
        ejemplo = json.loads((AQUI / 'formato' / 'rancha_ejemplo.json').read_text(encoding='utf-8'))
        s0 = datetime(2026, 12, 8, 18)
        tt = RA.horas_de(s0, 168)
        n = len(tt)
        P = np.zeros((n, 70, 35, 4), np.float32)
        P[..., 0], P[..., 1], P[..., 2] = 40.0, 285.0, 1.0           # seco y fresco, viento 1 m/s
        G = P.copy()
        P[:, 10, 10, 0] = 95.0                                        # cuadro (10, 10): húmedo todo el tiempo en el modelo y el GFS
        G[:, 10, 10, 0] = 95.0
        P[:, 20, 20, 0] = 95.0                                        # cuadro (20, 20): solo el modelo
        G[:, 30, 30, 0] = 95.0                                        # cuadro (30, 30): solo el GFS
        P[:, 40, 5, 0] = 95.0
        P[:, 40, 5, 1] = 302.0                                        # más de 27 °C: 0 BU; ni el modelo ni el GFS marcan
        cas = [{'id': 'a', 'nombre': 'A', 'lat': -9.1, 'lon': -77.1, 'altitud_m': 3000, 'fila': 10, 'col': 10, 'dz_m': -300},
               {'id': 'b', 'nombre': 'B', 'lat': -9.2, 'lon': -77.2, 'altitud_m': 3100, 'fila': 20, 'col': 20, 'dz_m': 100},
               {'id': 'c', 'nombre': 'C', 'lat': -9.3, 'lon': -77.3, 'altitud_m': 3200, 'fila': 30, 'col': 30, 'dz_m': 0},
               {'id': 'd', 'nombre': 'D', 'lat': -9.4, 'lon': -77.4, 'altitud_m': 3300, 'fila': 40, 'col': 5, 'dz_m': 0}]
        lluvia = np.zeros((n, 4))
        doc = RA.armar_documento(P, G, tt, cas, np.linspace(-11, -8.6, 70), np.linspace(-78.7, -76.4, 35), lluvia,
                                 datetime(2026, 12, 8, 20), '2026-12-08T12:00:00Z', [])
        self.assertEqual(list(doc), [k for k in ejemplo if k != '_nota'])
        self.assertEqual(tuple(doc['meta']), RI.CLAVES_META)
        self.assertEqual(doc['dias'][0], '2026-12-08')
        self.assertEqual(len(doc['dias']), 7)
        self.assertEqual((len(doc['mapas']['modelo']), len(doc['mapas']['modelo'][0]), len(doc['mapas']['modelo'][0][0])), (7, 70, 35))
        for c in doc['caserios']:
            self.assertEqual(tuple(c), RI.CLAVES_CASERIO)
            self.assertEqual(set(c['dias'][0]), {'fecha', 'modelo', 'gfs', 'gfs_altura'})
            self.assertEqual(len(c['horas']), 168)
            self.assertEqual(set(c['horas'][0]), {'t_peru', 'rh_pct', 't_c', 'viento_ms', 'lluvia_gfs_mm'})
        self.assertEqual(doc['caserios'][0]['horas'][0]['t_peru'], '2026-12-08T13:00-05:00')
        a, b, c, d = doc['caserios']
        self.assertEqual((a['nivel'], a['lo_marca']), ('proteja', 'modelo_y_gfs'))
        self.assertEqual((b['nivel'], b['lo_marca']), ('proteja', 'solo_modelo'))
        self.assertEqual((c['nivel'], c['lo_marca']), ('revise', 'solo_gfs'))
        self.assertEqual((d['nivel'], d['lo_marca']), ('bajo', 'ninguno'))
        self.assertEqual(a['manana_motivo'], 'sin_lluvia_ni_viento')
        self.assertTrue(a['manana_sugerida'].startswith('2026-12-09T06:00'))
        self.assertIsNone(c['manana_sugerida'])
        self.assertEqual(a['orden_bu_modelo'], 1)
        self.assertEqual(len(json.dumps(doc)) < 3_000_000, True)
        for x in doc['caserios']:
            self.assertIn('SENASA', x['parte_texto'])


    def test_cuatro_dias_no_llegan_a_proteja_y_avisan_que_el_tope_es_7_por_dias(self):
        import rancha as RA
        s0 = datetime(2026, 12, 8, 18)
        tt = RA.horas_de(s0, 96)
        n = len(tt)
        P = np.zeros((n, 70, 35, 4), np.float32)
        P[..., 0], P[..., 1], P[..., 2] = 40.0, 285.0, 1.0
        G = P.copy()
        P[:, 10, 10, 0] = 95.0
        G[:, 10, 10, 0] = 95.0
        G[:, 30, 30, 0] = 95.0
        cas = [{'id': 'a', 'nombre': 'A', 'lat': -9.1, 'lon': -77.1, 'altitud_m': 3000, 'fila': 10, 'col': 10, 'dz_m': 0},
               {'id': 'c', 'nombre': 'C', 'lat': -9.3, 'lon': -77.3, 'altitud_m': 3200, 'fila': 30, 'col': 30, 'dz_m': 0}]
        doc = RA.armar_documento(P, G, tt, cas, np.linspace(-11, -8.6, 70), np.linspace(-78.7, -76.4, 35), np.zeros((n, 2)),
                                 datetime(2026, 12, 8, 20), None, [])
        self.assertEqual(len(doc['dias']), 4)
        a, c = doc['caserios']
        self.assertEqual((a['nivel'], a['lo_marca']), ('atento', 'ninguno'))      # 4 días de 6 BU = 24 BU
        self.assertEqual((c['nivel'], c['lo_marca']), ('bajo', 'ninguno'))
        self.assertIn('el GFS de 27 km suma 24.', c['parte_texto'])
        self.assertTrue(any('menos de 5' in v and '7·4 BU' in v and 'no puede llegar a 30' in v and 'Proteja y Revise' in v
                            for v in doc['meta']['avisos']), doc['meta']['avisos'])
        self.assertEqual(tuple(doc['meta']), RI.CLAVES_META)


class CacheDelGfs(unittest.TestCase):
    def test_cache_vieja_que_no_cubre_se_vuelve_a_bajar(self):
        import rancha as RA
        s0 = datetime(2026, 12, 8, 18)
        ahora = datetime(2026, 12, 8, 20)
        llamadas = []

        def falso(forecast_hours, past_hours, cache_path, cache_max_age_h):
            llamadas.append(cache_max_age_h)
            if cache_max_age_h > 0:                                  # caché de ayer: corta el 7.º día
                ini = s0 - timedelta(hours=6)
                n = 24 * 6 + 12
            else:
                ini = s0 - timedelta(hours=6)
                n = 24 * 7 + 12
            tt = RA.horas_de(ini, n)
            return np.zeros((n, 17, 13, 4), np.float32), np.array(tt)
        original = RA.get_gfs_forecast
        RA.get_gfs_forecast = falso
        try:
            X, times, past, fh = RA.bajar_gfs(s0, 7, ahora)
        finally:
            RA.get_gfs_forecast = original
        self.assertEqual(llamadas, [1.0, 0.0])
        self.assertEqual(RA.dias_completos(times, s0, 7), 7)
        self.assertGreaterEqual(times[-1], (s0 + timedelta(hours=24 * 7 + 5)).strftime('%Y%m%d%H'))

    def test_cache_con_7_dias_completos_pero_sin_las_6_h_finales_se_vuelve_a_bajar(self):
        import rancha as RA
        s0 = datetime(2026, 12, 8, 18)
        llamadas = []

        def falso(forecast_hours, past_hours, cache_path, cache_max_age_h):
            llamadas.append(cache_max_age_h)
            n = 6 + 24 * 7 if cache_max_age_h > 0 else 6 + 24 * 7 + 6      # la caché termina en s0 + 167 h
            tt = RA.horas_de(s0 - timedelta(hours=6), n)
            return np.zeros((n, 17, 13, 4), np.float32), np.array(tt)
        original = RA.get_gfs_forecast
        RA.get_gfs_forecast = falso
        try:
            X, times, past, fh = RA.bajar_gfs(s0, 7, datetime(2026, 12, 8, 20))
        finally:
            RA.get_gfs_forecast = original
        self.assertEqual(llamadas, [1.0, 0.0])
        self.assertEqual(times[-1], (s0 + timedelta(hours=24 * 7 + 5)).strftime('%Y%m%d%H'))


if __name__ == '__main__':
    res = unittest.main(exit=False, verbosity=1).result
    if res.wasSuccessful():
        print('TODAS LAS PRUEBAS OK')
    sys.exit(0 if res.wasSuccessful() else 1)
