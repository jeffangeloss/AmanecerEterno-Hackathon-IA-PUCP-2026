# 02. El modelo

- Qué contiene: qué aprende el modelo, sus piezas, la receta del envío final, su desempeño, sus tiempos, sus límites y cómo llamarlo desde código.
- Cuándo leerlo: antes de usar el modelo en el producto, de citar una cifra suya o de escribir la pregunta 1 de `REPORTE_PRODUCTO.md`.
- Actualizado: 6-dic-2026

## Qué aprende

- El modelo recibe el GFS (pronóstico mundial en cuadros de 27 km, 17 × 13 puntos) y devuelve un mapa de 70 × 35 cuadros de 3 km para la misma hora.
- Cada mapa trae humedad relativa (RH, %), temperatura (T, K) y viento hacia el este (U, m/s) y hacia el norte (V, m/s).
- La respuesta que imita es el WRF, la simulación de referencia de 3 km. El puntaje mide la fidelidad al WRF, no a la realidad.
- Aprende con 2935 horas de los datos oficiales, del 18-feb al 30-jun-2024 (plantilla, `README.md`, sección 1).
- «El GFS tal cual» es el GFS sin corrección (en los archivos, crudo). «El GFS corregido por altura» ajusta T con −6,5 °C por km de diferencia de altura hasta el cuadro de 3 km y recalcula RH (en los archivos, con gradiente).
- La validación local aparta las horas desde `2024061600`, las dos últimas semanas de junio, con corte por fecha y nunca al azar.

## Piezas

1. **20 U-Net sin atajo (`cnn`).** Una U-Net es una red neuronal que recibe un mapa y lo vuelve a dibujar más fino.
2. **10 U-Net con atajo (`extra`).** Parten del GFS interpolado a 3 km y aprenden solo la corrección.
3. **MOS global.** MOS (Model Output Statistics) es una regresión que corrige el GFS. Esta usa ridge sobre 384 componentes principales del GFS, en 9 desfases, con pesos que bajan con la antigüedad de cada hora (escala de 45 días; `amanecer/mos3.py`, `recency_w`).
4. **MOS local.** Ridge por cuadro de 3 km sobre las 4 celdas vecinas del GFS, en 9 desfases.
5. **Mezcla.** Promedio con pesos por variable y recorte al rango de `Y` del entrenamiento.
6. **Especialista de las 00 UTC (7 p. m. de Perú).** El WRF vuelve a arrancar desde el GFS cada día a esa hora, y un ridge propio reemplaza a la mezcla.
7. **Ajuste por hora I00.** A las 12, 15, 18 y 21 UTC (7 a. m., 10 a. m., 1 p. m. y 4 p. m. de Perú) baja T y recalcula RH.

- Fuente de las piezas: `models/final/README.md` (sección «Receta») y `amanecer/final.py`.

## Receta del envío final

- La mezcla sigue el orden [`cnn`, `mos_global`, `mos_local`, `extra`] con estos pesos (`models/final/config.json`).

| Variable | Pesos |
|---|---|
| RH | 0; 0,4; 0,2; 0,4 |
| T | 0; 0,2; 0,3; 0,5 |
| U | 0,3; 0,3; 0; 0,4 |
| V | 0,6; 0,1; 0,1; 0,2 |

- El ajuste por hora I00 suma `c(h)` a T, con −0,30923, −0,24115, −0,19422 y −0,11209 K a las 12, 15, 18 y 21 UTC.
- Corrige RH con la fórmula de Magnus para que la humedad específica no cambie. `c(h)` es 0,7 veces el sesgo medio de T del envío 6 en la validación local.
- Sin el ajuste por hora I00 la salida es el envío 6 (0,51119 público). El ajuste viejo de −0,4 K a las 12 UTC era el envío 7 y ya no se aplica.
- El día 2024-03-11 queda fuera de los ajustes, porque su WRF copia el del 2024-03-10 (`train/submission_notebook.ipynb`, celda 5).

## Desempeño

| Medida | Valor | Fuente |
|---|---|---|
| Puntaje público de `sub_i00` | 0,51381 | `models/final/README.md` |
| Validación local, métrica oficial, `sub_i00` | 0,50550 | medición del equipo, 5-dic-2026 (`repuntuar_ofi.log`) |
| Validación local, envío 7 y envío 6 | 0,50340 y 0,50159 | misma medición |
| `sub_i00` frente al envío 7 | +0,00210 (IC95 +0,00092 a +0,00317) | misma medición |

- El puntaje público sale de 0,008 a 0,010 más alto que la validación local (resta de las cifras de arriba).
- El puntaje público sube con los envíos clave de 0,42782 (modelo inicial) a 0,47349, 0,50607, 0,51119, 0,51291 y 0,51381 (consulta de envíos en Kaggle, 6-dic-2026).
- El especialista de las 00 UTC suma 0,0088 y deja el puntaje por encima de 0,50 (guía del equipo, 6-dic).

## Error en ocho localidades

- RMSE (raíz del error cuadrático medio) frente al WRF en Huaraz, Olleros, Recuay, Cátac, Ticapampa, Chavín, Marcará y Yungay.
- Período de 12 días completos entre el 16 y el 30 de junio de 2024, fuera del entrenamiento del modelo de validación (medición del equipo, 5-dic-2026, `resultados.log`).

| Fuente | T (°C) | RH (puntos de %) |
|---|---|---|
| GFS tal cual | 5,48 | 18,04 |
| GFS corregido por altura | 2,50 | 12,88 |
| El modelo | 0,86 | 9,19 |

- En temperatura, el modelo se equivoca seis veces menos que el GFS tal cual y unas tres veces menos que el GFS corregido por altura.
- El GFS tal cual sale 4,7 °C más frío y 11,9 puntos más húmedo que el WRF, porque cree que estos pueblos están de 495 a 1090 m más arriba (`resultados.log`, dz por caserío).

## Reproducibilidad

- En GPU con lotes de 128, el paquete reproduce el envío 6 sin ninguna fila distinta de 646 800 (`models/final/README.md`).
- En CPU las U-Net difieren por redondeo, con una cota de cambio del puntaje de 8,4e-5 (`models/final/README.md`).
- Dos llamadas iguales dan lo mismo bit a bit en GPU y en CPU (medición del equipo, 6-dic-2026, `bench.log`).

## Tiempos medidos

| Caso | GPU | CPU de 20 hilos |
|---|---|---|
| Cargar el modelo | 1,9 s (3,3 s la primera vez) | 1,6 s |
| 48 horas | 1,06 s | 44 s |
| 7 días (168 mapas) | 3,0 a 3,4 s | 151 s con 20 hilos |
| Una hora suelta | 0,24 s | no medido |
| Memoria | 2,9 GB reservados por torch (4,1 GB de pico en toda la GPU) | 2,1 GB de RAM (2139 MB) |

- Fuente: medición del equipo, 6-dic-2026 (`bench.log`, `bench_cpu.log`, `rev_tiempos.log`). Los 18 ms por mapa valen solo en lotes de 128.
- Sin GPU, el producto corre como trabajo programado con cada corrida del GFS, no a pedido.
- El número de parámetros no está medido (no verificado).

## Límites

- **No da lluvia, granizo, nubes, radiación ni nieve.** Si el producto muestra lluvia, sale del GFS de 27 km y la pantalla lo dice.
- **No conoce diciembre.** Su entrenamiento va de febrero a junio de 2024; en diciembre conviene mostrar siempre el GFS al lado.
- **Imita al WRF, no la realidad.** El WRF es hasta 4 °C más frío que la realidad sobre los 2000 m (Saavedra y Silva, 2017, citado en el análisis del equipo).
- **Cuenta menos horas húmedas que el WRF.** Con RH de 85 % o más, −20 % en lluvias (dentro del entrenamiento) y −41 % en junio (fuera) (medición del equipo, 5-dic-2026, `03_humedad.log`).
- **Su punto débil es el viento.** Su error dividido por el de la climatología es 0,69 en U y 0,78 en V, frente a 0,48 en RH y 0,39 en T (medición del equipo, 5-dic-2026, `notebook_completo.log`).
- **Salto de las 7 p. m.** A las 00 UTC, T cae de 6 a 8 °C en Marcará, Yungay y Huaraz. Está en el WRF (−7,1 °C) y el modelo lo aprende (−7,3 °C), como media de Marcará, Yungay y Huaraz en las lluvias de 2024, dentro del entrenamiento; en la validación de junio, el WRF da −8,5 °C (medición del equipo, 6-dic-2026, `corte.log`).
- **Horas sin medición.** Kaggle mide cada 3 horas; las horas intermedias usan la misma mezcla sin medición propia (`models/final/README.md`, «Límites»).
- **El GFS en vivo no es idéntico al de la competencia**, sobre todo a plazos largos (`models/final/README.md`, «Límites»).

## Cómo llamarlo desde código

```python
from amanecer.final import Pronosticador

p = Pronosticador('models/final', device='auto', hilos=None, uno_a_la_vez=False)
Y = p.predecir(X, times, salida=horas)   # ajuste por hora I00 activo por defecto
Y6 = p.predecir(X, times, salida=horas, correccion_i00=False)   # envío 6
```

- **Entrada `X`.** `numpy` float32 de forma (n, 17, 13, 4), unidades físicas, orden RH, T, U, V, fila 0 al norte y columna 0 al oeste.
- **Entrada `times`.** Marcas `YYYYMMDDHH` en UTC, sin repetir y en cualquier orden.
- **Entrada `salida`.** Lista de marcas o máscara de las horas a predecir; el resto de `X` solo da contexto.
- **Contexto.** La U-Net usa t−2, t−1 y t (`lags` 2, 1 y 0 en `models/final/config.json`) y la MOS usa de t−6 a t+6. El GFS cubre 6 h antes y 6 h después de cada hora de salida; si falta, avisa con `UserWarning`.
- **Salida `Y`.** float32 de forma (n_salida, 70, 35, 4), mismas unidades, fila 0 al sur y columna 0 al oeste.
- **Errores.** Lanza `ValueError` con otra forma, valores no finitos, `times` repetidos, T en °C, RH como fracción o el eje norte-sur invertido.
- **Dispositivo.** `'auto'` elige CUDA si hay GPU y si no CPU. El lote por defecto es 128 en GPU y 64 en CPU.
- `p.componentes(...)` devuelve cada pieza y `p.combinar(...)` arma la mezcla. El objeto se crea una sola vez, porque carga 30 U-Net.
- No usar `amanecer.Pronosticador` (`amanecer/prediccion.py`), que es un modelo viejo. Fuente: `amanecer/final.py`.
