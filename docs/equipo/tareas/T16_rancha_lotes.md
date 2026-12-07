# T16. Escribir rancha.py, el cálculo por lotes

- Qué contiene: la ficha de la tarea T16, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Un comando, `python app/backend/rancha.py`, baja el GFS, corre el modelo y escribe `app/frontend/public/data/rancha.json` con 17 caseríos y 7 días horarios.

## Por qué importa

- Es el corazón de A. Sin este archivo la página no tiene datos. Mueve uso del modelo y funcionamiento (15 puntos).

## Archivos que toca

- `app/backend/rancha.py` (nuevo) y `app/frontend/public/data/rancha.json`.

## Pasos

1. Bajar el GFS con `get_gfs_forecast` para 7 días hacia adelante, más 6 h de contexto a cada lado. Usar un archivo de caché propio.
2. Cargar `Pronosticador("models/final")` una sola vez y llamar `predecir(X, times, salida=horas)`.
3. Llevar el GFS tal cual a los cuadros de 3 km y el GFS corregido por altura con `rancha_malla.py` y el dz de `caserios.json`.
4. Suavizar la hora de las 7 p. m. (00 UTC) solo en la salida del modelo.
5. Calcular cip_85 por cuadro de 3 km para el modelo y el GFS tal cual, y por caserío para las tres fuentes. El GFS corregido por altura solo existe por caserío, porque su dz sale del DEM.
6. Aplicar el piso de seguridad de T15 y escribir `rancha.json` con el formato de `docs/equipo/05_diseno_opcion_a.md`.
7. Escribir las horas en hora de Perú y la corrida del GFS desde su `meta.json`.
8. Tomar como esqueleto el prototipo `work/sc/rancha_recon/gfs_hoy/03_producto.py` (fuera del repo), cambiando Wallin por cip_85. No está revisado línea por línea. Lee el DEM de `data/static.npz`, lo que aquí no se hace, y trae solo 8 caseríos.

## Criterio de aceptación

```bash
python app/backend/rancha.py --device auto
python -c "import json; d=json.load(open('app/frontend/public/data/rancha.json')); print(len(d['caserios']), d['meta']['generado_utc'])"
```

- Imprime 17 y la hora de generación.
- Referencia de tiempo. 7 días tardan unos 3 s en GPU y unos 150 s en CPU (medición del equipo, 6-dic-2026, bench.log y bench_cpu.log).
- Referencia, no criterio. Con la entrada del GFS guardada el 5-dic, el cuadro más cercano y sin suavizar, Carachuco da 35 BU con el modelo y 32 con el GFS tal cual, y Pisha 0 y 30; suavizando las 7 p. m., Carachuco da 33 (medición del equipo, 6-dic-2026, corte.log, líneas 65 y 131). `rancha.py` no lo reproduce, porque baja el GFS de hoy y usa el cuadro de T14.
- Ningún archivo escrito contiene el DEM.

## Depende de

- T02 (pesos), T13, T14 y T15. T17 agrega la lluvia.

## Fuentes

- `docs/equipo/05_diseno_opcion_a.md`; `app/backend/gfs_forecast.py`; `amanecer/final.py`; `docs/equipo/03_gfs_open_meteo.md`.
