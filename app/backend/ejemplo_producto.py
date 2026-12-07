"""
Hackathon IA PUCP 2026 · Ejemplo mínimo de producto, de punta a punta.

    GFS actual (Open-Meteo)  ->  tu modelo de downscaling  ->  algo útil para un usuario

Este ejemplo hace un "alerta de heladas" muy simple para las próximas 24 horas:
  1. Descarga el pronóstico GFS actual con gfs_forecast.py (grilla 17x13).
  2. Lo pasa por `predecir()`, que devuelve mapas de 3 km (70x35) de RH, T, U, V.
  3. Marca las zonas donde la temperatura baja de 0 °C y guarda un mapa en salidas/.

`predecir()` usa el modelo final (amanecer.final.Pronosticador) con los pesos de models/final. No lee data/static.npz.

Uso (desde la raíz del repo):
    pip install -r requirements.txt
    python app/backend/ejemplo_producto.py
    python app/backend/ejemplo_producto.py --desde 2026-07-01 --hasta 2026-07-02   # fechas pasadas

Guarda el mapa en app/backend/salidas/.
"""
import argparse
import os
from pathlib import Path
from datetime import datetime, timedelta, timezone

import sys

import numpy as np

APP = Path(__file__).resolve().parent          # carpeta app/backend/
RAIZ = APP.parent.parent                         # raíz del repositorio
sys.path.insert(0, str(RAIZ))

from amanecer import PronosticadorFinal                               # noqa: E402
from gfs_forecast import get_gfs_forecast                             # noqa: E402

VARS = ["RH", "T", "U", "V"]


# ---------------------------------------------------------------------------
# 1. MODELO
# ---------------------------------------------------------------------------
def predecir(X, times, salida=None, models=None, device="auto"):
    """
    X     : (N, 17, 13, 4) GFS en unidades físicas (RH %, T K, U, V m/s). Fila 0 = norte.
            Debe traer 6 h de contexto antes y después de las horas de `salida`.
    times : (N,) 'YYYYMMDDHH' UTC.
    salida: horas a predecir (por defecto todas). El resto de X solo sirve de contexto.
    Devuelve (n_salida, 70, 35, 4) a 3 km, mismas unidades. FILA 0 = SUR (como en Kaggle).
    """
    return PronosticadorFinal(models or RAIZ / "models" / "final", device=device).predecir(X, times, salida=salida)


# ---------------------------------------------------------------------------
# 2. LO QUE EL PRODUCTO HACE CON LA SALIDA DEL MODELO
# ---------------------------------------------------------------------------
def alerta_heladas(Y, times, umbral_c=0.0):
    """Para cada píxel: ¿habrá helada en el periodo? y la hora (Lima) de la mínima."""
    T_c = Y[..., 1] - 273.15                               # (N, 70, 35)
    tmin = T_c.min(axis=0)
    hora_min = np.asarray(times)[T_c.argmin(axis=0)]
    helada = tmin < umbral_c
    return tmin, hora_min, helada


def a_hora_lima(t_utc):
    return (datetime.strptime(str(t_utc), "%Y%m%d%H") - timedelta(hours=5)).strftime("%a %d/%m %H:00")


def guardar_mapa(tmin, helada, lats, lons, titulo, ruta):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ext = [lons.min(), lons.max(), lats.min(), lats.max()]
    fig, ax = plt.subplots(1, 2, figsize=(9, 8), constrained_layout=True)    # sin DEM: no es redistribuible
    im = ax[0].imshow(tmin, origin="lower", extent=ext, cmap="coolwarm")   # origin=lower: fila 0 = sur
    ax[0].set_title("Temperatura mínima (°C)")
    fig.colorbar(im, ax=ax[0], shrink=0.7)
    ax[1].set_facecolor("#dddddd")
    ax[1].contourf(np.linspace(ext[0], ext[1], tmin.shape[1]), np.linspace(ext[2], ext[3], tmin.shape[0]),
                   helada.astype(float), levels=[0.5, 1.5], colors=["#4aa3ff"], alpha=0.6)
    ax[1].set_title("Zonas con helada (azul)")
    for a in ax:
        a.set_xlabel("Longitud"); a.set_ylabel("Latitud")
    fig.suptitle(titulo)
    fig.savefig(ruta, dpi=130)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description="Ejemplo de producto: alerta de heladas")
    ap.add_argument("--models", default=str(RAIZ / "models" / "final"), help="carpeta del modelo final")
    ap.add_argument("--device", default="auto", help="auto, cpu o cuda")
    ap.add_argument("--horas", type=int, default=24, help="horas de pronóstico hacia adelante")
    ap.add_argument("--desde", help="fecha pasada YYYY-MM-DD (opcional)")
    ap.add_argument("--hasta", help="fecha pasada YYYY-MM-DD (opcional)")
    a = ap.parse_args()

    ahora = datetime.now(timezone.utc).strftime("%Y%m%d%H")
    if a.desde:
        X, times = get_gfs_forecast(start_date=a.desde, end_date=a.hasta or a.desde)
        salida = times[6:-6] if len(times) > 12 else times        # deja 6 h de contexto a cada lado
    else:
        X, times = get_gfs_forecast(forecast_hours=a.horas + 6, past_hours=6,
                                    cache_path=str(APP / "gfs_cache_p6.npz"))
        salida = times[times >= ahora][:a.horas]
    Y = predecir(X, times, salida, a.models, a.device)
    times = salida
    assert Y.shape[1:] == (70, 35, 4), f"predecir() debe devolver (N, 70, 35, 4), devolvió {Y.shape}"

    tmin, hora_min, helada = alerta_heladas(Y, times)
    os.makedirs(APP / "salidas", exist_ok=True)
    ruta = str(APP / "salidas" / "alerta_heladas.png")
    periodo = f"{a_hora_lima(times[0])} a {a_hora_lima(times[-1])} (hora de Lima)"
    lats = lons = None
    with np.load(Path(a.models) / "estaticos.npz") as e:
        lats, lons = e["wrf_lats"], e["wrf_lons"]
    guardar_mapa(tmin, helada, lats, lons, f"Alerta de heladas · {periodo}", ruta)

    print(f"Periodo: {periodo}")
    print(f"Temperatura mínima en el dominio: {tmin.min():.1f} °C")
    print(f"Zonas con helada: {100 * helada.mean():.0f}% del territorio")
    if helada.any():
        i, j = np.unravel_index(tmin.argmin(), tmin.shape)
        print(f"Punto más frío: lat {lats[i]:.2f}, lon {lons[j]:.2f}, "
              f"{tmin[i, j]:.1f} °C el {a_hora_lima(hora_min[i, j])}")
    print("Mapa guardado en", ruta)


if __name__ == "__main__":
    main()
