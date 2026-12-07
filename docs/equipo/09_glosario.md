# 09. Glosario

- Qué contiene: los términos del proyecto en orden alfabético, cada uno en una línea, con el nombre que usan los archivos cuando es otro.
- Cuándo leerlo: ante cualquier término desconocido y antes de escribir un texto para el repo, la página o el video.
- Actualizado: 6-dic-2026

## Regla de uso

- Cada término tiene una sola forma en los textos del equipo. La forma de los archivos y del código se conserva solo en nombres de archivo, variables y comandos.
- Las definiciones son simples, para leer la memoria, y no para citarlas.

## Términos

- **Ajuste por hora I00** (en el código, `correccion_i00`). Baja T a las 12, 15, 18 y 21 UTC (7 a. m. a 4 p. m. de Perú) y recalcula RH; es la última pieza del modelo.
- **Blitecast** (en los archivos, Wallin). Índice de rancha que usa el SENAMHI; da 0 en los caseríos y queda descartado.
- **BU** (blight units, unidades de tizón). Puntos diarios de riesgo de rancha que suma el índice de rancha del CIP.
- **Caché.** Copia guardada de la última descarga del GFS, para no pedir a Open-Meteo en cada consulta (en los archivos, `gfs_cache*.npz`).
- **Caserío.** Pequeño centro poblado rural. La opción A trabaja con 17; el backend actual trae 8 lugares, que son capitales de distrito.
- **CIP.** Centro Internacional de la Papa. Publica el índice de rancha que usa la opción A.
- **Climatología.** Promedio histórico del clima por hora. Un envío lleno con la climatología da 0 en la métrica oficial.
- **Cuadro de 3 km** (en los archivos, píxel, celda o malla WRF). Cada uno de los 70 × 35 cuadros del mapa del modelo y del WRF.
- **Datos oficiales** (en los archivos, data). Los archivos de la competencia, `train.npz`, `test.npz`, `static.npz` y `sample_submission.csv`.
- **DEM** (modelo digital de elevación, `dem` en `static.npz`). Altura de cada cuadro de 3 km; no se redistribuye.
- **Días de evaluación** (en los archivos, test). Los 33 días del 2-jul al 4-ago-2024, sin el 31-jul, que Kaggle califica.
- **Downscaling.** Pasar un pronóstico de cuadros grandes a cuadros chicos; es el reto de la hackathon.
- **Ensamble.** Conjunto de 31 versiones del GFS que ofrece Open-Meteo; queda fuera del MVP.
- **Envío 6** (`sub_s19t45_00utc`). El modelo sin el ajuste por hora I00; 0,51119 de puntaje público.
- **Envío 7** (`sub_s19t45_00utc_T12`). El envío 6 con −0,4 K a las 12 UTC; 0,51291 de puntaje público. Ya no se usa en el producto.
- **Envío final** (`sub_i00`). El envío 6 más el ajuste por hora I00; 0,51381 de puntaje público. Es el modelo del producto.
- **Especialista de las 00 UTC** (en los archivos, `especialista00`). Regresión por cuadro de 3 km que reemplaza a la mezcla a las 7 p. m. de Perú.
- **GFS** (Global Forecast System). Pronóstico mundial gratuito en cuadros de unos 27 km; se actualiza 4 veces al día.
- **GFS corregido por altura** (en los archivos, con gradiente, gradiente o `gfs_grad`). El GFS con T ajustada con −6,5 °C por km de diferencia de altura hasta el cuadro (sube donde dz es negativo) y RH recalculada.
- **GFS tal cual** (en los archivos, crudo o `GFS_crudo`). El GFS sin ninguna corrección de altura.
- **Hora de Perú** (en los archivos, hora de Lima o local). UTC − 5; las 00 UTC son las 7 p. m. de Perú.
- **Hora de vaciado.** Opción B de producto; dice al residente de obra cuándo vaciar concreto. Es el plan B.
- **IC95.** Intervalo de confianza del 95 %.
- **Índice de rancha del CIP** (en los archivos, `cip_85` o SimCast andino). Cuenta las horas con RH de 85 % o más y su T media, y las convierte en BU con la tabla de Fry (1983).
- **Kaggle.** Plataforma de competencias donde se califica el modelo.
- **Mensajes del producto.** «Proteja el cultivo» y «Revise el cultivo en los próximos 3 días»; nunca «no fumigue».
- **Modelo, el** (también, el modelo del equipo). Convierte el GFS en mapas de 3 km de RH, T, U y V; nunca se le llama «la IA».
- **Modo pesos y modo completo** (`AMANECER_MODO`). Los dos caminos del cuaderno; el primero usa los pesos guardados y el segundo reentrena todo.
- **MOS** (Model Output Statistics). Regresión que corrige el GFS; el modelo tiene una global y una local.
- **MVP.** Producto mínimo viable, la versión más chica que ya le sirve al usuario.
- **Open-Meteo.** Servicio gratuito, sin clave, que entrega el GFS; el producto lo baja con `app/backend/gfs_forecast.py`.
- **Piso de seguridad.** Regla de la opción A por la que el modelo nunca apaga un aviso del GFS.
- **Prueba de corte** (en los archivos, corte). Compara las recomendaciones del modelo con las del GFS corregido por altura, con el WRF como árbitro.
- **Punto de Open-Meteo.** Valor del GFS que Open-Meteo da para una coordenada; corrige T por altura pero no RH, y no sirve como base.
- **Rancha.** Tizón tardío, enfermedad de la papa que prospera con muchas horas de humedad alta y tiempo fresco.
- **Rancha al día con piso de seguridad.** Opción A de producto, la recomendada.
- **Regla de 30 BU o más.** Regla del CIP para proteger una variedad susceptible; el código viejo usa «más de 30» y hay que cambiarlo.
- **RH.** Humedad relativa, en %.
- **RMSE.** Raíz del error cuadrático medio; castiga más los errores grandes.
- **SENAMHI.** Servicio Nacional de Meteorología e Hidrología del Perú.
- **SENASA.** Servicio Nacional de Sanidad Agraria del Perú.
- **T.** Temperatura a 2 m; en K en los datos y en °C en las pantallas.
- **Tabla pública y tabla privada** (en los archivos, leaderboard). La pública se ve durante la competencia; la privada se revela al cierre y cuenta.
- **U y V.** Viento a 10 m hacia el este (U) y hacia el norte (V), en m/s.
- **U-Net.** Red neuronal que recibe un mapa y lo devuelve más fino; el modelo usa 30, 10 de ellas con atajo del GFS.
- **UTC.** Hora universal; los datos y el código la usan siempre.
- **Validación local** (en los archivos, val o `val_ofi`). Las horas desde `2024061600`, apartadas para medir el modelo con la métrica oficial.
- **WRF** (Weather Research and Forecasting). Simulación física de 3 km que el modelo imita; es la referencia, no la realidad.
