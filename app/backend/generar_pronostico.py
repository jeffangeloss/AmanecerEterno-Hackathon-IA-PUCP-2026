"""
GFS en vivo (Open-Meteo) -> modelo final (models/final) -> app/frontend/public/data/pronostico.json

Uso (desde la raíz del repo):
    python app/backend/generar_pronostico.py [--horas 48] [--device auto|cpu|cuda] [--models models/final]

Pasos: descarga GFS con 6 h de pasado y `horas` + 6 h de futuro (el MOS usa t-6..t+6 de cada hora de salida),
corre amanecer.final.Pronosticador con los valores por defecto de `predecir` (envío 6 + ajuste por hora I00, el mismo de Kaggle)
y conserva solo las `horas` horas futuras (desde la hora UTC actual).
Reusa app/backend/gfs_cache_p6.npz solo si tiene menos de 1 hora y cubre `horas` + 6 (si no, vuelve a bajar).
Formato: filas 0 = sur, columnas 0 = oeste; cada variable es [hora][fila][col]. No incluye el DEM de la
competencia (no es redistribuible): el mapa solo necesita la grilla lats/lons y las predicciones.
"""
import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

APP = Path(__file__).resolve().parent
RAIZ = APP.parent.parent
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(APP))

from amanecer import VARS, PronosticadorFinal      # noqa: E402
from gfs_forecast import get_gfs_forecast          # noqa: E402
import rancha_indice as RI                         # noqa: E402

SALIDA = RAIZ / "app" / "frontend" / "public" / "data" / "pronostico.json"
MODELOS = RAIZ / "models" / "final"
CONTEXTO_H = 6                                      # el MOS usa t-6..t+6
META_GFS = "https://api.open-meteo.com/data/ncep_gfs025/static/meta.json"
MODELO = "sub_i00: envío 6 + ajuste por hora I00 (models/final), uno de los 2 envíos finales de Kaggle"


def lima(t_utc):
    return (datetime.strptime(t_utc, "%Y%m%d%H") - timedelta(hours=5)).strftime("%Y-%m-%dT%H:00-05:00")


def corrida_gfs_utc():
    """Inicialización de la última corrida GFS publicada por Open-Meteo (mejor esfuerzo; None si no responde)."""
    try:
        from gfs_forecast import requests      # requests o su sustituto urllib
        ts = requests.get(META_GFS, timeout=15).json()["last_run_initialisation_time"]
        return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except Exception:
        return None


def pronosticar(horas=48, models=MODELOS, device="auto", ahora=None, cache=None):
    """Devuelve (Y, times, p): Y (n,70,35,4) físico, fila 0 = sur, solo las `horas` horas futuras; p es el Pronosticador."""
    ahora = ahora or datetime.now(timezone.utc)
    primera = ahora.replace(minute=0, second=0, microsecond=0)
    desde = (primera - timedelta(hours=CONTEXTO_H)).strftime("%Y%m%d%H")
    hasta = (primera + timedelta(hours=horas - 1 + CONTEXTO_H)).strftime("%Y%m%d%H")
    for edad in (1.0, 0.0):                             # la caché solo vale si cubre horas + 6 de futuro; si no, vuelve a bajar
        X, times = get_gfs_forecast(forecast_hours=horas + CONTEXTO_H, past_hours=CONTEXTO_H,
                                    cache_path=str(cache or APP / "gfs_cache_p6.npz"), cache_max_age_h=edad)
        times = np.asarray(times).astype(str)
        if RI.cubre(times, desde, hasta):
            break
    salida = times[times >= ahora.strftime("%Y%m%d%H")][:horas]
    if len(salida) == 0:
        raise RuntimeError(f"GFS no trae horas desde {ahora:%Y%m%d%H} UTC (llegó {times[0]}..{times[-1]})")
    p = PronosticadorFinal(models, device=device)
    P = p.predecir(X, times, salida=salida)             # valores por defecto: envío 6 + ajuste por hora I00
    return P.astype(np.float32), salida, p


def generar(horas=48, salida=SALIDA, models=MODELOS, device="auto"):
    Y, times, p = pronosticar(horas, models, device)
    r = lambda a: np.round(a.astype(float), 1).tolist()
    doc = {
        "generado_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "gfs_corrida_utc": corrida_gfs_utc(),
        "modelo": MODELO,
        "orden": "fila 0 = sur, columna 0 = oeste; variable[hora][fila][columna]",
        "unidades": {"RH": "%", "T": "K", "T_C": "°C", "U": "m/s", "V": "m/s"},
        "times_utc": [str(t) for t in times],
        "times_lima": [lima(str(t)) for t in times],
        "lats": np.round(p.wrf_lats.astype(float), 4).tolist(),
        "lons": np.round(p.wrf_lons.astype(float), 4).tolist(),
    }
    for k, v in enumerate(VARS):
        doc[v] = r(Y[..., k])
    doc["T_C"] = r(Y[..., 1] - 273.15)
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(doc, separators=(",", ":")), encoding="utf-8")
    print(f"{salida} · {salida.stat().st_size / 1e6:.2f} MB · {len(times)} horas ({times[0]} -> {times[-1]} UTC)")
    return doc


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Pronóstico 3 km desde GFS en vivo")
    ap.add_argument("--horas", type=int, default=48)
    ap.add_argument("--salida", default=str(SALIDA))
    ap.add_argument("--models", default=str(MODELOS))
    ap.add_argument("--device", default="auto")
    a = ap.parse_args()
    generar(a.horas, a.salida, a.models, a.device)
