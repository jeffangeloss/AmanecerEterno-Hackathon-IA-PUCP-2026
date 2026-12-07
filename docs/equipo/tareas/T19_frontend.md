# T19. Construir la página estática

- Qué contiene: la ficha de la tarea T19, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Una página sin paso de compilación (`index.html`, `app.js`, `estilo.css`) lee `rancha.json` y muestra los seis bloques del diseño.

## Por qué importa

- Es lo que ve el jurado en el video y en la final del 12-dic. Mueve valor al usuario (20 puntos), originalidad (10) y video (10).

## Archivos que toca

- `app/frontend/index.html`, `app/frontend/app.js`, `app/frontend/estilo.css`, `app/backend/formato/rancha_ejemplo.json` (nuevo) y su copia `app/frontend/public/data/rancha.json`, que T16 reemplaza.

## Pasos

1. Escribir a mano `rancha_ejemplo.json` con el formato de `docs/equipo/05_diseno_opcion_a.md`, para no esperar a T16, y copiarlo a `app/frontend/public/data/rancha.json`, porque el servidor del criterio solo sirve `app/frontend/`.
2. Fijar primero el sistema visual (colores, tipografía y componentes) en `app/frontend/MASTER.md` y después la pantalla.
3. Mapa con Leaflet desde un CDN, teselas de OpenStreetMap y un canvas para los 70 × 35 cuadros de 3 km, con selector de día (hoy a +6).
4. Interruptor «modelo / GFS 27 km», que cambia el mapa y el semáforo.
5. Tarjeta del caserío con semáforo, mensaje, regla del nivel y barras diarias del modelo frente al GFS.
6. Línea de la mejor mañana para fumigar (T22), formulario «¿Cuándo protegió por última vez?» con su acumulado, botón de WhatsApp (T21) y panel «¿Por qué el modelo?» (T20).
7. Rótulos visibles «lluvia del GFS de 27 km» e «índice de condiciones favorables, no pronóstico de brotes».
8. Todas las horas en hora de Perú, nunca UTC.

## Criterio de aceptación

```bash
cd app/frontend && python -m http.server 8000
```

- `http://localhost:8000` abre la página sin instalar nada más.
- El interruptor cambia el mapa y el semáforo, y ninguna hora aparece en UTC.
- Los dos rótulos son visibles sin hacer clic.

## Depende de

- El formato de `rancha.json`. Con el ejemplo a mano, puede avanzar en paralelo a T16.

## Fuentes

- `docs/equipo/05_diseno_opcion_a.md`, secciones «Arquitectura» y «Formato de salida».
