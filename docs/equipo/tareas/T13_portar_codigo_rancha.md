# T13. Subir al repo el código de referencia de la rancha

- Qué contiene: la ficha de la tarea T13, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Llevar al repositorio el código del índice de rancha del CIP (cip_85), sus pruebas, la lista de 17 caseríos y las funciones de la prueba de corte.
- Hoy ese código vive fuera del repo, en la carpeta `work/sc/` del equipo. Lo hace quien tenga esa carpeta.

## Por qué importa

- Sin este código no hay índice ni producto A. Es la primera tarea de A y mueve el uso del modelo y funcionamiento (15 puntos).

## Archivos que toca

- Nuevos `app/backend/rancha_indice.py`, `app/backend/test_rancha_indice.py`, `app/backend/rancha_malla.py` y `app/backend/caserios.json` (nombres propuestos).

## Pasos

1. Copiar de `work/sc/rancha_recon2/indice_andino/blight.py` a `rancha_indice.py` la tabla, `indice_banda`, `bu`, `ventanas`, `conteo_dia`, `bu_horario` y `aplicaciones`.
2. En `aplicaciones`, cambiar `acum > umbral` (línea 146) por `acum >= umbral`, como `aplic` de `work/sc/producto_lab/corte/02_corte.py`, líneas 70 a 76.
3. Dejar `min_dias` como parámetro, porque 5 o 7 días está sin decidir (T15). Quitar `wallin` y `UMB_WALLIN`.
4. Llevar a `rancha_indice.py` la función `suavizar` de `02_corte.py`, líneas 244 a 249.
5. Copiar `test_blight.py` como `test_rancha_indice.py` y agregar el caso «exactamente 30 BU aplican».
6. Pasar la lista `CASERIOS` de `work/sc/rancha_recon2/indice_andino/datos.py`, líneas 16 a 21, a `caserios.json`, con la fuente de cada fila.
7. Copiar `hacer_a_wrf` y `celdas` de `datos.py`, líneas 38 a 48, y `gfs_grad` de `02_corte.py`, líneas 53 a 59, a `rancha_malla.py`.
8. `rancha_malla.py` lee latitudes y longitudes de `models/final/estaticos.npz`, nunca de `data/static.npz`, y recibe dz ya calculado (T14).
9. Quitar rutas absolutas, la clase `Log` y toda lectura de archivos de `work/`.
10. En el docstring, quitar «otro agente» y «lab», y citar CIP, UC IPM y Fry (1983). Comprobar que la licencia del código del CIP permite la reimplementación (no verificado).

## Criterio de aceptación

```bash
python app/backend/test_rancha_indice.py
grep -nE "Path\(r'|wallin|static\.npz|Log\(" app/backend/rancha_indice.py app/backend/rancha_malla.py
python -c "import json; print(len(json.load(open('app/backend/caserios.json'))))"
```

- La prueba termina con «TODAS LAS PRUEBAS OK», el `grep` no imprime nada y el último comando imprime 17.
- Las pruebas solo usan numpy y pandas, así que corren en cualquier laptop.

## Depende de

- Ninguna. Desbloquea T14, T15, T16 y T22.

## Fuentes

- `docs/equipo/05_diseno_opcion_a.md`, secciones «Índice cip_85» y «Los 17 caseríos».
- Código fuera del repo `blight.py`, `test_blight.py`, `datos.py` y `02_corte.py` (medición del equipo, 5 y 6-dic-2026, test_blight.log y corte.log).
