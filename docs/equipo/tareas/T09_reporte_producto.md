# T09. Llenar REPORTE_PRODUCTO.md

- Qué contiene: la ficha de la tarea T09, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `REPORTE_PRODUCTO.md` responde sus 6 preguntas con cifras y fuentes, sin corchetes de plantilla.

## Por qué importa

- El jurado lo lee en la preselección antes del video (`README.md`, sección «El reporte del producto»). Toca valor, uso del modelo y originalidad.

## Archivos que toca

- `REPORTE_PRODUCTO.md`.

## Pasos

1. Tabla del modelo. Arquitectura con 30 U-Net, MOS global y local, especialista de las 7 p. m. (00 UTC) y ajuste por hora I00 (`models/final/README.md`).
2. Tamaño de los pesos, 652 MB (`models/final/manifest.json`). El número de parámetros no está medido, así que se mide o se dice «no medido».
3. Puntaje de la tabla pública, 0,51381 (`models/final/config.json`). Validación local con la métrica oficial, tomada de `docs/equipo/08_hallazgos.md`.
4. Tiempo de inferencia. La plantilla pide 24 h; el equipo midió 48 h, 1,06 s en GPU y 44 s en CPU (medición del equipo, 6-dic-2026, bench.log y bench_cpu.log).
5. Preguntas 2 a 5 desde `docs/equipo/04_producto_opciones.md` y `docs/equipo/05_diseno_opcion_a.md`.
6. Pregunta 6, límites. El WRF no es la realidad, el modelo cuenta menos horas húmedas, no da lluvia y la evidencia sale de semanas del entrenamiento.
7. Encabezado con integrantes, enlace del producto y enlace del video.

## Criterio de aceptación

```bash
grep -nE "\[Nombre|\[link|\[Nombre del equipo\]" REPORTE_PRODUCTO.md
```

- El comando no imprime nada.
- Cada número del reporte trae su origen, archivo del repo o medición del equipo con fecha y log.

## Depende de

- La elección entre A y B, T06 para tiempos en CPU y T11 para el enlace del video.

## Fuentes

- `REPORTE_PRODUCTO.md`; `README.md`, sección «El reporte del producto»; `docs/equipo/08_hallazgos.md`.
