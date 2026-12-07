# T01. Subir el trabajo del equipo al repositorio oficial

- Qué contiene: la ficha de la tarea T01, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- El repositorio oficial, creado desde la plantilla, recibe el código, el cuaderno, el reporte y el enlace a los pesos, y es público al cierre.
- El 6-dic el repositorio pasa a privado y recibe la primera subida, sin los pesos, sin `estaticos.npz` y sin `train/referencia_envio_final.zip`. La copia local de trabajo ya tiene `.git`, con el repositorio como `origin`.

## Por qué importa

- La URL del repositorio es el entregable B. Sin los cuatro entregables no hay preselección (`README.md`, sección 0).
- Mueve reproducibilidad (10 puntos) y el uso del modelo y funcionamiento (15 puntos).

## Archivos que toca

- Todo el repositorio, sobre todo `.gitignore`.

## Pasos

1. Confirmar con el integrante dueño del repositorio el permiso para cada subida. El repositorio es privado hasta el martes 8-dic y vuelve a público después de marcar los envíos finales de Kaggle, con margen antes de las 23:59 (`docs/equipo/10_decisiones.md`).
2. Trabajar en la copia local, que ya tiene `.git`, o en un clon del repositorio, y subir con commit y push.
3. Agregar al `.gitignore` la regla que decida T02, porque hoy no excluye `*.pt` ni `*.npy` y vuelve a incluir `models/final/*.npz` (`!models/final/*.npz`), con `estaticos.npz` (T07). Repetir `git add -n .` y comprobar que no entre `models/final`.
4. Revisar que no entren `.venv/`, `logs/`, `.orchestra/`, `.DS_Store`, `data/`, `gfs_cache*.npz`, `*.csv`, `.env` ni `kaggle.json`.
5. Revisar que ningún script lleve rutas absolutas ni datos de la máquina de cómputo, por ejemplo los `.ps1` y `.cmd` de `train/`, `train/experimentos.csv` y `models/final/README.md`.
   - Decidir si `train/referencia_envio_final.zip`, con las predicciones del test, va público (Bases, p. 6, regla 7c; T07).
6. Correr la revisión de la memoria, hacer commit y push.
7. El martes 8-dic, volver público el repositorio antes de T23 y del formulario (T12), y comprobarlo con `gh repo view <dueño>/<repositorio> --json visibility`. El enlace público a los pesos (T02) se abre en el mismo momento, porque con el cuaderno y los pesos otro equipo reproduce el envío.

```bash
python3 docs/equipo/armar_contexto.py --solo-revisar
grep -rniE "c:.users|ssh " --include=*.py --include=*.ps1 --include=*.cmd --include=*.md .
```

## Criterio de aceptación

```bash
git ls-files | grep -E "^models/final/.*\.(pt|npy|npz)$|^data/.*\.npz$|\.env$|kaggle\.json|^logs/"
gh api repos/<dueño>/<repositorio>/contents --jq '.[].name'
```

- El primer comando no imprime nada. `models/modelo.pt`, el modelo de la plantilla que T04 conserva, queda fuera del patrón.
- El segundo lista `amanecer`, `app`, `docs`, `models`, `train`, `README.md` y `REPORTE_PRODUCTO.md`.
- El armado de la memoria dice «Revision limpia».
- Al cierre, `gh repo view` da `PUBLIC`.

## Depende de

- T02 (dónde van los pesos) y T07 (si `estaticos.npz` se publica).

## Fuentes

- `.gitignore`; `README.md`, secciones 0 y 4; `docs/equipo/armar_contexto.py`.
