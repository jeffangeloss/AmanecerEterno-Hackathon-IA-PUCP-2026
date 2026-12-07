# T17. Lluvia del GFS en los caseríos

- Qué contiene: la ficha de la tarea T17, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `rancha.json` trae la lluvia horaria del GFS en cada caserío, con el rótulo «lluvia del GFS de 27 km, el modelo no la reduce».

## Por qué importa

- El modelo no pronostica lluvia. Mostrarla sin rótulo haría pasar al GFS por el modelo, y eso choca con la regla del modelo no decorativo.
- La línea de la mejor mañana para fumigar (T22) necesita saber si llueve.

## Archivos que toca

- `app/backend/rancha.py`.

## Pasos

1. Pedir a Open-Meteo, modelo `gfs_global`, la variable `precipitation` solo en los 17 puntos, en una llamada chica.
2. `get_gfs_forecast` no pide precipitación (`app/backend/gfs_forecast.py`, líneas 72 a 80), así que la llamada es aparte.
3. Probar si `showers` y CAPE existen para `gfs_global`. No está verificado.
4. Guardar la lluvia en la serie horaria de cada caserío, en mm, con el rótulo en `meta`.

## Criterio de aceptación

```bash
python -c "import json; d=json.load(open('app/frontend/public/data/rancha.json')); print(d['caserios'][0]['horas'][0].get('lluvia_gfs_mm'))"
```

- Imprime un número, no `None`, y `meta` trae el rótulo.
- Cada corrida hace una sola llamada pequeña para la lluvia.

## Depende de

- T16.

## Fuentes

- `app/backend/gfs_forecast.py`; `docs/equipo/03_gfs_open_meteo.md`; `docs/equipo/05_diseno_opcion_a.md`, paso 9 del flujo.
