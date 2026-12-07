# T14. Elegir el cuadro de 3 km de cada caserío y precalcular dz

- Qué contiene: la ficha de la tarea T14, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Guardar en `app/backend/caserios.json`, para cada caserío, la fila y la columna del cuadro de 3 km y su dz.
- dz es la altura del cuadro de 3 km menos la altura del GFS, y sirve para el GFS corregido por altura.

## Por qué importa

- El cuadro más cercano queda en promedio 290 m más alto que el caserío (medición del equipo, 6-dic-2026, rev_corte.log). Sin este cuidado, el índice de los caseríos de ladera sale sesgado.
- El DEM de la competencia no se redistribuye, así que el repo guarda solo índices y dz, nunca el DEM.

## Archivos que toca

- `app/backend/caserios.json` y un script de una sola vez, por ejemplo `app/backend/precalcular_caserios.py` (nombre propuesto).

## Pasos

1. Correr en una máquina que tenga `data/static.npz` de la competencia.
2. Para cada caserío, mirar los 3 × 3 cuadros alrededor del más cercano y elegir el de altura más parecida a la del caserío.
3. Calcular dz con la orografía del GFS estimada en cajas de 0,25 grados, como `work/sc/producto_lab/corte/02_corte.py`, líneas 22 a 50 (fuera del repo).
4. Escribir en `caserios.json` solo la fila (0 a 69, fila 0 al sur), la columna (0 a 34) y dz en metros, junto al nombre y las coordenadas.
5. No escribir ningún valor del DEM, la altura absoluta del cuadro ni la diferencia de altura entre el cuadro y el caserío, porque con la altitud del caserío daría la altura del DEM.
6. Imprimir en pantalla, sin guardarlo, el dz del cuadro más cercano de cada caserío, para el criterio de aceptación.

## Criterio de aceptación

```bash
python -c "import json; c=json.load(open('app/backend/caserios.json')); print(all(0<=x['fila']<70 and 0<=x['col']<35 and 'dz_m' in x for x in c), len(c))"
```

- Imprime `True 17`.
- El dz del cuadro más cercano que imprime el script coincide con la tabla de `docs/equipo/05_diseno_opcion_a.md` (Huaraz −757 m, Marcará −1090 m). `caserios.json` guarda el cuadro elegido, que puede ser otro.

## Depende de

- T13.

## Fuentes

- `docs/equipo/05_diseno_opcion_a.md`, sección «Los 17 caseríos»; corte.log, línea 2 (medición del equipo, 6-dic-2026).
