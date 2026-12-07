# T07. Decidir si estaticos.npz se publica

- Qué contiene: la ficha de la tarea T07, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Decidir si `models/final/estaticos.npz` puede ir al repositorio público o si se recalcula desde el `static.npz` de cada usuario.

## Por qué importa

- `estaticos.npz` trae canales derivados del DEM de la competencia; el canal 0 es el DEM estandarizado (`models/final/README.md`, sección «Límites»).
- Los datos de la competencia no se redistribuyen (regla 7 de `AGENTS.md`). Un error aquí arriesga el cumplimiento de las bases.
- El `.gitignore` deja fuera `models/final/*.npz` y `models/normalizacion.npz` hasta esta decisión.
- `unet_stats.npz`, `mos_local.npz`, `especialista00.npz` y `models/normalizacion.npz` traen estadísticas derivadas de los datos de entrenamiento, como la climatología horaria del WRF. También van en la consulta.
- `train/referencia_envio_final.zip` trae las predicciones del test, y las Bases prohíben compartir predicciones con otros equipos (regla 7c).

## Archivos que toca

- `models/final/estaticos.npz`, `amanecer/geometria.py`, `amanecer/final.py` y `.gitignore`, solo si la decisión cambia algo.

## Pasos

1. Leer las bases sobre redistribución de datos y derivados, y sobre publicar predicciones del test.
2. Si hay duda, preguntar a la organización por el canal oficial y guardar la respuesta.
3. Si no se publica, recalcular esos canales al cargar desde `data/static.npz`, comprobado por hash, y excluir el archivo en `.gitignore`.
4. Anotar la decisión en `docs/equipo/10_decisiones.md`.

## Criterio de aceptación

- La decisión está escrita en `docs/equipo/10_decisiones.md`, con fecha y fuente.
- Si el código cambia, el modo `pesos` del cuaderno sigue terminando con «OK: el modo pesos reproduce el envio final».

```bash
AMANECER_MODO=pesos jupyter nbconvert --to notebook --execute train/submission_notebook.ipynb --ExecutePreprocessor.timeout=-1 --output prueba_pesos.ipynb
```

## Depende de

- La lectura de las bases y la decisión del equipo.

## Fuentes

- `models/final/README.md`, sección «Límites»; `.gitignore`; `AGENTS.md`, regla 7.
