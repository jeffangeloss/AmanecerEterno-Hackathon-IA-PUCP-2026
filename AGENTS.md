# AGENTS.md · AmanecerEterno, Hackathon IA PUCP 2026

- Qué contiene: la entrada canónica del repositorio, con el estado, las reglas, el mapa, los comandos y las convenciones.
- Cuándo leerlo: antes de tocar cualquier archivo. Si se lee un solo archivo, es este.
- Actualizado: 6-dic-2026

## Qué es el proyecto

- El equipo AmanecerEterno, de 4 estudiantes de Ingeniería de Sistemas de la Universidad de Lima, compite en la Hackathon IA PUCP 2026 en Kaggle.
- El modelo del equipo convierte el GFS (Global Forecast System, pronóstico mundial en cuadros de 27 km) en mapas de 70 × 35 cuadros de 3 km.
- Cada mapa trae humedad relativa (RH), temperatura (T) y viento (U hacia el este, V hacia el norte) de Huaraz y el Callejón de Huaylas.
- El modelo imita al WRF (Weather Research and Forecasting), la simulación de referencia de 3 km. El WRF no es la realidad.
- Falta el producto, que corre ese mismo modelo con el GFS de hoy, bajado de Open-Meteo.

## Estado y fechas

- **Modelo cerrado.** El envío final es `sub_i00`, con 0,51381 de puntaje público, puesto 18 de 76 en la tabla pública del 6-dic (consulta en Kaggle, 6-dic-2026). No se reentrena.
- **Producto.** El equipo elige hoy entre A «Rancha al día con piso de seguridad» (recomendada) y B «Hora de vaciado». C es una línea dentro de A.
- **Inscripciones.** Cierran el lunes 7-dic a las 23:59 de Lima.
- **Cierre.** Martes 8-dic a las 23:59 de Lima (9-dic, 04:59 UTC), sin prórroga. Entran Kaggle, el repositorio público, el producto y el video de 5 minutos o menos.
- **Después.** Finalistas el jueves 10-dic. Final presencial el sábado 12-dic, de 2:00 a 5:00 p. m., en la FACI de la PUCP.
- Fuente de las fechas: sección «Fechas clave» de la plantilla oficial (`README.md`); el límite de 5 minutos del video sale de la Guía del participante (p. 7). El detalle del estado está en `docs/equipo/00_estado.md`.

## Reglas que no se rompen

1. **Modelo no decorativo.** Si el producto funciona igual sin el modelo, no cumple (Guía del participante, p. 5). Una interfaz que solo muestra la salida del modelo sobre datos de prueba tampoco es producto (Bases, p. 4).
2. **El mismo modelo del envío de Kaggle.** El producto carga `models/final` con `amanecer.final.Pronosticador` (Bases, p. 6, regla 7d). Si el modelo cambia, hay que volver a enviarlo a Kaggle.
3. **Solo datos oficiales para Kaggle.** El entrenamiento y el envío usan solo `data/` de la competencia. `app/backend/gfs_forecast.py` sirve solo al producto (Bases, p. 6).
4. **Nada de código de otros equipos.** Tampoco se comparten código ni predicciones con ellos (Bases, regla 7c).
5. **Sin secretos en el repo.** Ninguna clave, token ni credencial en el código ni en los textos. Las claves van en variables de entorno.
6. **Pesos fuera de GitHub.** `models/final` suma 652 MB en 39 archivos y ninguno pasa de 100 MB, el mayor tiene 46 MB (`models/final/manifest.json`). La plantilla pide Google Drive o Hugging Face con enlace en el `README.md` si los pesos pasan de 100 MB (sección 4); un Release de GitHub es otra vía. Sacarlos de GitHub es decisión del equipo y el destino sigue abierto (T02).
   - El `.gitignore` no excluye `*.pt` ni `*.npy` y vuelve a incluir `models/final/*.npz` (`!models/final/*.npz`, con `estaticos.npz`, derivado del DEM). Antes de `git add`, excluir `models/final`.
7. **Datos de la competencia fuera del repo.** `data/` no se sube y los datos no se redistribuyen, tampoco el DEM (modelo digital de elevación).
8. **Nada se inventa.** Cada cifra lleva su fuente, y lo que no tiene respaldo se escribe «no verificado».

## Mapa del repositorio

| Ruta | Qué es |
|---|---|
| `AGENTS.md` | Este archivo. `CLAUDE.md` y `GEMINI.md` lo importan; `.github/copilot-instructions.md` lo resume |
| `README.md` | Hoy es la plantilla oficial, con las convenciones; falta reescribirlo para el producto |
| `REPORTE_PRODUCTO.md` | Reporte de 6 preguntas; sigue como plantilla |
| `requirements.txt` | Versiones de las librerías (torch, numpy, pandas, jupyter) |
| `amanecer/` | Código del modelo; `amanecer/final.py` trae `Pronosticador` |
| `models/final/` | Los 39 archivos del modelo final (652 MB) y su `README.md` con la receta |
| `models/README.md` | Desactualizado, describe el envío 7 y un modelo viejo |
| `models/modelo.pt`, `models/normalizacion.npz` | Modelo inicial de la plantilla, no se usa |
| `train/submission_notebook.ipynb` | Cuaderno obligatorio, modos `pesos` y `completo` |
| `train/referencia_envio_final.zip` | CSV del envío final, para comparar. Adentro se llama `sub_s19t45_00utc.csv`, el nombre del envío 6, pero el contenido es `sub_i00` (`logs/notebook_pesos.log`, diferencia de T a las 12 UTC de 0,0005) |
| `train/probar_receta.py` | Pruebas de la receta con datos sintéticos |
| `app/backend/gfs_forecast.py` | Baja el GFS de Open-Meteo en el formato del modelo |
| `app/backend/ejemplo_producto.py` | De punta a punta, GFS de hoy, modelo y mapa de helada |
| `app/backend/generar_pronostico.py`, `generar_alertas.py` | Backend previo de helada en 8 lugares; no aplica el ajuste por hora I00, el ajuste viejo de las 12 UTC solo entra en julio y agosto (modo `auto`) y dice «envío 7» |
| `app/frontend/` | Solo `README.md` y `public/data/`; la página no existe todavía |
| `data/` | Datos oficiales bajados de Kaggle; no se suben |
| `logs/` | Registros locales, ignorados por git |
| `docs/equipo/` | La memoria del equipo, un tema por archivo |

## Si vas a hacer X, lee Y

| Si vas a | Lee |
|---|---|
| Ponerte al día | `docs/equipo/00_estado.md` |
| Revisar reglas, rúbrica o entregables | `docs/equipo/01_reto_reglas_rubrica.md` |
| Llamar al modelo desde código | `docs/equipo/02_modelo.md` y `models/final/README.md` |
| Bajar el GFS de hoy | `docs/equipo/03_gfs_open_meteo.md` |
| Elegir o explicar el producto | `docs/equipo/04_producto_opciones.md` |
| Responder por el granizo | `docs/equipo/04_producto_opciones.md` (sección Granizo) y `docs/equipo/tareas/T27_granizo.md` |
| Construir la opción A | `docs/equipo/05_diseno_opcion_a.md` |
| Tomar una tarea | `docs/equipo/06_tareas.md` y `docs/equipo/tareas/` |
| Instalar, reproducir el envío o medir tiempos | `docs/equipo/07_como_correr.md` |
| Citar una cifra | `docs/equipo/08_hallazgos.md` |
| Entender un término | `docs/equipo/09_glosario.md` |
| Saber por qué algo se decidió | `docs/equipo/10_decisiones.md` |

## Tres comandos básicos

```bash
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
AMANECER_MODO=pesos jupyter nbconvert --to notebook --execute train/submission_notebook.ipynb --ExecutePreprocessor.timeout=-1
python app/backend/ejemplo_producto.py --horas 24 --device auto
```

- El primero instala. El segundo reproduce el envío con los pesos y necesita los datos oficiales en `data/`. El tercero corre el modelo con el GFS de hoy.
- El segundo y el tercero necesitan `models/final` completo. En Windows, el entorno se activa con `.venv\Scripts\activate`.

## Convenciones de datos

- **Orden de variables.** `RH` (%), `T` (K), `U` (m/s), `V` (m/s), siempre en ese orden.
- **Filas.** En el GFS de 17 × 13 la fila 0 es el norte; en el WRF y el modelo, de 70 × 35, la fila 0 es el sur. La columna 0 es el oeste en ambos.
- **Tiempos.** Marcas `YYYYMMDDHH` en UTC. La hora de Perú es UTC − 5, así que las 00 UTC son las 7 p. m. de Perú.
- **Pantallas y textos.** Todo va en hora de Perú, con UTC entre paréntesis cuando importa.
- Fuente: sección «Convenciones» de la plantilla oficial (`README.md`).

## Cómo actualizar la memoria

1. Editar el archivo de `docs/equipo/` que toca y cambiar su línea «Actualizado».
2. Mantener cada archivo autocontenido, de 150 líneas o menos, con su fuente en cada cifra.
3. Correr el armado, que revisa secretos y rutas personales en `AGENTS.md` y `docs/equipo/` (no en el resto del repo) y escribe `CONTEXTO_PARA_IA.md` en la raíz.

```bash
python3 docs/equipo/armar_contexto.py
python3 docs/equipo/armar_contexto.py --solo-revisar
```

- Si el armado dice «BLOQUEADO», no escribe `CONTEXTO_PARA_IA.md`; se corrige la línea que señala antes de seguir.
- Los términos fijos, cada uno con una sola forma, están en `docs/equipo/09_glosario.md`.
