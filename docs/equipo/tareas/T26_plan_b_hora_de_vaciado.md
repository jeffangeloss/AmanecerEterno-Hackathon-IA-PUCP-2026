# T26. Plan B, Hora de vaciado (solo si el equipo elige B)

- Qué contiene: la ficha de la tarea T26, para la opción B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Solo si el equipo elige B. Un producto dice al residente de obra qué día y hasta qué hora vaciar concreto en su cuadro de 3 km.
- Si el equipo elige A, esta ficha no se toca.

## Por qué importa

- Reemplaza a A entero y cambia todas las tareas de A. Su valor depende de que el modelo le gane al GFS corregido por altura frente a la medición del aeropuerto de Anta.

## Archivos que toca

- `app/backend/vaciado.py` y `app/frontend/` (nombres propuestos). No hay código previo.

## Pasos

1. Bajar el reporte meteorológico del aeropuerto de Anta (METAR, estación SPHZ).
2. Calcular la evaporación de la losa en kg/m² por hora con temperatura, humedad y viento, para el modelo, el GFS corregido por altura y la medición.
3. Comparar las tres fuentes en las tardes (12 a 4 p. m.) desde el 20-nov y decidir si B sigue.
4. Si sigue, marcar riesgo con 0,5 kg/m² por hora o más y fisura muy probable con 1,0 o más, como el manual del SENCICO (jun-2023, pp. 63 y 64) y la propuesta de norma E.060 de 2019 (5.11.3 y 5.14.2). Los conteos de B (48 de 66 horas) usan 0,5 o más (juicio.json).
5. Página con el cuadro de 3 km de la obra, el día y la hora límite para vaciar, y la medición de Anta como testigo.

```bash
curl -s "https://aviationweather.gov/api/data/metar?ids=SPHZ&hours=400&format=raw" | head
```

## Criterio de aceptación

- Una tabla compara, en las mismas horas de tarde, las horas con 0,5 kg/m² por hora o más del modelo, del GFS corregido por altura y de la medición.
- Si el modelo no se acerca más a la medición que el GFS corregido por altura, B se descarta y se anota en `docs/equipo/10_decisiones.md`.

## Depende de

- La decisión del equipo de cambiar a B y T02 para correr el modelo.

## Fuentes

- `docs/equipo/04_producto_opciones.md`, opción B.
- El 4-dic a las 2 p. m. (19 UTC), la medición da 1,12 kg/m² por hora y el GFS 0,09 (medición del equipo, 6-dic-2026, juicio.json).
- La ventaja sale casi toda del viento, la variable más débil del modelo (medición del equipo, 6-dic-2026, LISTA_CORTA.md).
