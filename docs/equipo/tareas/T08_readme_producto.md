# T08. Reescribir el README para el producto

- Qué contiene: la ficha de la tarea T08, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `README.md` deja de ser la plantilla y explica el producto, para quién es y cómo correrlo en pocos pasos.

## Por qué importa

- La plantilla lo pide con qué hace, para quién, instalación, ejecución, enlace al video e integrantes (`README.md`, sección 4).
- La organización puede probar el README en la preselección. Mueve reproducibilidad (10 puntos) y valor al usuario (20 puntos).

## Archivos que toca

- `README.md`.

## Pasos

1. Escribir qué hace el producto y para quién, en un párrafo, con la opción elegida (`docs/equipo/04_producto_opciones.md`).
2. Escribir la instalación, la descarga de pesos (T02), el comando del producto y cómo abrir la página.
3. Corregir la estructura, porque los scripts del producto viven en `app/backend/` y no en `app/`.
4. Agregar el enlace de GitHub Pages, el del video y los nombres de los integrantes, con su permiso para publicarlos.
5. Anotar los tiempos en CPU de T06 y agradecer al IA LAB de la Universidad de Lima por la GPU.
6. Conservar la referencia a los datos oficiales y la cita que piden las bases para su uso.

## Criterio de aceptación

```bash
grep -nE "\[link\]|Repositorio base|Use this template" README.md
grep -n "app/gfs_forecast.py\|app/ejemplo_producto.py" README.md
grep -nE "^\s+├── gfs_forecast.py|app/salidas" README.md
```

- Ninguno de los tres comandos imprime nada, y el bloque «Estructura» pone los scripts bajo `app/backend/`.
- Una persona ajena llega a ver el producto siguiendo solo el README (T10).

## Depende de

- T02, T16 y T19 (o la ficha de B, T26), T06 para los tiempos y T11 para el enlace del video.

## Fuentes

- `README.md`, secciones 0 a 4; `docs/equipo/05_diseno_opcion_a.md`; `docs/equipo/07_como_correr.md`.
