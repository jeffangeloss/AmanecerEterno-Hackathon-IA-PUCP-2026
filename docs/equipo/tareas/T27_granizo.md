# T27. Granizo

- Qué contiene: la ficha de la tarea T27, sobre el granizo, con pasos y criterio de aceptación.
- Cuándo leerlo: al armar la página, al escribir el guion del video o el `REPORTE_PRODUCTO.md`, o si el jurado pregunta por el granizo.
- Actualizado: 6-dic-2026

## Objetivo

- Dejar claro en la página, el video y el reporte que el producto no pronostica granizo, y usar el testimonio solo como motivación.

## Por qué importa

- El granizo es un daño real en el Callejón y el jurado lo puede preguntar. Un aviso de granizo no usaría el modelo, y en noviembre de 2026 el GFS no separa las tardes con granizo de las demás (`docs/equipo/04_producto_opciones.md`, sección Granizo).
- Cuesta cerca de media hora y no toca el núcleo de A.

## Archivos que toca

- La página de `app/frontend/` (T19), en la tarjeta del caserío o al pie.
- El guion del video y `REPORTE_PRODUCTO.md`, en los límites del producto.

## Pasos

1. Poner en la página una frase fija y visible, que dice «Este producto no pronostica granizo. Para el granizo, siga los avisos del SENAMHI.», con el enlace a la página de avisos del SENAMHI. Comprobar la URL al construir.
2. No agregar ninguna regla de granizo, ni con CAPE, ni con índice de elevación, ni con weather_code, ni un botón después del granizo.
3. En el guion, el testimonio dura de 15 a 20 s y sigue con el dato del pronóstico de papa del SENAMHI, que no descarta granizadas por la temporada (02949SENA-282, p. 1). Termina con una frase como «el granizo no se puede pronosticar con este modelo, la rancha sí».
4. El testimonio va sin nombre, parentesco, caserío exacto, fecha, foto ni voz de la persona, y solo con su permiso.
5. En `REPORTE_PRODUCTO.md`, en los límites, escribir que el modelo no pronostica lluvia ni granizo, que la lluvia que muestra la página es la del GFS de 27 km, rotulada como tal, y que el granizo queda fuera porque el modelo no lo ve.
6. Tener lista la respuesta al jurado. El modelo no ve el granizo, el GFS no separa las tardes con granizo y el SENAMHI ya da el aviso.

## Criterio de aceptación

```bash
grep -rniE "granizo" app/frontend/ | grep -viE "no pronostica granizo"
grep -niE "granizo" REPORTE_PRODUCTO.md
```

- El primer comando no imprime nada, porque la única mención del granizo en la página es la frase fija.
- El segundo imprime al menos una línea con el límite del granizo.
- El guion del video trae el testimonio anónimo y la frase de cierre, y nadie atribuye al modelo un dato de granizo.
