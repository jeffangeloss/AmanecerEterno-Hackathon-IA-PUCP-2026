# 07. Cómo correr

- Qué contiene: instalar, bajar los datos oficiales, reproducir el envío en modo pesos o completo, correr el modelo con el GFS de hoy en CPU o GPU y los tiempos medidos.
- Cuándo leerlo: al clonar el repositorio, antes de grabar la demo o de probar el `README.md` con alguien ajeno.
- Actualizado: 6-dic-2026

## Términos de este archivo

- El modelo convierte el GFS (pronóstico mundial en cuadros de 27 km) en mapas de 70 × 35 cuadros de 3 km. Sus pesos están en `models/final`.
- «Datos oficiales» son los archivos de la competencia en Kaggle. «Modo pesos» usa los pesos guardados; «modo completo» reentrena todo.
- Todos los comandos se corren desde la raíz del repositorio clonado.

## 1. Instalar

```bash
python -m venv .venv
source .venv/bin/activate          # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

- `requirements.txt` fija `numpy==2.5.5`, `pandas==3.1.1`, `matplotlib==3.11.2`, `requests==2.34.2` y las librerías de Jupyter, con `torch>=2.14.1`.
- El equipo corre con Python 3.12 y 3.14. La instalación limpia en una máquina nueva no está probada (no verificado).
- Sin GPU NVIDIA, `torch` corre en CPU. Para una instalación más liviana se puede usar el índice CPU de PyTorch (no probado).

## 2. Los pesos del modelo

- `models/final` tiene 39 archivos y 652 MB (`models/final/manifest.json`). Ninguno pasa de 100 MB, el mayor tiene 46 MB. La plantilla pide enlace solo si los pesos pasan de 100 MB (`README.md`, sección 4); sacarlos de GitHub es decisión del equipo y el destino sigue abierto (T02).
- El enlace de descarga todavía no existe; cuando exista estará en el `README.md`. Los archivos se copian a `models/final/`.
- Para comprobar que llegaron completos, se comparan los MD5 con `manifest.json` (comando no probado).

```bash
python3 -c "import hashlib,json,pathlib; d=pathlib.Path('models/final'); m=json.load(open(d/'manifest.json'))['archivos']; print(sum(hashlib.md5((d/k).read_bytes()).hexdigest()==v['md5'] for k,v in m.items()), 'de', len(m), 'coinciden')"
```

- Si el resultado es «39 de 39 coinciden», los pesos están bien.

## 3. Bajar los datos oficiales

```bash
pip install kaggle
kaggle competitions download -c hackathon-ia-pucp-2026
unzip hackathon-ia-pucp-2026.zip -d data/
```

- Hace falta una cuenta de Kaggle inscrita en la competencia, con su credencial configurada fuera del repo.
- Quedan en `data/` los archivos `train.npz`, `test.npz`, `static.npz` y `sample_submission.csv`. `data/` no se sube (plantilla, `README.md`, sección 1).
- Los datos oficiales solo hacen falta para el cuaderno. El producto no los necesita.

## 4. Reproducir el envío, modo pesos

```bash
AMANECER_MODO=pesos jupyter nbconvert --to notebook --execute train/submission_notebook.ipynb --ExecutePreprocessor.timeout=-1
```

- Sin `--inplace`, nbconvert escribe `train/submission_notebook.nbconvert.ipynb` y no guarda las salidas en el cuaderno que pide la plantilla; para guardarlas, se agrega `--inplace`.
- Carga `models/final`, predice las 792 horas de los días de evaluación y escribe `train/submission.csv`.
- Compara el CSV con `train/referencia_envio_final.zip`, el envío final de 0,51381, y exige una diferencia máxima menor que 1e-3.
- Si todo va bien, el registro termina con «OK: el modo pesos reproduce el envio final».
- En GPU tarda 29 s, con una diferencia máxima de 5,5e-4 y 0 filas distintas de 646 800 (medición del equipo, 4-dic-2026, `notebook_pesos.log`).
- **Riesgo en CPU.** En CPU, RH puede diferir del envío hasta en 0,003 (`models/final/README.md`). El chequeo de 1e-3 podría fallar sin que el modelo esté mal. No probado.
- Correrlo en Kaggle o Colab no está probado (no verificado). En Kaggle, el cuaderno busca los datos en `/kaggle/input/hackathon-ia-pucp-2026`.

## 5. Reproducir el envío, modo completo

```bash
AMANECER_MODO=completo AMANECER_SALIDA=submission_completo.csv jupyter nbconvert --to notebook --execute train/submission_notebook.ipynb --ExecutePreprocessor.timeout=-1
```

- También lee `models/final/config.json` (celda 10); sin ese archivo falla con `FileNotFoundError`.
- Entrena 20 U-Net de validación y 30 finales, ajusta la MOS y el especialista, calcula el ajuste por hora I00 y escribe `models/final_reentrenado` (ignorado por git).
- U-Net es una red neuronal que dibuja un mapa más fino; MOS es una regresión que corrige el GFS. El detalle está en `docs/equipo/02_modelo.md`.
- En una GPU, con 2 procesos a la vez, tarda 89,2 min (medición del equipo, 5-dic-2026, `notebook_completo.log`).
- La métrica interna del cuaderno da 0,4109 para el envío 6 reentrenado y 0,4166 con el ajuste por hora I00 (misma medición).
- El resultado difiere de `sub_i00`, con un RMSE de la diferencia de 0,22 en RH, porque el entrenamiento en GPU no es determinista. Es lo esperado.
- Sin GPU tarda muchas veces más; no está medido. Ahí el chequeo de 1e-3 no aplica.
- Para probar el flujo rápido, se usa una semilla y una época, con un sufijo para no mezclar carpetas.

```bash
AMANECER_MODO=completo AMANECER_SEMILLAS=0 AMANECER_EPOCAS_MAX=1 AMANECER_SUFIJO=_prueba jupyter nbconvert --to notebook --execute train/submission_notebook.ipynb --ExecutePreprocessor.timeout=-1
```

- Otras variables son `AMANECER_PROCESOS`, `AMANECER_DATA`, `AMANECER_REF` y `AMANECER_DEVICE` (`train/submission_notebook.ipynb`, celda 2, contando desde 0).
- La celda 0 del cuaderno dice que el modo por defecto es `pesos`, pero el código usa `completo`. Corregirlo es una tarea pendiente.

## 6. Correr el modelo con el GFS de hoy

```bash
python app/backend/gfs_forecast.py                                    # baja 24 h de pronóstico más 2 pasadas, sin modelo
python app/backend/ejemplo_producto.py --horas 24 --device cpu        # o --device cuda
python app/backend/ejemplo_producto.py --desde 2024-03-01 --hasta 2024-03-02   # fechas pasadas
```

- `ejemplo_producto.py` baja el GFS con 6 h de contexto a cada lado, corre el modelo con el ajuste por hora I00 y guarda `app/backend/salidas/alerta_heladas.png`.
- No necesita los datos oficiales, solo `models/final` e internet. Las horas del título van en hora de Perú.
- `app/backend/generar_pronostico.py` escribe `app/frontend/public/data/pronostico.json`, pero hoy no aplica el ajuste por hora I00. No usarlo para el producto hasta corregirlo.
- `app/backend/generar_alertas.py` lee ese JSON y escribe alertas de helada con umbrales provisionales; no corre el modelo.

## 7. Pruebas sin datos

```bash
python train/probar_receta.py
```

- Prueba la receta con datos sintéticos, en minutos, en CPU o GPU. No lee `data/`, pero su primera prueba necesita `models/final/config.json` (`train/probar_receta.py`, `test_receta_igual_a_config_final`).
- `train/verificar_final.py`, `train/exportar_final.py` y `train/replay_envio7.py` necesitan archivos que no están en el repo. No corren desde un clon.

## 8. Tiempos medidos

| Caso | GPU | CPU de 20 hilos |
|---|---|---|
| Cargar el modelo | 1,9 s (3,3 s la primera vez) | 1,6 s |
| 48 horas del modelo | 1,06 s | 44 s |
| 7 días (168 mapas) | 3,0 a 3,4 s | 151 s, 2,1 GB de RAM |
| Bajar 196 horas del GFS | 32 s, en una sola medición | no medido |
| Modo pesos | 29 s | no medido |
| Modo completo | 89,2 min | no medido |

- Fuentes: medición del equipo, 4 a 6-dic-2026 (`bench.log`, `bench_cpu.log`, `rev_tiempos.log`, `01_descarga.log`, `notebook_pesos.log`, `notebook_completo.log`).
- La descarga depende de la red y no del procesador.
- Los tiempos son de una sola máquina de escritorio con GPU. En una laptop pueden ser otros.
