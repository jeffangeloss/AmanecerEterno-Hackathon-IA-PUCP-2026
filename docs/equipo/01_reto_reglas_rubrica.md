# 01. Reto, reglas y rúbrica

- Qué contiene: el reto, los datos oficiales, la métrica oficial, las tablas pública y privada, los 100 puntos de la rúbrica, las reglas que descalifican y los 4 entregables.
- Cuándo leerlo: antes de decidir algo que toque Kaggle, el repositorio, el producto o el video.
- Actualizado: 6-dic-2026

## Fuentes de este archivo

- «Bases» son las Bases de la Hackathon IA PUCP 2026 y «Guía del participante» es la guía oficial, los dos en PDF de la organización. Las páginas salen de la guía del equipo del 6-dic.
- Si las Bases y la Guía del participante se contradicen, mandan las Bases (plantilla oficial, `README.md`).
- Las convenciones y los archivos de datos salen de la plantilla oficial (`README.md`, secciones 1 y 4).

## El reto

- El GFS (Global Forecast System) es el pronóstico mundial gratuito, en cuadros de unos 27 km. En los Andes un cuadro mezcla el fondo del valle con los nevados.
- El WRF (Weather Research and Forecasting) es una simulación física en cuadros de 3 km, cara de correr. Es la referencia que el modelo imita, no la realidad.
- El reto pide un modelo de IA que pase del GFS al mapa del WRF, llamado *downscaling* (de lo grueso a lo fino). La Guía del participante lo plantea como visión por computadora (p. 4).
- El reto también pide un producto que use ese mismo modelo para que una persona real tome una decisión.

## Los datos oficiales

| Archivo | Contenido |
|---|---|
| `train.npz` | `X` (2935, 17, 13, 4) del GFS, `Y` (2935, 70, 35, 4) del WRF y `times`, del 18-feb al 30-jun-2024 |
| `test.npz` | `X` (792, 17, 13, 4) y `times`, sin `Y`; son los días de evaluación |
| `static.npz` | `dem` (70, 35), el modelo digital de elevación en metros, y las coordenadas de ambos mapas |
| `sample_submission.csv` | Formato del envío, 646 800 filas con `id` `YYYYMMDDHH_ff_cc` y columnas RH, T, U, V |

- Las variables son humedad relativa (RH, %), temperatura (T, K) y viento hacia el este (U, m/s) y hacia el norte (V, m/s).
- Los días de evaluación son 33 entre el 2 de julio y el 4 de agosto de 2024, porque falta el 31 de julio (revisión de cifras de la guía del equipo).
- Los datos se bajan de Kaggle a `data/` y no se suben a GitHub. Su licencia prohíbe redistribuirlos (página Data de Kaggle, «DATA ACCESS AND USE»).
- Su uso fuera del concurso cita a Carhuancho et al. (2025), *Artificial Intelligence in Geosciences*, 6, 100143 (página Data de Kaggle, «DATA ACCESS AND USE»; la plantilla trae la referencia en su sección «Referencia»).

## La métrica oficial

```text
puntaje = 1 − (RMSE_RH/25,360 + RMSE_T/2,0652 + RMSE_U/2,6776 + RMSE_V/2,0876) / 4
```

- RMSE es la raíz del error cuadrático medio, que castiga más los errores grandes.
- Los denominadores son fijos. Se mide solo en las horas 00, 03, … , 21 UTC, es decir, de 7 p. m. a 4 p. m. de Perú cada 3 horas.
- Fuente: página Evaluation de la competencia en Kaggle.
- Un puntaje mayor es mejor. El archivo de ejemplo, lleno con la climatología, da 0 (plantilla, sección 1).
- El cuaderno del equipo usa además una métrica interna que divide por la climatología de la validación y pesa la RH 1,48 veces de más. Desde el 5-dic, toda decisión usa la oficial.

## Tabla pública y tabla privada

- La tabla pública se ve durante la competencia y usa una parte de los días de evaluación.
- La tabla privada se revela al cierre y es la que cuenta para la rúbrica.
- El equipo decide con su validación local, no con la tabla pública. La validación local usa las horas desde `2024061600`, las dos últimas semanas de junio.
- Máximo 10 envíos por día por equipo; el cupo se reinicia a las 00 UTC (7 p. m. de Perú). Al cierre cuentan 2 envíos finales (reglas de la competencia en Kaggle).
- Se sube un `.zip` con el CSV. Un `.gz` da el error «No .csv or .parquet found» (experiencia del equipo en Kaggle, fecha no anotada).

## El filtro y los 100 puntos

- **Filtro, sin puntos.** Pasa quien entrega los 4 entregables a tiempo, tiene puntaje privado mayor que 0, usa su modelo como núcleo del producto y deja repo y video públicos (Guía del participante, p. 7).

| Criterio | Puntos | Qué premia |
|---|---|---|
| Modelo en Kaggle | 35 | 35 × puntaje privado del equipo ÷ mejor puntaje privado |
| Valor para el usuario | 20 | Un usuario concreto con una decisión real |
| Uso del modelo y funcionamiento | 15 | Que el valor dependa del modelo y que el producto corra completo con el GFS actual |
| Originalidad | 10 | Una idea distinta de un mapa con el pronóstico |
| Reproducibilidad | 10 | Instalar y ejecutar con el `README.md` en pocos pasos y reproducir el envío |
| Video | 10 | Entender el problema y ver el producto funcionando en 5 minutos o menos |

- Fuente: Guía del participante, p. 7. Pasan a la final los 6 a 8 equipos con más puntos; un empate lo gana el mejor puntaje privado.
- Con 0,51381 y el mejor público del 5-dic (0,53397, consulta en Kaggle), el equipo tendría unos 33,7 de 35 si el privado se parece al público. El mejor puntaje de la tabla del 6-dic no está anotado. Es una referencia, no verificado.
- El producto, el repositorio y el video suman 65 de los 100 puntos.

## Reglas que descalifican o dejan fuera

| Regla | Qué pide | Dónde |
|---|---|---|
| Mismo modelo | El núcleo del producto es el modelo del envío final, con el GFS de Open-Meteo | Bases, p. 6, regla 7d |
| Modelo no decorativo | Si el producto funciona igual sin el modelo, no cumple; tampoco vale mostrar solo predicciones de los días de evaluación | Guía del participante, p. 5; Bases, p. 4 |
| Solo datos oficiales | Entrenar y predecir el envío solo con los datos de la competencia | Bases, p. 6 |
| Sin código ajeno | No está permitido compartir código ni predicciones entre equipos | Bases, p. 6, regla 7c |
| Código en público | Quien publica código de la competencia antes del cierre tiene que compartirlo también en el foro o los notebooks de Kaggle, para todos los participantes | Reglas de Kaggle, sección 6b |
| Reproducir | La organización puede pedir a los finalistas reproducir su resultado desde el repo | Bases, p. 6, regla 7e |
| Nombre del equipo | El nombre en Kaggle es igual al del formulario, AmanecerEterno | Guía del equipo, 6-dic |
| Sin prórroga | Nada se acepta después del 8-dic a las 23:59, tampoco por fallas de plataformas externas | Guía del equipo, 6-dic |

- Todo envío se reproduce solo con los datos oficiales; ningún ajuste se calibra contra la tabla pública (ver `docs/equipo/10_decisiones.md`).
- Alrededor del producto se puede usar cualquier dato, API o herramienta (Bases, p. 6).

## Los 4 entregables

| Entregable | Qué pide | Estado al 6-dic |
|---|---|---|
| A. Kaggle | Predicciones enviadas y 2 envíos finales marcados | Modelo listo; falta confirmar los 2 finales |
| B. Repositorio | Repo público creado desde la plantilla, con `README.md`, cuaderno reproducible, pesos o su enlace, `requirements.txt` y `REPORTE_PRODUCTO.md` | Creado; privado hasta el cierre, con la primera subida del 6-dic |
| C. Producto | Enlace público o instrucciones en el `README.md` para correrlo en local, con datos actuales | Por construir |
| D. Video | Enlace público a un video de 5 minutos o menos | Por grabar |

- Fuente: Bases, pp. 4 y 6, y Guía del participante, p. 6. Sin los 4 no se pasa a la preselección.
- El cuaderno se llama `train/submission_notebook.ipynb`, con semillas fijas, rutas relativas y salidas guardadas, y debe poder correr en Kaggle o Colab (plantilla, sección 4).
- La plantilla pide, además, que el código de `app/` cargue esos mismos pesos y que no haya claves de API en el código.

## La final

- Pitch nuevo en vivo con el producto funcionando, ante un jurado de docentes de IA. Su rúbrica se comunica solo a los finalistas (Bases, p. 5).
