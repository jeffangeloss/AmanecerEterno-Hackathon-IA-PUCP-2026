# Instrucciones para Copilot · AmanecerEterno, Hackathon IA PUCP 2026

Resumen autocontenido de `AGENTS.md`, que es la entrada canónica. La memoria completa está en `docs/equipo/`.

Actualizado: 6-dic-2026

## Proyecto

- El modelo del equipo convierte el GFS (pronóstico mundial en cuadros de 27 km) en mapas de 70 × 35 cuadros de 3 km de Huaraz y el Callejón de Huaylas.
- Cada mapa trae humedad relativa (RH), temperatura (T) y viento (U, V). El modelo imita al WRF, la simulación de referencia de 3 km, que no es la realidad.
- El modelo está cerrado. Envío final `sub_i00`, 0,51381 de puntaje público; no se reentrena.
- Falta el producto, que corre el mismo modelo con el GFS de hoy de Open-Meteo. El equipo elige entre A «Rancha al día con piso de seguridad» (recomendada) y B «Hora de vaciado».
- Cierre el martes 8-dic-2026 a las 23:59 de Lima. Final presencial el sábado 12-dic.

## Reglas que no se rompen

- El modelo no es decorativo. Si el producto funciona igual sin él, no cumple.
- El producto usa el mismo modelo del envío de Kaggle, `models/final`, cargado con `amanecer.final.Pronosticador`.
- Kaggle usa solo los datos oficiales de `data/`. `app/backend/gfs_forecast.py` sirve solo al producto.
- Nada de código ni predicciones de otros equipos.
- Ninguna clave, token ni credencial en el repo; las claves van en variables de entorno.
- Los pesos (652 MB) van fuera de GitHub, con enlace en el `README.md`. Los datos de la competencia no se suben.

## Llamar al modelo

```python
from amanecer.final import Pronosticador
p = Pronosticador('models/final', device='auto')   # se crea una vez
Y = p.predecir(X, times, salida=horas)             # (n_salida, 70, 35, 4) float32
```

- `X` tiene forma (n, 17, 13, 4), float32, en unidades físicas, con la fila 0 al norte.
- `times` son marcas `YYYYMMDDHH` en UTC. El GFS de entrada cubre 6 h antes y 6 h después de cada hora de `salida`.
- `Y` tiene la fila 0 al sur y la columna 0 al oeste.

## Convenciones

- Variables en orden `RH` (%), `T` (K), `U` (m/s), `V` (m/s).
- La hora de Perú es UTC − 5, así que las 00 UTC son las 7 p. m. de Perú. Las pantallas van en hora de Perú.
- Términos fijos «el modelo», «el WRF», «el GFS tal cual» (crudo en los archivos), «el GFS corregido por altura» (con gradiente en los archivos) y «cuadro de 3 km».

## Comandos

```bash
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
AMANECER_MODO=pesos jupyter nbconvert --to notebook --execute train/submission_notebook.ipynb --ExecutePreprocessor.timeout=-1
python app/backend/ejemplo_producto.py --horas 24 --device auto
python3 docs/equipo/armar_contexto.py
```

## Dónde leer más

- Estado en `docs/equipo/00_estado.md`, modelo en `docs/equipo/02_modelo.md` y GFS en `docs/equipo/03_gfs_open_meteo.md`.
- Producto en `docs/equipo/04_producto_opciones.md` y `docs/equipo/05_diseno_opcion_a.md`; tareas en `docs/equipo/06_tareas.md`.
