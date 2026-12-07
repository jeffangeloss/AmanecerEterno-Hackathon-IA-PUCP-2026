# T03. Corregir generar_pronostico.py al ajuste por hora I00

- Qué contiene: la ficha de la tarea T03, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `app/backend/generar_pronostico.py` usa el modelo del envío final tal como está en `models/final`, con el ajuste por hora I00.
- I00 es la corrección final de temperatura y humedad a las 7 a. m., 10 a. m., 1 p. m. y 4 p. m. (12, 15, 18 y 21 UTC).

## Por qué importa

- El producto debe usar el mismo modelo del envío de Kaggle (regla 2 de `AGENTS.md`). Mueve uso del modelo y funcionamiento (15 puntos).
- Hoy la línea 65 llama `p.combinar(comp, correccion_12utc=False)`, que apaga I00, y las líneas 66 a 70 restan 0,4 K a las 12 UTC en julio y agosto.
- La línea 37 describe el modelo como «envío 7», que ya no es el vigente.

## Archivos que toca

- `app/backend/generar_pronostico.py`.

## Pasos

1. Conservar la línea 63, que crea `p`, y reemplazar las líneas 64 a 70 por `P = p.predecir(X, times, salida=salida)`, que aplica I00 desde `models/final/config.json`. Ajustar el `return` de la línea 71, que devuelve `mask`, y su uso en la línea 75.
2. Quitar `MESES_C12`, la opción `--correccion-12utc` y la clave `correccion_12utc` del JSON.
3. Cambiar el texto `MODELO` a «envío 6 + ajuste por hora I00».
4. Agregar `--desde` y `--hasta`, que pasan `start_date` y `end_date` a `get_gfs_forecast` y dejan 6 h de contexto a cada lado.
5. Usar un nombre de caché distinto por cada valor de `--horas`, porque la caché no guarda con qué horas se bajó (`app/backend/gfs_forecast.py`, líneas 112 a 116). Con `--desde` la función no usa la caché (línea 112).

## Criterio de aceptación

```bash
grep -n "envío 7\|correccion_12utc\|MESES_C12" app/backend/generar_pronostico.py
python app/backend/generar_pronostico.py --horas 24 --device auto
python app/backend/generar_pronostico.py --desde 2024-03-01 --hasta 2024-03-02 --salida pron_prueba.json
```

- El `grep` no imprime nada y las dos corridas terminan sin error.
- Con el mismo X, la salida es idéntica a `Pronosticador.predecir(X, times, salida)` sin parámetros extra.

## Depende de

- T02 para tener los pesos en la máquina que corre la prueba.

## Fuentes

- `app/backend/generar_pronostico.py`, líneas 37 y 54 a 71; `models/final/README.md`; `amanecer/final.py`.
