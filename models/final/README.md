# models/final

Esta carpeta guarda el modelo final del equipo AmanecerEterno, que es el envío 6 de Kaggle más la corrección I00 (puntaje público 0,51381, archivo `sub_i00.zip`). `amanecer.final.Pronosticador` lo carga y lo corre sobre el pronóstico del Global Forecast System (GFS) en vivo sin leer `train.npz`, `test.npz`, `static.npz` ni `sample_submission.csv`. La salida es el campo del modelo Weather Research and Forecasting (WRF) a 3 km, con humedad relativa (RH, %), temperatura (T, K) y viento (U y V, m/s).

```python
from amanecer.final import Pronosticador

p = Pronosticador('models/final')          # cuda si hay GPU, si no cpu; se crea una vez
Y = p.predecir(X, times, salida=horas)     # (n_salida, 70, 35, 4) float32, fila 0 = sur
```

`X` es el GFS en unidades físicas con forma (n, 17, 13, 4) y la fila 0 al norte, y `times` son marcas `YYYYMMDDHH` en UTC, sin repetir y en cualquier orden. El contexto temporal se busca en toda la serie, así que el GFS de entrada debe cubrir desde 6 horas antes hasta 6 horas después de las horas de `salida`. La U-Net usa t-2 y t-1 y, si falta una, repite t; el MOS (Model Output Statistics) usa t-6 a t+6 y, si falta una hora, camina hacia t. Con `correccion_i00=False` la salida es el envío 6 (0,51119). El nombre anterior `correccion_12utc` sigue aceptándose como alias.

## Receta

| Paso | Qué hace | Origen en work/ |
|---|---|---|
| 1 | `cnn` promedia 20 U-Net sin atajo (`full40s20_*`, `full19_*`, versiones base y con terreno) | `train_v2.py --full` |
| 2 | `extra` promedia 10 U-Net que suman la anomalía del GFS interpolado escalada por una pendiente por píxel (`full19skip_*`) | `train_v2.py --skip --full` |
| 3 | `mos_global` aplica un ridge sobre 384 componentes principales del GFS en 9 desfases, con pesos de recencia de 45 días | `mos3_train.py --tau 45` |
| 4 | `mos_local` aplica un ridge por píxel sobre las 4 celdas GFS vecinas en 9 desfases | `mos3_train.py --tau 45` |
| 5 | El blend pondera los cuatro componentes por variable con `pesos4` y recorta al rango de Y de train | `blend_comp.py`, `blend4_skip19_tau45.json` |
| 6 | A las 00 UTC reemplaza el blend por el especialista, un ridge por píxel sobre las 4 esquinas del GFS de esa hora, después del recorte y con solo RH limitada a [0, 100] | `eda/eda_tiempo_e_sub00.py`, `empalmar_00utc.py` |
| 7 | Corrección I00 a las 12, 15, 18 y 21 UTC: suma `c(h)` a T y corrige RH por Clausius-Clapeyron (sección siguiente) | `sc/backtest/armar_i00.py`, `amanecer.final.aplicar_i00` |

Los pesos de `pesos4` siguen el orden [cnn, mos_global, mos_local, extra], con RH [0; 0,4; 0,2; 0,4], T [0; 0,2; 0,3; 0,5], U [0,3; 0,3; 0; 0,4] y V [0,6; 0,1; 0,1; 0,2].

## Corrección I00

En las filas con hora UTC h en {12, 15, 18, 21}, `T = T + c(h)` y `RH = clip(RH - RH * 17,67 * 243,5 / (T_antes - 273,15 + 243,5)^2 * c(h), 0, 100)`, con `T_antes` la temperatura antes de sumar `c(h)`. El segundo término mantiene constante la humedad específica al mover T (derivada de la presión de vapor de saturación de Magnus). El coeficiente es `c(h) = 0,7 * b_T(h)`, donde `b_T(h)` es la media de dominio y de días de (Y - envío 6)[T] en la validación oficial (t >= 2024061600) a la hora h.

| Hora UTC | 12 | 15 | 18 | 21 |
|---|---|---|---|---|
| `b_T` (K) | -0,44176 | -0,34450 | -0,27746 | -0,16013 |
| `c` (K) | -0,30923 | -0,24115 | -0,19422 | -0,11209 |

Los coeficientes viven en `config.json`, bloque `correccion_i00`, y reemplazan al `correccion_12utc` (T - 0,4 K a las 12 UTC) del envío 7, que ya no se aplica. `amanecer/final.py` mantiene la constante `Pronosticador.c12` solo porque `app/backend` la lee para su corrección estacional propia.

## Reentrenamiento

`train/submission_notebook.ipynb` con `MODO = 'completo'` reentrena las 30 U-Net, el MOS y el especialista desde la data oficial, calcula los coeficientes I00 con modelos entrenados solo con t < 2024061600 y exporta un paquete con este mismo formato a `models/final_reentrenado`. El código está en `amanecer/receta.py`, `amanecer/entrenar.py` y `amanecer/paquete.py`. Con `MODO = 'pesos'` predice el test con esta carpeta y compara contra `train/referencia_envio_final.zip`.

## Archivos

| Archivo | Contenido |
|---|---|
| `unet/*.pt` (30) | `state_dict` (EMA de la última época) de cada U-Net, copia byte a byte de work/; ctx 3 y w 64, con 5 canales estáticos (base) o 20 (con terreno) |
| `unet_stats.npz` | `mu_x`, `sd_x`, climatología horaria `clim` (24, 70, 35, 4), `anom_sd`, `anom_sd_skip`, climatología del GFS interpolado `gfs_clim` y pendiente del atajo `slope` (70, 35, 4) |
| `estaticos.npz` | rejilla de `grid_sample`, los 20 canales estáticos en z-score, latitudes y longitudes, celdas del MOS local y del especialista |
| `mos_global_pca.npz` | media, desviación y componentes principales `V` (884, 384) |
| `mos_global_W0.npy` a `W2.npy` | filas 0-1151, 1152-2303 y 2304-3480 de los coeficientes del MOS global (3481, 9800), partidos para que ningún archivo pase de 50 MB |
| `mos_local.npz` | coeficientes por píxel `W` (2450, 169, 4) en float64 |
| `especialista00.npz` | `mu`, `sd`, `W` y `Tm` del especialista de las 00 UTC (2450 píxeles, 16 rasgos) |
| `config.json` | lista ordenada de redes, k, alfas, tau, desfases, pesos del blend, rango de recorte, especialista y corrección I00 |
| `manifest.json` | MD5 y tamaño de cada archivo, versiones, MD5 de los guiones fuente y resultado de cada chequeo de la exportación |

El total es de 652 MB y el archivo mayor pesa 46 MB. Ningún arreglo guarda filas de X, Y ni series de tiempo de la competencia; todos son estadísticas derivadas o coeficientes.

## Cómo se generó y cómo se verifica

`train/exportar_final.py` recalcula en la PC del IA LAB las estadísticas y los coeficientes con la aritmética literal de los guiones de work/. Antes de escribir, compara cada pieza con lo que produjo el envío. El MOS global y el local coinciden bit a bit con `mos3g_tau45_test.npy` y `mos3l_tau45_test.npy`, el especialista coincide bit a bit con las filas 00 UTC de `sub_todo20_00utc.csv`, y la pendiente media y la desviación residual del atajo coinciden con el log de entrenamiento. La interpolación del GFS que alimenta `gfs_clim` y `slope` corre en CUDA, como en `train_v2.py`. `train/replay_envio7.py` rehace los tres CSV desde los `*_test.npy` de work/ y los reproduce sin ninguna fila distinta.

`train/verificar_final.py` (escrito para el envío 7, así que su comparación con el envío 7 ya no aplica; la del envío 6 sigue vigente con `correccion_i00=False`) compara el paquete con esos CSV usando el mismo mapeo de filas y el mismo redondeo a 3 decimales de `blend_comp.py`, y deja el detalle en `logs/verificar_final.json` (CPU) y `logs/verificar_final_gpu128.json` (CUDA, lotes de 128).

| Dispositivo | Envío 6 (`sub_s19t45_00utc.csv`) | Envío 7 (`sub_s19t45_00utc_T12.csv`) | Cota de cambio del puntaje |
|---|---|---|---|
| CUDA, lotes de 128 | 0 filas distintas de 646 800 | 464 valores de T a las 12 UTC difieren en 0,001 | 3e-6 |
| CPU | 228 626 filas distintas, 31 valores de RH difieren en 0,003 y el resto en 0,002 o menos | 228 708 filas distintas, 31 valores de RH difieren en 0,003 y el resto en 0,002 o menos | 8,4e-5 |

En CUDA con lotes de 128, que es el lote de `train_v2.predict`, los cinco componentes coinciden bit a bit con los del envío. Los 464 valores del envío 7 salen del orden de redondeo, porque `ajustar_hora.py` resta 0,4 K a un valor ya redondeado a 3 decimales y el paquete devuelve float32 sin redondear. En CPU la convolución corre en FP32, mientras que cuDNN corrió el envío en TF32. Por eso las U-Net difieren en un RMSE de 0,0007 (cnn) y 0,0010 (extra) en RH y de 0,0002 o menos en T, U y V, con un máximo de 0,0085, y esa diferencia es la única fuente de discrepancia del blend en CPU. La cota es la suma por variable de RMSE(paquete - CSV) dividida por el RMSE de la climatología en validación, promediada sobre las 4 variables, y acota el cambio del puntaje por la desigualdad triangular.

## Límites

El GFS en vivo de Open-Meteo, sobre todo a plazos largos, no es idéntico al X de la competencia. Además, el puntaje público solo mide las horas 00, 03, ..., 21 UTC, de modo que las horas intermedias usan el mismo blend sin una medición propia. `estaticos.npz` contiene canales derivados del DEM de la competencia en z-score (el canal 0 es el DEM estandarizado) y la climatología horaria. El organizador respondió el 25-nov en el grupo oficial «Sí pueden incluir la climatología horaria y el DEM junto a los pesos, como parte del modelo», así que `estaticos.npz` se publica con los pesos en el Release `pesos-v1` y se verifica con `manifest.json`. La app no lee el DEM; el dz por caserío se precalcula una sola vez desde `data/static.npz` con `app/backend/precalcular_caserios.py`.
