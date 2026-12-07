# models/

Aquí van los **pesos de tu modelo final**: los mismos que generaron tu submission de Kaggle y que carga tu producto.

## models/final (envío 7, público 0,51291)

La subcarpeta `final/` guarda el modelo del mejor envío (20 U-Net sin atajo, 10 U-Net con atajo GFS, MOS global y local con recencia, especialista de las 00 UTC y la corrección de T a las 12 UTC), que `amanecer.final.Pronosticador` carga sin la data de Kaggle. Su contenido, la receta y la verificación están en `final/README.md`, y el MD5 de cada archivo en `final/manifest.json`. Pesa 652 MB en 39 archivos, el mayor de 46 MB, así que cada archivo queda bajo el límite de 100 MB de GitHub aunque el total conviene subirlo con Git LFS o a un almacenamiento externo con link.

Lo que sigue describe el blend anterior de 3 semillas, cuyos archivos no están en esta carpeta; `amanecer.Pronosticador` usa el baseline `modelo.pt` mientras falten.

El modelo final es un **blend por variable de una U-Net (promedio de 3 semillas) y un MOS** (ridge sobre PCA del GFS), recortado al rango de Y en train. Lo genera `train/submission_notebook.ipynb`:

| Archivo | Contenido |
|---|---|
| `unet_s0.pt`, `unet_s1.pt`, `unet_s2.pt` | `state_dict` de `amanecer.UNet` (ctx 3, 64/128/256 canales, EMA), entrenada con train+val |
| `mos.npz` | MOS en float32: medias, desviaciones, componentes PCA (884×128), `W` del ridge, climatología, lags y alfa |
| `blend.json` | pesos `w` por variable (`pred = w·UNet + (1−w)·MOS`), recorte `clip_min`/`clip_max`, lags, configuración de la U-Net y scores de validación |
| `normalizacion.npz` | media/desviación del GFS, climatología horaria y desviación de la anomalía de Y (train+val) |
| `modelo.pt` | baseline del starter; `amanecer.Pronosticador` lo usa solo si faltan `unet_s*.pt`, `mos.npz` o `blend.json` |

- Guarda solo los pesos, sin el estado del optimizador. Por ejemplo, en PyTorch: `torch.save(model.state_dict(), "models/unet_s0.pt")`.
- Tamaño aproximado con 3 U-Net + MOS: 100 MB en total (cada archivo queda bajo el límite de 100 MB de GitHub; `mos.npz` ronda 47 MB). Si el total o algún archivo pasa del límite, súbelos a Google Drive o Hugging Face, con acceso para cualquiera con el link, y pon el link en el README principal y aquí.
- Verificación sin reentrenar: `python train/verificar_blend.py` (U-Net 0.3606, MOS 0.3475 y blend 0.3843 en validación) y `python train/verificar_pronosticador.py`.

Link a los pesos (solo si no están en esta carpeta): [pegar link]
