# T20. Panel «¿Por qué el modelo?»

- Qué contiene: la ficha de la tarea T20, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Un panel de la página muestra las cifras que justifican el modelo, cada una con su fuente y su rótulo de dentro o fuera del entrenamiento.

## Por qué importa

- Responde de frente la regla del modelo no decorativo. Mueve uso del modelo (15 puntos) y prepara las preguntas de la final.

## Archivos que toca

- `app/frontend/public/data/evidencia.json` (nombre propuesto) y el bloque del panel en `app/frontend/`.

## Pasos

1. Copiar las cifras de `docs/equipo/08_hallazgos.md`, sin redondear de nuevo.
2. Validación de junio de 2024, fuera de la muestra, en los 8 caseríos del backend de helada. Error de temperatura de 0,86 °C con el modelo, 2,50 °C con el GFS corregido por altura y 5,48 °C con el GFS tal cual (medición del equipo, 5-dic-2026, resultados.log).
3. Lluvias de 2024, dentro del entrenamiento, con la cifra inflada. r del acumulado de 7 días con el WRF de 0,937 (modelo), 0,297 (GFS tal cual) y −0,057 (GFS corregido por altura) (medición del equipo, 6-dic-2026, corte.log).
4. Mismo periodo. Recomendación distinta del GFS corregido por altura en 20 de 68 ventanas, con 17 a favor del modelo (corte.log).
5. Cuidado. El modelo cuenta menos horas húmedas que el WRF, −20 % en lluvias y −41 % en junio, con humedad de 85 % o más (medición del equipo, 5-dic-2026, 03_humedad.log).
6. Aclarar que el WRF es la simulación de referencia y no la realidad.

## Criterio de aceptación

```bash
python -c "import json; e=json.load(open('app/frontend/public/data/evidencia.json')); print(all('fuente' in x and 'muestra' in x for x in e['cifras']))"
```

- Imprime `True`. Cada cifra lleva `fuente` y `muestra` («dentro» o «fuera» del entrenamiento).
- El panel no dice que el modelo acierta más que el GFS fuera del entrenamiento.

## Depende de

- Ninguna para el JSON. T19 para mostrarlo.

## Fuentes

- `docs/equipo/08_hallazgos.md`; `docs/equipo/04_producto_opciones.md`.
