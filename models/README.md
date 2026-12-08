# models/

Aquí van los pesos del modelo final del equipo AmanecerEterno, los mismos que generaron los envíos finales de Kaggle y que carga el producto.

## models/final

La subcarpeta `final/` guarda 39 archivos (652 MB, el mayor de 46 MB): 30 U-Net, el MOS global y el local, el especialista de las 00 UTC, las estadísticas y la climatología horaria y el DEM derivados (`estaticos.npz`), `config.json` y `manifest.json` (MD5 y tamaño de cada archivo). `amanecer.final.Pronosticador` los carga sin la data de Kaggle. La receta y la verificación están en `final/README.md`.

El producto usa **`sub_i00`**, el envío 6 más la corrección I00 (puntaje público 0,51381). El envío 7 (`sub_s19t45_00utc_T12`, 0,51291) es el mismo ensamble con T − 0,4 K a las 12 UTC; ambos CSV los escribe `train/submission_notebook.ipynb`.

## Descarga de los pesos

Los pesos no van en el repositorio sino en el Release [pesos-v1](https://github.com/jeffangeloss/AmanecerEterno-Hackathon-IA-PUCP-2026/releases/tag/pesos-v1) (`models_final.zip`). Desde la raíz del repositorio:

```bash
python models/descargar_pesos.py
```

El guion usa solo la biblioteca estándar, extrae en `models/final` y verifica cada archivo contra `final/manifest.json`. Si los 39 archivos ya coinciden, no baja nada; con `--verificar` solo comprueba, sin red.

`modelo.pt` y `normalizacion.npz` son el modelo inicial de la plantilla y no se usan.
