"""Índice de rancha cip_85 y piso de seguridad de «Rancha al día». Solo numpy y pandas, sin lecturas de archivos.

Qué hace
  - Unidades de tizón (BU, blight units) por día con la tabla de Fry et al. (1983), en la versión de la Tabla 1 del modelo 3 de UC IPM
    (https://ipm.ucanr.edu/DISEASE/DATABASE/potatolateblight.html), contrastada celda por celda con el cálculo del CIP (Centro Internacional de la Papa).
    El PDF de Fry (1983) no se leyó; la licencia del código del CIP para reimplementarlo no está verificada.
  - Día cip_85: de 13:00 a 12:59 hora de Perú (18 a 17:59 UTC), solo bloques completos de 24 h. n es la suma de horas con humedad relativa de
    85 % o más y Tm la temperatura media de esas horas. Variedad susceptible (S), umbral de 30 BU o más, mínimo de 5 días entre aplicaciones.
  - Piso de seguridad: el modelo nunca apaga un aviso del GFS tal cual (el GFS es el pronóstico global de 27 km).
  - Interpolación bilineal del GFS a la malla de 3 km, GFS corregido por altura, suavizado de las 7 p. m. (00 UTC), elección del cuadro de 3 km de
    cada caserío, mañana sugerida y texto del parte.

Convenciones: tiempos 'YYYYMMDDHH' en UTC, hora de Perú = UTC - 5, X del GFS con fila 0 al norte, malla de 3 km con fila 0 al sur.
"""
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------------------------------------------------------------------------
# Tabla de Fry (1983) / UC IPM
# ---------------------------------------------------------------------------------------------------------------------------------------------
# Celda de la fuente = horas de humedad que dan las unidades de la columna; en la columna 0 la cifra es el máximo de horas con 0 unidades.
# S = susceptible, MS = moderadamente susceptible, MR = moderadamente resistente.
TABLA = """
| >27 | S | 24 | - | - | - | - | - | - | - |
| >27 | MS | 24 | - | - | - | - | - | - | - |
| >27 | MR | 24 | - | - | - | - | - | - | - |
| 23-27 | S | 6 | 7-9 | 10-12 | 13-15 | 16-18 | 19-24 | - | - |
| 23-27 | MS | 9 | 10-18 | 19-24 | - | - | - | - | - |
| 23-27 | MR | 15 | 16-24 | - | - | - | - | - | - |
| 13-22 | S | 6 | - | - | - | - | 7-9 | 10-12 | 13-24 |
| 13-22 | MS | 6 | 7 | 8 | 9 | 10 | 11-12 | 13-24 | - |
| 13-22 | MR | 6 | 7 | 8 | 9 | 10-12 | 13-24 | - | - |
| 8-12 | S | 6 | 7 | 8-9 | 10 | 11-12 | 13-15 | 16-24 | - |
| 8-12 | MS | 6 | 7-9 | 10-12 | 13-15 | 16-18 | 19-24 | - | - |
| 8-12 | MR | 9 | 10-12 | 13-15 | 16-24 | - | - | - | - |
| 3-7 | S | 9 | 10-12 | 13-15 | 16-18 | 19-24 | - | - | - |
| 3-7 | MS | 12 | 13-24 | - | - | - | - | - | - |
| 3-7 | MR | 18 | 19-24 | - | - | - | - | - | - |
| <3 | S | 24 | - | - | - | - | - | - | - |
| <3 | MS | 24 | - | - | - | - | - | - | - |
| <3 | MR | 24 | - | - | - | - | - | - | - |
"""
BANDAS = ['>27', '23-27', '13-22', '8-12', '3-7', '<3']
CULTIVARES = ('S', 'MS', 'MR')
UMBRAL_BU = 30                    # variedad S: 30 BU o más desde el primer día del pronóstico, suponiendo una aplicación el día anterior
UMBRAL_ATENTO_BU = 20             # umbral propio del equipo para el nivel «atento»
MIN_DIAS_ENTRE_APLICACIONES = 5   # UC IPM; el código del CIP usa 7
H0_CIP = 13                       # el día cip_85 empieza a las 13:00 hora de Perú
UMBRAL_HR = 85                    # horas con humedad relativa de 85 % o más
UTC_A_PERU_H = 5


def _parsear():
    filas = {}
    for ln in TABLA.strip().splitlines():
        c = [x.strip() for x in ln.strip().strip('|').split('|')]
        banda, cult, celdas = c[0], c[1], c[2:]
        assert len(celdas) == 8, ln
        filas[(banda, cult)] = celdas
    return filas


def _lut(celdas):
    """Horas 0..24 -> unidades. Columna 0: h <= cifra da 0. Otras columnas: 'a-b' o 'a'."""
    lut = np.full(25, -1, int)
    lut[:int(celdas[0]) + 1] = 0
    for u in range(1, 8):
        c = celdas[u]
        if c == '-':
            continue
        a, b = (int(x) for x in c.split('-')) if '-' in c else (int(c), int(c))
        assert (lut[a:b + 1] == -1).all(), ('solape', celdas, u)
        lut[a:b + 1] = u
    return lut


LUT = {k: _lut(v) for k, v in _parsear().items()}


def comprobar_tabla():
    """Cada fila cubre 0..24 horas sin huecos ni solapes y más horas nunca dan menos unidades."""
    assert len(LUT) == 18
    for k, lut in LUT.items():
        assert (lut >= 0).all(), ('hueco', k, lut)
        assert (np.diff(lut) >= 0).all(), ('no monótona', k, lut)
    return True


def indice_banda(Tm):
    """T media (°C) -> índice en BANDAS. Bandas continuas del CIP: [3, 7.5], (7.5, 12.5], (12.5, 22.5], (22.5, 27]. NaN cae en '8-12' (no se usa: n = 0)."""
    Tm = np.nan_to_num(np.asarray(Tm, float), nan=10.0)
    return np.select([Tm > 27, Tm > 22.5, Tm > 12.5, Tm > 7.5, Tm >= 3], [0, 1, 2, 3, 4], default=5)


def nombre_banda(t):
    return BANDAS[int(indice_banda(t))]


def bu(horas, Tm, cult='S'):
    """BU de un día: horas de humedad (0..24) y T media (°C) -> unidades 0..7. Vectorizado."""
    h = np.clip(np.asarray(horas, int), 0, 24)
    b = indice_banda(Tm)
    tab = np.stack([LUT[(bn, cult)] for bn in BANDAS])            # (6, 25)
    r = tab[b, h]
    return int(r) if r.ndim == 0 else r


def ventanas(tt, h0=H0_CIP):
    """Bloques de 24 h completos que empiezan a las h0 horas locales de Perú (13 = día del CIP).
    Devuelve [(fecha local del inicio 'YYYY-MM-DD', índices ordenados)] y los incompletos {fecha: n horas}."""
    ts = pd.to_datetime(list(tt), format='%Y%m%d%H')
    loc = ts - pd.Timedelta(hours=UTC_A_PERU_H + h0)
    dia = loc.floor('D')
    out, inc = [], {}
    for d in sorted(set(dia)):
        idx = np.nonzero(dia.values == np.datetime64(d))[0]
        if len(idx) == 24:
            idx = idx[np.argsort(loc.values[idx])]
            assert (np.diff(loc.values[idx]).astype('timedelta64[h]').astype(int) == 1).all()
            out.append((str(pd.Timestamp(d).date()), idx))
        else:
            inc[str(pd.Timestamp(d).date())] = int(len(idx))
    return out, inc


def conteo_dia(RH, T, thr=UMBRAL_HR):
    """RH, T (°C): (nd, 24, ...). n = suma de horas con RH >= thr; Tm = media de T de esas horas (NaN si n = 0)."""
    c = RH >= thr
    n = c.sum(1)
    Tm = np.where(n > 0, (T * c).sum(1) / np.maximum(n, 1), np.nan)
    return n, Tm


def bu_horario(RH, T, tt, h0=H0_CIP, thr=UMBRAL_HR, conteo='suma', tmed='humedas', cult='S'):
    """RH (%) y T (°C) horarios (nh, ...) con tiempos tt (nh) -> fechas, BU (nd, ...), n (nd, ...), Tm (nd, ...). Solo bloques completos.
    Los argumentos conteo y tmed quedan fijos en la regla de cip_85 (suma de horas y T media de las horas húmedas)."""
    assert conteo == 'suma' and tmed == 'humedas', 'cip_85 usa la suma de horas y la T media de las horas húmedas'
    dias, _ = ventanas(tt, h0)
    if not dias:
        raise ValueError('no hay ningún bloque completo de 24 h entre %s y %s' % (tt[0], tt[-1]))
    ids = np.stack([ix for _, ix in dias])                      # (nd, 24)
    n, Tm = conteo_dia(np.asarray(RH)[ids], np.asarray(T)[ids], thr)
    return [d for d, _ in dias], bu(n, np.where(n > 0, Tm, 10.0), cult), n, Tm


def cubre(times, desde, hasta):
    """True si la serie horaria times ('YYYYMMDDHH' en UTC, ordenada) empieza en desde o antes y termina en hasta o después.
    Sirve para aceptar una caché del GFS solo si cubre lo pedido."""
    times = [str(t) for t in times]
    return bool(times) and times[0] <= str(desde) and times[-1] >= str(hasta)


def aplicaciones(bu_dia, umbral=UMBRAL_BU, min_dias=MIN_DIAS_ENTRE_APLICACIONES):
    """Índices de día con aplicación recomendada: pasaron min_dias desde la anterior y las BU acumuladas llegan a umbral o más.
    Se supone una aplicación el día previo al primero. Tras aplicar, el acumulado vuelve a 0.
    Con menos de min_dias días no cabe la regla de los días entre aplicaciones: cuenta el primer día en que el acumulado llega al umbral."""
    if len(bu_dia) < min_dias:
        acum = 0
        for d, v in enumerate(bu_dia):
            acum += int(v)
            if acum >= umbral:
                return [d]
        return []
    last, acum, out = -1, 0, []
    for d, v in enumerate(bu_dia):
        acum += int(v)
        if d - last >= min_dias and acum >= umbral:
            out.append(d)
            last, acum = d, 0
    return out


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Malla de 3 km, GFS corregido por altura, suavizado de las 7 p. m.
# ---------------------------------------------------------------------------------------------------------------------------------------------
def _pesos(g, w):
    i0 = np.clip(np.searchsorted(g, w) - 1, 0, len(g) - 2)
    return i0, (w - g[i0]) / (g[i0 + 1] - g[i0])


def hacer_a_malla(gfs_lats, gfs_lons, wrf_lats, wrf_lons):
    """Devuelve a_malla(F): F (..., 17, 13) con fila 0 al norte -> (..., 70, 35) con fila 0 al sur, interpolación bilineal.
    Las latitudes y longitudes salen de models/final/estaticos.npz."""
    gl, go = np.asarray(gfs_lats, float), np.asarray(gfs_lons, float)
    norte_primero = gl[0] > gl[-1]
    ia, wa = _pesos(gl[::-1] if norte_primero else gl, np.asarray(wrf_lats, float))
    ib, wb = _pesos(go, np.asarray(wrf_lons, float))

    def a_malla(F):
        F = np.asarray(F, np.float64)
        if norte_primero:
            F = F[..., ::-1, :]
        Fa = F[..., ia, :] * (1 - wa)[:, None] + F[..., ia + 1, :] * wa[:, None]
        return Fa[..., ib] * (1 - wb) + Fa[..., ib + 1] * wb
    return a_malla


def _es(Tc):
    return 6.112 * np.exp(17.67 * Tc / (Tc + 243.5))


def gfs_altura(RH, T, dz):
    """GFS corregido por altura. T en K, dz en m (altura del cuadro de 3 km menos la del GFS). T baja 6,5 K por km de diferencia;
    la humedad específica queda constante (e2/e1 = p2/p1, con p2/p1 = (T2/T1)^5,2559). Devuelve (RH %, T K)."""
    T = np.asarray(T, np.float64)
    T2 = T - 0.0065 * np.asarray(dz, np.float64)
    pr = (T2 / T) ** 5.2559
    RH2 = np.clip(np.asarray(RH, np.float64) * _es(T - 273.15) / _es(T2 - 273.15) * pr, 0, 100)
    return RH2, T2


def suavizar(X, tt):
    """Reemplaza cada fila de las 00 UTC (7 p. m. de Perú) por el promedio de las 23 y las 01 UTC, si ambas existen. No modifica X."""
    ts = pd.to_datetime(list(tt), format='%Y%m%d%H')
    h = ts.hour.values
    dh = np.diff(ts.values).astype('timedelta64[h]').astype(int)
    X2 = np.array(X, copy=True)
    for i in np.nonzero(h == 0)[0]:
        if 0 < i < len(tt) - 1 and dh[i - 1] == 1 and dh[i] == 1:
            X2[i] = 0.5 * (X[i - 1] + X[i + 1])
    return X2


def _mat_interp(src, dst):
    o = np.argsort(src)
    s = src[o]
    M = np.zeros((len(dst), len(src)))
    for k in range(len(src)):
        e = np.zeros(len(src))
        e[k] = 1
        M[:, o[k]] = np.interp(dst, s, e)
    return M


def dz_orografia(dem, wrf_lats, wrf_lons, gfs_lats, gfs_lons):
    """dz (70, 35) = altura del cuadro de 3 km menos la orografía del GFS. La orografía del GFS se estima como la media del DEM en cajas de 0,25°
    (celdas con menos de la mitad de cobertura se rellenan con la válida más cercana) e interpolada a la malla. Solo para precalcular_caserios.py."""
    dem = np.asarray(dem, float)
    wlat, wlon = np.asarray(wrf_lats, float), np.asarray(wrf_lons, float)
    glat, glon = np.asarray(gfs_lats, float), np.asarray(gfs_lons, float)
    Ly, Lx = _mat_interp(glat, wlat), _mat_interp(glon, wlon)
    ng, mg = len(glat), len(glon)
    cnt = np.zeros((ng, mg))
    zc = np.full((ng, mg), np.nan)
    for i in range(ng):
        for j in range(mg):
            m = (np.abs(wlat[:, None] - glat[i]) < 0.125) & (np.abs(wlon[None, :] - glon[j]) < 0.125)
            cnt[i, j] = m.sum()
            if m.any():
                zc[i, j] = dem[m].mean()
    valido = cnt >= 0.5 * cnt.max()
    vi = np.argwhere(valido)
    zfill = zc.copy()
    for i in range(ng):
        for j in range(mg):
            if not valido[i, j]:
                a, b = vi[np.argmin(np.abs(vi[:, 0] - i) ** 2 + np.abs(vi[:, 1] - j) ** 2)]
                zfill[i, j] = zc[a, b]
    zg = np.einsum('ya,ab,xb->yx', Ly, zfill, Lx)
    return dem - zg


def cuadro_mas_cercano(wrf_lats, wrf_lons, lat, lon):
    return int(np.argmin(np.abs(np.asarray(wrf_lats) - lat))), int(np.argmin(np.abs(np.asarray(wrf_lons) - lon)))


def elegir_cuadro(dem, wrf_lats, wrf_lons, lat, lon, altitud_m):
    """Dentro de 3 x 3 cuadros alrededor del más cercano, el de altura más parecida a la del caserío (empate: el más cercano)."""
    i0, j0 = cuadro_mas_cercano(wrf_lats, wrf_lons, lat, lon)
    mejor = None
    for i in range(max(0, i0 - 1), min(dem.shape[0], i0 + 2)):
        for j in range(max(0, j0 - 1), min(dem.shape[1], j0 + 2)):
            dist = (wrf_lats[i] - lat) ** 2 + (wrf_lons[j] - lon) ** 2
            clave = (round(abs(float(dem[i, j]) - altitud_m), 6), dist)
            if mejor is None or clave < mejor[0]:
                mejor = (clave, i, j)
    return mejor[1], mejor[2]


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Piso de seguridad y niveles
# ---------------------------------------------------------------------------------------------------------------------------------------------
MENSAJES = {
    'proteja': 'Proteja el cultivo',
    'revise': 'Revise su chacra esta semana',
    'atento': 'Esté atento al cultivo',
    'bajo': 'Riesgo bajo por ahora',
}
NIVELES = [
    {'id': 'proteja', 'mensaje': MENSAJES['proteja'], 'regla': 'el modelo acumula 30 BU o más, con o sin el GFS'},
    {'id': 'revise', 'mensaje': MENSAJES['revise'], 'regla': 'solo el GFS tal cual acumula 30 BU o más'},
    {'id': 'atento', 'mensaje': MENSAJES['atento'], 'regla': 'el modelo acumula de 20 a 29 BU (umbral 20 propio del equipo)'},
    {'id': 'bajo', 'mensaje': MENSAJES['bajo'], 'regla': 'el modelo acumula menos de 20 BU'},
]


def clasificar(bu_modelo, bu_gfs, umbral=UMBRAL_BU, umbral_atento=UMBRAL_ATENTO_BU, min_dias=MIN_DIAS_ENTRE_APLICACIONES):
    """Piso de seguridad por caserío. bu_modelo y bu_gfs son las BU por día del modelo y del GFS tal cual.
    El modelo nunca apaga un aviso del GFS: si solo el GFS llega a 30 BU, el nivel es «revise»."""
    ap_m = aplicaciones(bu_modelo, umbral, min_dias)
    ap_g = aplicaciones(bu_gfs, umbral, min_dias)
    if ap_m and ap_g:
        marca = 'modelo_y_gfs'
    elif ap_m:
        marca = 'solo_modelo'
    elif ap_g:
        marca = 'solo_gfs'
    else:
        marca = 'ninguno'
    total = int(sum(int(v) for v in bu_modelo))
    if ap_m:
        nivel = 'proteja'
    elif ap_g:
        nivel = 'revise'
    elif total >= umbral_atento:
        nivel = 'atento'
    else:
        nivel = 'bajo'
    return {'lo_marca': marca, 'nivel': nivel, 'mensaje': MENSAJES[nivel], 'ap_modelo': ap_m, 'ap_gfs': ap_g,
            'idx_cruce': ap_m[0] if ap_m else None, 'bu_total_modelo': total}


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Mañana sugerida y parte de texto
# ---------------------------------------------------------------------------------------------------------------------------------------------
MANANA_HORAS = (6, 7, 8, 9)       # de 6 a 10 a. m. de Perú: el viento se mira en estas horas (valor instantáneo)
LLUVIA_HORAS = (7, 8, 9, 10)      # la lluvia de Open-Meteo es la suma de la hora anterior: la de 7 a 10 cubre de 6 a 10 a. m.
LLUVIA_MAX_MM = 1.0               # lluvia horaria del GFS de 1 mm o más descarta la mañana
VIENTO_MAX_MS = 4.0               # viento del modelo de 4 m/s o más descarta la mañana


def _iso_peru(dt):
    return dt.strftime('%Y-%m-%dT%H:%M-05:00')


def manana_sugerida(t_peru, viento, lluvia, fecha_limite, ahora_peru):
    """Primera mañana (6 a 10 a. m. de Perú) sin lluvia del GFS de 1 mm o más (horas 7 a 10, porque la lluvia horaria es la suma de la hora anterior)
    y con viento del modelo menor de 4 m/s (horas 6 a 9), desde ahora y hasta
    la fecha del día en que se cruza el umbral. Si no hay, la mañana de ese día. Devuelve (ISO de las 6:00, motivo).
    t_peru: datetimes de Perú de cada hora; viento (m/s) y lluvia (mm) con la misma longitud; lluvia NaN = desconocida (no bloquea)."""
    t_peru = list(t_peru)
    viento = np.asarray(viento, float)
    lluvia = np.asarray(lluvia, float)
    pos = {t: k for k, t in enumerate(t_peru)}
    limite = datetime.strptime(fecha_limite, '%Y-%m-%d').date()
    for f in sorted({t.date() for t in t_peru}):
        if f > limite:
            break
        ini = datetime(f.year, f.month, f.day, MANANA_HORAS[0])
        if ini < ahora_peru:
            continue
        ks = [pos.get(datetime(f.year, f.month, f.day, h)) for h in MANANA_HORAS]
        kl = [pos.get(datetime(f.year, f.month, f.day, h)) for h in LLUVIA_HORAS]
        if any(k is None for k in ks + kl):
            continue
        if np.nanmax(viento[ks]) < VIENTO_MAX_MS and not (np.nan_to_num(lluvia[kl], nan=0.0) >= LLUVIA_MAX_MM).any():
            return _iso_peru(ini), 'sin_lluvia_ni_viento'
    return _iso_peru(datetime(limite.year, limite.month, limite.day, MANANA_HORAS[0])), 'dia_del_cruce'


_DIAS = ['lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado', 'domingo']
_MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']


def fecha_texto(f):
    """'2026-12-11' -> 'viernes 11 de diciembre'."""
    d = datetime.strptime(str(f)[:10], '%Y-%m-%d')
    return '%s %d de %s' % (_DIAS[d.weekday()], d.day, _MESES[d.month - 1])


CIERRE = 'Para elegir el producto y la forma de aplicarlo, siga la etiqueta del producto y consulte al SENASA.'


def _unidades(n):
    return '%d unidad de tizón (BU)' % n if n == 1 else '%d unidades de tizón (BU)' % n


def parte_texto(nombre, nivel, bu_modelo=0, fecha_cruce=None, manana=None, motivo=None, bu_gfs=None, n_dias=7, fecha_gfs=None):
    """Texto llano para el botón de WhatsApp. Sin dosis ni marcas: remite a la etiqueta del producto y al SENASA.
    bu_gfs: BU del GFS tal cual; si llega a 20 o más, «atento» y «bajo» nombran las dos cifras (no dicen «lejos de las 30»).
    n_dias: días del pronóstico; con menos de 7 el texto no dice «la semana».
    fecha_gfs: primer día de aplicaciones del GFS; «revise» dice «hacia el …» solo si llega."""
    suma = 'La semana suma %s' if n_dias >= 7 else 'En estos %d días el modelo suma %%s' % n_dias
    gfs_cerca = bu_gfs is not None and int(bu_gfs) >= UMBRAL_ATENTO_BU
    if nivel == 'proteja':
        txt = ('Rancha al día, %s: proteja el cultivo. El pronóstico trae varios días con muchas horas húmedas, que favorecen la rancha. Se llegaría a las '
               '30 unidades de tizón (BU) hacia el %s.' % (nombre, fecha_texto(fecha_cruce)))
        if manana and motivo == 'sin_lluvia_ni_viento':
            txt += (' Una buena mañana para aplicar sería el %s, de 6 a 10 a. m.: el GFS no marca lluvia y el viento es débil.' % fecha_texto(manana))
        elif manana:
            txt += (' Si puede, aplique en la mañana del %s; el pronóstico no muestra antes una mañana sin lluvia y con poco viento, '
                    'así que mire el cielo antes de salir.' % fecha_texto(manana))
        txt += ' ' + CIERRE
    elif nivel == 'revise':
        hacia = ' hacia el %s' % fecha_texto(fecha_gfs) if fecha_gfs else ''
        txt = ('Rancha al día, %s: revise su chacra esta semana. Solo el pronóstico general del GFS, de 27 km, llega a las 30 unidades de tizón (BU)%s; '
               'nuestro modelo de 3 km no lo ve, pero por precaución recorra su papa esta semana. '
               'Si ve manchas en las hojas, consulte al SENASA y siga la etiqueta del producto.' % (nombre, hacia))
    elif nivel == 'atento':
        if gfs_cerca:
            cifras = 'El modelo suma %s, bajo las 30 que piden proteger; el GFS de 27 km suma %d.' % (_unidades(int(bu_modelo)), int(bu_gfs))
        else:
            cifras = (suma % _unidades(int(bu_modelo))) + ', todavía bajo las 30 que piden proteger.'
        txt = ('Rancha al día, %s: esté atento al cultivo. %s Vuelva a mirar el aviso cuando se actualice. '
               'Para cualquier aplicación, siga la etiqueta del producto y consulte al SENASA.' % (nombre, cifras))
    else:
        if gfs_cerca:
            cifras = 'El modelo suma %s, bajo las 30 que piden proteger; el GFS de 27 km suma %d.' % (_unidades(int(bu_modelo)), int(bu_gfs))
        else:
            cifras = (suma % _unidades(int(bu_modelo))) + ', lejos de las 30 que piden proteger.'
        txt = ('Rancha al día, %s: riesgo bajo por ahora. %s Ante cualquier duda, siga la etiqueta del producto y consulte al SENASA.' % (nombre, cifras))
    return txt + ' Es un aviso del pronóstico: no reemplaza la visita al campo.'


# ---------------------------------------------------------------------------------------------------------------------------------------------
# Forma de rancha.json (las usa rancha.py y la prueba contra formato/rancha_ejemplo.json)
# ---------------------------------------------------------------------------------------------------------------------------------------------
CLAVES_META = ('generado_utc', 'gfs_corrida_utc', 'modelo', 'envio_kaggle', 'indice', 'cultivar', 'umbral_bu', 'umbral_atento_bu',
               'nota_umbral_atento', 'min_dias', 'piso', 'periodo', 'dia_cip', 'n_dias', 'suavizado_00utc', 'lluvia_rotulo', 'niveles', 'avisos')
CLAVES_CASERIO = ('id', 'nombre', 'lat', 'lon', 'altitud_m', 'fila', 'col', 'dz_m', 'dias', 'bu_total', 'aplicaciones', 'lo_marca', 'nivel',
                  'mensaje', 'orden_bu_modelo', 'manana_sugerida', 'manana_motivo', 'horas', 'parte_texto', 'audio')
