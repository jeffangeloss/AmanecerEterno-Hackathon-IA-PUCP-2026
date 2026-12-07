# T18. Modo de fechas pasadas, rotulado como periodo de entrenamiento

- Qué contiene: la ficha de la tarea T18, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `rancha.py --desde --hasta` corre con el GFS histórico de Open-Meteo y la página lo rotula «periodo de entrenamiento del modelo».

## Por qué importa

- Permite mostrar el único brote documentado, Pamparomás en marzo de 2024 (Agraria.pe, 8-mar), sin presentarlo como éxito del modelo.
- La honestidad sobre la evidencia sostiene el uso del modelo (15 puntos) ante preguntas del jurado.

## Archivos que toca

- `app/backend/rancha.py` y `app/frontend/`.

## Pasos

1. Pasar `start_date` y `end_date` a `get_gfs_forecast`, con 6 h de contexto a cada lado. Con fechas, la función no usa caché y pausa 5 s entre bloques.
2. Escribir `"periodo": "entrenamiento"` en `meta` y mostrar el rótulo en la página.
3. Probar del 18-feb al 8-mar de 2024, porque el análisis acumula desde el 18-feb.
4. Explicar en la página que en Pisha, Nununga y Antaracá solo avisa el GFS tal cual, y que el piso de seguridad diría «Revise el cultivo en los próximos 3 días».

## Criterio de aceptación

```bash
python app/backend/rancha.py --desde 2024-02-18 --hasta 2024-03-08 --salida rancha_marzo.json
```

- Genera el JSON con `periodo` igual a «entrenamiento».
- En Huáscar el modelo pide proteger hacia el 2-mar y el GFS tal cual hacia el 27-feb (medición del equipo, 5-dic-2026, 02_indice.log).
- Con el 25-feb como inicio esas fechas no pueden salir, porque un día da 7 BU como máximo (`blight.py`). El GFS histórico de Open-Meteo puede diferir del de la competencia; si las fechas se mueven, se anota la diferencia.
- La página muestra el rótulo de periodo de entrenamiento.

## Depende de

- T16. Los límites de Open-Meteo, unas 5000 llamadas por hora, con unas 221 por descarga completa del GFS (`app/backend/gfs_forecast.py`, líneas 20 a 27).

## Fuentes

- `app/backend/gfs_forecast.py`; `docs/equipo/04_producto_opciones.md`, riesgos de A.
