# T04. Actualizar los README desactualizados

- Qué contiene: la ficha de la tarea T04, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `models/README.md` y `app/frontend/README.md` describen el modelo y los datos vigentes.

## Por qué importa

- El jurado y la organización pueden probar el repositorio siguiendo los README. Un README que contradice al código resta reproducibilidad (10 puntos).

## Archivos que toca

- `models/README.md`, líneas 5 a 25. Hablan del «envío 7» (0,51291) y de un modelo viejo de 3 semillas.
- `app/frontend/README.md`, línea 9. Dice que el JSON trae `dem`, pero `generar_pronostico.py` lo omite porque el DEM no se redistribuye.
- El `README.md` raíz se reescribe entero en T08.

## Pasos

1. En `models/README.md`, describir el modelo vigente, envío 6 + ajuste por hora I00 (0,51381 en la tabla pública), y remitir a `models/final/README.md`.
2. Dejar `models/modelo.pt` y `models/normalizacion.npz` descritos como modelo inicial de la plantilla, sin uso.
3. En `app/frontend/README.md`, quitar `dem`, describir `rancha.json` si se eligió A y quitar «Framework por decidir».

## Criterio de aceptación

```bash
grep -nE "env[ií]o 7|0,51291|3 semillas" models/README.md
grep -nw "dem" app/frontend/README.md
```

- Ninguno de los dos comandos imprime líneas que presenten esos datos como vigentes.

## Depende de

- Ninguna.

## Fuentes

- `models/README.md`; `models/final/README.md`; `models/final/config.json`; `app/frontend/README.md`; `app/backend/generar_pronostico.py`, líneas 13 y 14.
