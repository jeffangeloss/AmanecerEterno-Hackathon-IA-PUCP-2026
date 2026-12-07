# T15. Piso de seguridad, niveles y mensajes

- Qué contiene: la ficha de la tarea T15, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Una función da, por caserío, quién marca el aviso, el mensaje y el nivel del semáforo.
- El equipo cierra tres decisiones abiertas antes de fijar el código.

## Por qué importa

- El piso de seguridad es la promesa de A. El modelo nunca apaga un aviso del GFS. Mueve valor al usuario (20 puntos) y uso del modelo (15 puntos).

## Archivos que toca

- `app/backend/rancha_indice.py` y `app/backend/test_rancha_indice.py`.

## Decisiones abiertas

- Qué GFS hace de piso. Con el GFS tal cual, esta semana salen 6 «Revise» y 1 «Proteja»; con el GFS corregido por altura, solo Carachuco (medición del equipo, 6-dic-2026, corte.log).
- Los umbrales de los 4 niveles del semáforo. Son propios y se muestran en pantalla.
- El mínimo entre aplicaciones, 5 días (UC IPM) o 7 (CIP).

## Pasos

1. Anotar las tres decisiones en `docs/equipo/10_decisiones.md`.
2. Escribir la función con la regla de 30 BU o más para el modelo y para el GFS del piso.
3. Devolver uno de cuatro casos en el campo `lo_marca` (`modelo_y_gfs`, `solo_modelo`, `solo_gfs` o `ninguno`), con estos mensajes exactos.
   - El modelo y el GFS, o solo el modelo, dan «Proteja el cultivo», con la mañana sugerida (T22).
   - Solo el GFS da «Revise el cultivo en los próximos 3 días».
   - Ninguno da nivel bajo, con el orden de los caseríos por BU del modelo.
4. Agregar una prueba por cada caso.
5. Remitir a la etiqueta del producto y al SENASA, sin dosis ni marcas.

## Criterio de aceptación

```bash
python app/backend/test_rancha_indice.py
grep -rniE "no fumigue|brote" app/backend/rancha_indice.py
```

- Las pruebas pasan con los cuatro casos y el `grep` no imprime textos para el usuario con esas palabras.
- El nivel y su regla se pueden mostrar en la tarjeta del caserío.

## Depende de

- T13 y las tres decisiones del equipo.

## Fuentes

- `docs/equipo/05_diseno_opcion_a.md`, sección «Piso de seguridad»; `docs/equipo/04_producto_opciones.md`.
