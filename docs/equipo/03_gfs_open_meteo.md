# 03. El GFS de hoy con Open-Meteo

- Qué contiene: cómo bajar el GFS actual con `app/backend/gfs_forecast.py`, sus variables, la caché, los límites de la API gratuita, el contexto de ±6 h y las tres formas de usar el GFS.
- Cuándo leerlo: antes de escribir cualquier código del producto que pida datos del clima.
- Actualizado: 6-dic-2026

## Términos de este archivo

- El GFS (Global Forecast System) es el pronóstico mundial gratuito en cuadros de 27 km (0,25 grados). Se actualiza 4 veces al día.
- Open-Meteo es el servicio gratuito, sin clave, que entrega el GFS por punto. El GFS de los datos oficiales también sale de Open-Meteo (página Data de Kaggle).
- El modelo convierte el GFS en mapas de 70 × 35 cuadros de 3 km de humedad relativa (RH), temperatura (T) y viento (U, V).

## Regla de uso

- `gfs_forecast.py` sirve solo al producto. Nunca baja datos para entrenar ni para el envío de Kaggle, que usan solo los datos oficiales (plantilla, `README.md`, sección 3).

## La función

```python
from gfs_forecast import get_gfs_forecast   # con app/backend en sys.path

X, times = get_gfs_forecast(forecast_hours=48, past_hours=2, start_date=None,
                            end_date=None, chunk=50, cache_path=None, cache_max_age_h=1.0)
```

- **`X`.** float32 de forma (horas, 17, 13, 4), con RH en %, T en K, U y V en m/s, fila 0 al norte y columna 0 al oeste.
- **`times`.** Marcas `YYYYMMDDHH` en UTC. La hora de Perú es UTC − 5.
- **Mapa del GFS.** Latitudes de −7,25 a −11,25 y longitudes de −79,0 a −76,0, cada 0,25 grados, en total 221 puntos.
- **Variables pedidas.** `temperature_2m`, `relative_humidity_2m`, `wind_speed_10m` y `wind_direction_10m`, con `models=gfs_global`.
- **Conversiones.** T llega en °C y se le suma 273,15. U y V salen de la velocidad y la dirección del viento.
- **Horas incompletas.** Las horas con algún valor faltante se descartan.
- **Reintentos.** Reintenta hasta 5 veces solo ante el error 429 de límite, con esperas de 30, 60, 90… segundos. Otros errores HTTP cortan la descarga.
- Fuente: `app/backend/gfs_forecast.py`.

## Pronóstico actual y fechas pasadas

- **Actual.** Con `past_hours` y `forecast_hours` usa `https://api.open-meteo.com/v1/forecast`. El docstring da un máximo de unas 384 h hacia adelante.
- **Fechas pasadas.** Con `start_date` y `end_date` (`YYYY-MM-DD`) usa `https://historical-forecast-api.open-meteo.com/v1/forecast` y espera 5 s entre bloques.
- Con fechas pasadas no usa la caché.
- En las 16 horas comunes del 5-dic (08 a 23 UTC), la API histórica devuelve los mismos valores que la API en vivo (medición del equipo, 5-dic-2026, `05_vivo_vs_hist.json`).
- Cuántos días hacia atrás acepta `past_hours` no está probado (no verificado).
- El GFS 06 UTC del 6-dic está disponible en Open-Meteo a las 12:05 UTC, unas 6 h después (medición del equipo, 6-dic-2026, `corte.log`).

```bash
curl -s https://api.open-meteo.com/data/ncep_gfs025/static/meta.json
```

- Ese comando muestra cuándo sale la última corrida del GFS.

## El contexto de ±6 h que necesita el modelo

- La MOS del modelo usa de 6 h antes a 6 h después de cada hora que predice. MOS (Model Output Statistics) es una regresión que corrige el GFS.
- Por eso se pide `past_hours=6` y `forecast_hours = horas + 6`, y se predicen solo las horas con contexto completo.
- Con menos contexto, el modelo avisa con `UserWarning` y la calidad baja (`amanecer/final.py`).
- `make_windows()` de `gfs_forecast.py` arma ventanas por posición y no sirve para el modelo final. No usarla.

```python
X, times = get_gfs_forecast(forecast_hours=168 + 6, past_hours=6, cache_path='app/backend/gfs_cache_p6_h168.npz')
salida = times[times >= ahora_utc][:168]   # ahora_utc como 'YYYYMMDDHH'
```

- Ese es el patrón de `app/backend/ejemplo_producto.py` y `app/backend/generar_pronostico.py`, con una caché propia para 168 h.
- Esos dos scripts comparten `app/backend/gfs_cache_p6.npz` con `horas` + 6 distintas. Si uno corre y antes de 1 h se llama con otra cantidad de horas, vuelve la forma vieja sin error (`ejemplo_producto.py`, líneas 104 y 105; `generar_pronostico.py`, líneas 57 y 58).
- Una descarga del 5-dic baja 196 horas, 6 pasadas y 190 futuras, en 32 s (medición del equipo, 5-dic-2026, `01_descarga.log`).

## La caché

- Con `cache_path`, la descarga se guarda en un `.npz` y se reusa mientras tenga menos de `cache_max_age_h` horas.
- **Riesgo.** La caché no guarda con qué `forecast_hours` y `past_hours` se bajó. Si se llama con otros valores y la caché es reciente, devuelve la forma vieja.
- Conviene un archivo de caché distinto por cada combinación de parámetros.
- `.gitignore` excluye `gfs_cache.npz` y `app/backend/gfs_cache*.npz`.

## Límites de la API gratuita

| Límite | Valor |
|---|---|
| Llamadas por minuto | unas 600 |
| Llamadas por hora | 5000 |
| Llamadas por día | 10 000 |
| Costo de un mapa completo del GFS | unas 221 llamadas, una por punto |

- Fuente: `app/backend/gfs_forecast.py` y plantilla, `README.md`, sección 3.
- El producto no descarga en cada consulta del usuario. Refresca la caché cada 1 a 6 horas.
- Si Open-Meteo falla el día del cierre, no hay prórroga. El producto muestra la última descarga guardada.

## El ensamble de 31 miembros

- Open-Meteo ofrece un ensamble del GFS con 31 miembros, el control y 30 variantes, hasta unos 10 días.
- Solo guarda unos 3 días pasados, así que no se puede comparar con el WRF de 2024.
- Bajar el mapa completo choca con límites de 50 puntos por minuto y 150 por hora, y 11 de los 221 puntos llegan con el valor de un vecino.
- Fuente: medición del equipo, 6-dic-2026 (`probe1.log` a `probe3.log`). Queda fuera del MVP (producto mínimo viable).

## Tres formas de usar el GFS

| Nombre fijo | En los archivos | Qué es |
|---|---|---|
| El GFS tal cual | crudo | El GFS de 27 km llevado a los cuadros de 3 km, sin corrección de altura |
| El GFS corregido por altura | con gradiente | Baja T con −6,5 °C por km de diferencia de altura y recalcula RH con la humedad específica constante |
| El punto de Open-Meteo | punto, Open-Meteo | El valor que Open-Meteo da para una coordenada; sube T a la altura del punto y deja la RH del GFS |

- La comparación justa del modelo es contra el GFS corregido por altura, no solo contra el GFS tal cual.
- El punto de Open-Meteo no sirve como base corregida. Cuenta horas húmedas de más, +12,9 BU por ventana de 7 días frente al WRF en las lluvias de 2024 (medición del equipo, 6-dic-2026, `corte.log`).
- BU son las unidades de tizón del índice de rancha del CIP; el detalle está en `docs/equipo/05_diseno_opcion_a.md`.
- El GFS corregido por altura necesita la altura de cada cuadro, que sale del DEM de la competencia. El DEM no se sube, así que la diferencia de altura se precalcula por caserío.

## Lo que Open-Meteo no da en `gfs_forecast.py`

- La función no pide precipitación. La lluvia del GFS necesita otra llamada chica por caserío y va rotulada «lluvia del GFS de 27 km».
- Si `precipitation`, `showers`, CAPE o `freezing_level_height` llegan con `models=gfs_global` en la API actual no está probado (no verificado).
