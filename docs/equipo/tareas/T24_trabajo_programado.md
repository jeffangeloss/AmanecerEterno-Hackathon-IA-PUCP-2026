# T24. Trabajo programado con cada corrida del GFS (opcional)

- Qué contiene: la ficha de la tarea T24, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `rancha.py` corre solo con cada corrida nueva del GFS y publica el JSON sin intervención.

## Por qué importa

- Sin GPU, el producto corre como trabajo programado y no a pedido. Es opcional y solo suma si sobra tiempo.

## Archivos que toca

- Un script o una tarea programada nuevos, fuera del código del índice.

## Pasos

1. El GFS sale 4 veces al día. La corrida de 06 UTC estuvo disponible a las 12:05 UTC, es decir 7:05 a. m. de Perú (medición del equipo, 6-dic-2026, corte.log).
2. Programar la corrida unas 6 h después de cada inicio del GFS, con caché de 1 a 6 h.
3. Leer la hora de la corrida desde `https://api.open-meteo.com/data/ncep_gfs025/static/meta.json` y saltar si no cambió.
4. Respetar los límites del plan gratuito de Open-Meteo, unas 5000 llamadas por hora con unas 221 por descarga completa del GFS (`app/backend/gfs_forecast.py`, líneas 20 a 27).

## Criterio de aceptación

```bash
curl -s https://api.open-meteo.com/data/ncep_gfs025/static/meta.json
```

- Durante un día, `generado_utc` de `rancha.json` avanza cada 6 h, sin errores HTTP 429.

## Depende de

- T16 y una máquina encendida con los pesos.

## Fuentes

- `app/backend/gfs_forecast.py`; `app/backend/generar_pronostico.py`, líneas 36 y 44 a 51.
