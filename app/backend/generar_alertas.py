"""
pronostico.json -> alertas.json (app) + nodo/<id>.json (un JSON mínimo por caserío para el nodo Arduino).

Uso (desde la raíz del repo):
    python app/backend/generar_alertas.py [--pronostico RUTA] [--salida CARPETA] [--ahora YYYYMMDDHH]

Formatos: app/backend/formato/alertas_ejemplo.json y nodo_ejemplo.json.
Amanecer = mínimo de T entre las 08 y las 14 UTC (03-09 h locales, UTC-5) de la primera mañana local cuya ventana
completa empieza después de la hora de generación. Cada caserío usa la celda WRF más cercana (fila 0 = sur).
Niveles PROVISIONALES (sin calibrar con heladas observadas): rojo (2) si t_min <= 0 °C, amarillo (1) si <= 3 °C.
"""
import argparse
import json
import math
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

APP = Path(__file__).resolve().parent
RAIZ = APP.parent.parent
DATOS = RAIZ / "app" / "frontend" / "public" / "data"

ROJO_C, AMARILLO_C = 0.0, 3.0
VENTANA_UTC = (8, 14)            # 03-09 h locales
UTC_LOCAL_H = -5

# Caseríos: distritos de Áncash con >= 30 días de helada al año (CENEPRED 2013) dentro de la grilla WRF
# (lat -10.26..-8.40, lon -78.03..-77.10). Coordenadas y altitud: infobox de Wikipedia (es) de cada distrito
# (consultado el 2026-11-27); la altitud es la de la capital cuando la página la da y, si no, la media distrital
# (Cátac, Chavín de Huántar), así que es referencial.
#   Huaraz        https://es.wikipedia.org/wiki/Distrito_de_Huaraz
#   Olleros       https://es.wikipedia.org/wiki/Distrito_de_Olleros_(Huaraz)
#   Recuay        https://es.wikipedia.org/wiki/Distrito_de_Recuay
#   Cátac         https://es.wikipedia.org/wiki/Distrito_de_C%C3%A1tac
#   Ticapampa     https://es.wikipedia.org/wiki/Distrito_de_Ticapampa
#   Chavín        https://es.wikipedia.org/wiki/Distrito_de_Chav%C3%ADn_de_Hu%C3%A1ntar
#   Marcará       https://es.wikipedia.org/wiki/Distrito_de_Marcar%C3%A1
#   Yungay        https://es.wikipedia.org/wiki/Distrito_de_Yungay
CASERIOS = [
    {"id": "huaraz", "nombre": "Huaraz", "lat": -9.5333, "lon": -77.5333, "altitud_m": 3052},
    {"id": "olleros", "nombre": "Olleros", "lat": -9.66697, "lon": -77.46587, "altitud_m": 3336},
    {"id": "recuay", "nombre": "Recuay", "lat": -9.7169, "lon": -77.4669, "altitud_m": 3394},
    {"id": "catac", "nombre": "Cátac", "lat": -9.8, "lon": -77.4369, "altitud_m": 3566},
    {"id": "ticapampa", "nombre": "Ticapampa", "lat": -9.75851, "lon": -77.44376, "altitud_m": 3465},
    {"id": "chavin", "nombre": "Chavín de Huántar", "lat": -9.58865, "lon": -77.17719, "altitud_m": 3137},
    {"id": "marcara", "nombre": "Marcará", "lat": -9.32261, "lon": -77.60441, "altitud_m": 2757},
    {"id": "yungay", "nombre": "Yungay", "lat": -9.1393, "lon": -77.7455, "altitud_m": 2458},
]


def nivel(t_min_c):
    return 2 if t_min_c <= ROJO_C else 1 if t_min_c <= AMARILLO_C else 0


def celda(lats, lons, lat, lon):
    """Índices (fila, col) de la celda WRF más cercana; lats/lons son 1-D, fila 0 = sur."""
    return int(np.argmin(np.abs(np.asarray(lats) - lat))), int(np.argmin(np.abs(np.asarray(lons) - lon)))


def iso(t):
    return datetime.strptime(t, "%Y%m%d%H").strftime("%Y-%m-%dT%H:00:00Z")


def elegir_amanecer(times, ahora):
    """Índices de la ventana 08-14 UTC completa y posterior a `ahora` ('YYYYMMDDHH'); None si no hay."""
    dias = sorted({t[:8] for t in times})
    for d in dias:
        idx = [i for i, t in enumerate(times) if t[:8] == d and VENTANA_UTC[0] <= int(t[8:]) <= VENTANA_UTC[1]]
        if len(idx) == VENTANA_UTC[1] - VENTANA_UTC[0] + 1 and times[idx[0]] >= ahora:
            return d, idx
    return None, None


def mensaje(nombre, t_min, nivel_, hoy):
    t = int(round(t_min))
    cuando = "Hoy" if hoy else "Mañana"
    if nivel_ == 2:
        return f"{cuando} al amanecer: helada en {nombre} ({t} °C). Cubre tus cultivos y abriga a tus animales."
    if nivel_ == 1:
        return f"{cuando} al amanecer: riesgo de helada en {nombre} ({t} °C). Ten a mano con qué cubrir tus cultivos."
    return f"{cuando} al amanecer: sin helada en {nombre} ({t} °C)."


def generar(pronostico, salida=DATOS, ahora=None):
    doc = json.loads(Path(pronostico).read_text(encoding="utf-8"))
    times = doc["times_utc"]
    gen = datetime.now(timezone.utc)
    ahora = ahora or gen.strftime("%Y%m%d%H")
    dia, idx = elegir_amanecer(times, ahora)
    if idx is None:
        raise SystemExit(f"El pronóstico ({times[0]}..{times[-1]}) no cubre una mañana completa 08-14 UTC desde {ahora}")
    T = np.array(doc["T_C"]); RH = np.array(doc["RH"]); U = np.array(doc["U"]); V = np.array(doc["V"])
    local = datetime.strptime(dia, "%Y%m%d")                 # la ventana 08-14 UTC cae en la misma fecha local
    hoy_local = (gen + timedelta(hours=UTC_LOCAL_H)).strftime("%Y%m%d") == dia
    gen_s = gen.strftime("%Y-%m-%dT%H:%M:%SZ")
    out, nodos = [], {}
    for c in CASERIOS:
        i, j = celda(doc["lats"], doc["lons"], c["lat"], c["lon"])
        serie = T[idx, i, j]
        k = idx[int(np.argmin(serie))]
        t_min = round(float(T[k, i, j]), 1)
        niv = nivel(t_min)
        hora_local = f"{(int(times[k][8:]) + UTC_LOCAL_H) % 24:02d}:00"
        fecha = local.strftime("%Y-%m-%d")
        out.append({
            "id": c["id"], "nombre": c["nombre"], "fila": i, "col": j,
            "lat": c["lat"], "lon": c["lon"], "altitud_m": c["altitud_m"],
            "amanecer": {"fecha_local": fecha, "hora_local": hora_local, "t_min_c": t_min,
                         "rh_pct": int(round(float(RH[k, i, j]))),
                         "viento_ms": round(math.hypot(float(U[k, i, j]), float(V[k, i, j])), 1)},
            "nivel": niv,
            "mensaje": {"es": mensaje(c["nombre"], t_min, niv, hoy_local), "qu_ancash": None, "audio_qu_ancash": None},
            "horas": [{"t_utc": iso(t), "t_c": T[h, i, j].round(1).item(), "rh_pct": int(round(float(RH[h, i, j]))),
                       "u_ms": U[h, i, j].round(1).item(), "v_ms": V[h, i, j].round(1).item()}
                      for h, t in enumerate(times) if int(t[8:]) % 3 == 0],
        })
        nodos[c["id"]] = {"v": 1, "id": c["id"], "nivel": niv, "t_min_c": t_min, "hora_local": hora_local,
                          "fecha_local": fecha, "generado_utc": gen_s}
    res = {
        "version": 1, "generado_utc": gen_s, "gfs_corrida_utc": doc.get("gfs_corrida_utc"),
        "modelo": doc.get("modelo"),
        "umbrales_c": {"provisional": True, "rojo_si_t_min_menor_o_igual": ROJO_C,
                       "amarillo_si_t_min_menor_o_igual": AMARILLO_C},
        "niveles": {"0": "verde", "1": "amarillo", "2": "rojo"},
        "caserios": out,
    }
    salida = Path(salida)
    (salida / "nodo").mkdir(parents=True, exist_ok=True)
    (salida / "alertas.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for k_, v_ in nodos.items():
        (salida / "nodo" / f"{k_}.json").write_text(json.dumps(v_, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Alertas de helada por caserío desde pronostico.json")
    ap.add_argument("--pronostico", default=str(DATOS / "pronostico.json"))
    ap.add_argument("--salida", default=str(DATOS))
    ap.add_argument("--ahora", help="YYYYMMDDHH UTC (por defecto, ahora)")
    a = ap.parse_args()
    r = generar(a.pronostico, a.salida, a.ahora)
    for c in r["caserios"]:
        print(f"{c['id']:10s} celda ({c['fila']},{c['col']}) t_min {c['amanecer']['t_min_c']:6.1f} °C "
              f"{c['amanecer']['fecha_local']} {c['amanecer']['hora_local']} nivel {c['nivel']} {r['niveles'][str(c['nivel'])]}")
