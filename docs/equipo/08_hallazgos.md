# 08. Hallazgos

- Qué contiene: los hallazgos del proyecto aptos para el repositorio público, agrupados y en lenguaje simple, cada uno con su cifra y su fuente.
- Cuándo leerlo: antes de citar una cifra en el `README.md`, el `REPORTE_PRODUCTO.md`, la página o el video.
- Actualizado: 6-dic-2026

## Cómo leer este archivo

- Cada hallazgo lleva un código (H01, H02…) para citarlo entre integrantes.
- «Medición del equipo» o «análisis del equipo» indica evidencia que vive fuera del repo, con el nombre del archivo entre paréntesis.
- El modelo convierte el GFS (pronóstico mundial en cuadros de 27 km) en mapas de 70 × 35 cuadros de 3 km de humedad relativa (RH), temperatura (T) y viento (U, V).
- El WRF es la simulación de referencia de 3 km que el modelo imita. No es la realidad.
- «El GFS tal cual» es el GFS sin corrección (en los archivos, crudo). «El GFS corregido por altura» ajusta T con −6,5 °C por km de diferencia de altura hasta el cuadro de 3 km y recalcula RH (en los archivos, con gradiente).
- La validación local mide el modelo en las horas desde `2024061600`, apartadas del entrenamiento.
- El índice de rancha del CIP (cip_85) suma unidades de tizón (BU); la regla del CIP pide proteger con 30 BU o más en variedad susceptible.

## Reglas y plazos

- **H01.** Hay 4 entregables, Kaggle, repositorio público, producto y video de 5 minutos o menos. Sin uno, no hay preselección. Cierre el 8-dic a las 23:59 de Lima (9-dic, 04:59 UTC) (`docs/equipo/01_reto_reglas_rubrica.md`).
- **H02.** La rúbrica reparte 100 puntos, 35 de Kaggle, 20 de valor, 15 de uso del modelo, 10 de originalidad, 10 de reproducibilidad y 10 de video (Guía del participante, p. 7).
- **H03.** Kaggle vale 35 × puntaje del equipo ÷ mejor puntaje. Con el mejor público del 5-dic (0,53397) serían unos 33,7 de 35 (consulta en Kaggle, 5-dic; no verificado para la tabla privada).
- **H04.** El producto usa el mismo modelo del envío final con el GFS actual. Si funciona igual sin el modelo, no cumple (Bases, pp. 4 y 6).
- **H05.** Para entrenar y predecir el envío solo valen los datos oficiales. Las Bases pueden pedir a los finalistas reproducir el envío con ellos (Bases, p. 6, y regla 7e).
- **H06.** Máximo 10 envíos por día; el cupo se reinicia a las 00 UTC (7 p. m. de Perú). Al cierre cuentan 2 envíos finales (reglas de la competencia en Kaggle).
- **H07.** La final es presencial el sábado 12-dic, de 2:00 a 5:00 p. m., en la FACI de la PUCP, con el producto en vivo (plantilla, `README.md`, «Fechas clave»; Bases, p. 5).
- **H08.** El cuaderno se llama `train/submission_notebook.ipynb`, con semillas fijas, rutas relativas y salidas guardadas. La plantilla pide los pesos en Google Drive o Hugging Face con enlace en el README si pasan de 100 MB (`README.md`, sección 4); un Release de GitHub es otra vía. Los 652 MB salen de `models/final/manifest.json`.
- **H09.** Los datos de la competencia no se redistribuyen y su uso fuera del concurso cita a Carhuancho et al. (2025). El DEM no va al repo (página Data de Kaggle, «DATA ACCESS AND USE»; `models/final/README.md`).

## Datos

- **H10.** El modelo da solo RH, T, U y V en 70 × 35 cuadros de 3 km de Huaraz y el Callejón de Huaylas, 2450 cuadros en total (`models/final/README.md`).
- **H11.** El modelo no pronostica lluvia, granizo, radiación, nubes ni nieve. Si el producto muestra lluvia, sale del GFS de 27 km y lo dice (`docs/equipo/02_modelo.md`).
- **H12.** El GFS de los datos oficiales sale de Open-Meteo (página Data de Kaggle), el mismo servicio del producto. El modelo pide 6 h antes y 6 h después de cada hora (`models/final/README.md`).
- **H13.** El WRF vuelve a arrancar desde el GFS cada día a las 00 UTC (7 p. m. de Perú). A esa hora, T cae −7,1 °C en el WRF, −7,3 °C en el modelo y −0,8 °C en el GFS tal cual, en media de Marcará, Yungay y Huaraz en las lluvias de 2024, dentro del entrenamiento (medición del equipo, 6-dic-2026, `corte.log`).
- **H14.** El WRF del 2024-03-11 copia el del 2024-03-10, y ese día queda fuera de los ajustes (`train/submission_notebook.ipynb`, celda 5).
- **H15.** Los días de evaluación son 33 entre el 2 de julio y el 4 de agosto de 2024, porque falta el 31 de julio (revisión de cifras de la guía del equipo).
- **H16.** El testimonio de una persona de Huaraz cercana al equipo dice que el granizo malogra la cosecha. El pronóstico de papa del SENAMHI del 12 al 21-dic-2025 no descarta granizadas «debido a la temporada» (02949SENA-282, p. 1). El boletín 03811SENA-106, de diciembre de 2025 a febrero de 2026, pone a la papa en riesgo por rancha, alternaria y granizadas en la vertiente oriental de la sierra central en diciembre (p. 5 del PDF, numerada 3).

## Métrica

- **H17.** La métrica oficial es 1 menos el promedio de 4 RMSE divididos por 25,360 (RH), 2,0652 (T), 2,6776 (U) y 2,0876 (V), cada 3 horas de 00 a 21 UTC (página Evaluation de Kaggle).
- **H18.** La métrica interna del equipo pesaba la RH 1,48 veces de más. Desde el 5-dic, toda decisión usa la oficial (análisis del equipo, 5-dic-2026, `metrica_oficial.md`).
- **H19.** En validación local con la métrica oficial, `sub_i00` da 0,50550, el envío 7 0,50340 y el envío 6 0,50159. El público sale de 0,008 a 0,010 más alto (medición del equipo, 5-dic-2026, `repuntuar_ofi.log`).
- **H20.** El puntaje público sube de 0,42782 (modelo inicial) a 0,47349, 0,50607, 0,51119, 0,51291 y 0,51381 con los envíos clave (consulta de envíos en Kaggle, 6-dic-2026).

## Modelo

- **H21.** El modelo final mezcla 30 U-Net, 20 sin atajo y 10 con atajo, dos MOS, un especialista de las 00 UTC y el ajuste por hora I00. Son 39 archivos y 652 MB (`models/final/README.md`).
- **H22.** El ajuste por hora I00 baja T 0,31, 0,24, 0,19 y 0,11 °C a las 12, 15, 18 y 21 UTC (7 a. m. a 4 p. m. de Perú) y recalcula RH (`models/final/README.md`).
- **H23.** Frente al envío 7, el ajuste por hora I00 suma +0,00210 en validación local (IC95 +0,00092 a +0,00317) (medición del equipo, 5-dic-2026, `repuntuar_ofi.log`), y el público sube de 0,51291 a 0,51381 (consulta de envíos en Kaggle).
- **H24.** En GPU con lotes de 128, el paquete reproduce el envío 6 sin ninguna fila distinta de 646 800; en CPU la cota de cambio del puntaje es 8,4e-5 (`models/final/README.md`).
- **H25.** El modo pesos del cuaderno tarda 29 s en GPU; el modo completo reentrena 50 U-Net en 89,2 min (medición del equipo, 4 y 5-dic-2026, `notebook_pesos.log` y `notebook_completo.log`).
- **H26.** 19 ideas de mejora probadas en las rondas 3 a 5b no pasan la regla de aceptación. El modelo está en su techo con estos datos (análisis del equipo, 5-dic-2026).
- **H27.** En ocho localidades y 12 días de junio de 2024, fuera del entrenamiento, el error de T es 0,86 °C con el modelo. Con el GFS corregido por altura es 2,50 °C, y con el GFS tal cual, 5,48 °C (medición del equipo, 5-dic-2026, `resultados.log`).
- **H28.** En esas localidades, el GFS tal cual sale 4,7 °C más frío y 11,9 puntos más húmedo que el WRF, porque las ubica de 495 a 1090 m más arriba (misma medición).
- **H29.** Con RH de 85 % o más, el modelo cuenta 20 % menos horas húmedas que el WRF en lluvias (dentro del entrenamiento) y 41 % menos en junio (fuera) (medición del equipo, 5-dic-2026, `03_humedad.log`).
- **H30.** El WRF es hasta 4 °C más frío que la realidad sobre los 2000 m (Saavedra y Silva, 2017, citado en el análisis del equipo). No hay medición de campo en los caseríos.
- **H31.** En GPU, 7 días (168 mapas) toman unos 3 s y una hora suelta 0,24 s; en CPU, 151 s y 2,1 GB de RAM (medición del equipo, 6-dic-2026, `bench.log` y `bench_cpu.log`).

## Producto

- **H32.** La rancha, o tizón tardío, es una enfermedad de la papa que prospera con humedad alta y tiempo fresco. En diciembre, época de lluvias, es el riesgo activo; en julio lo es la helada (análisis del equipo, 5-dic-2026, diseño de A).
- **H33.** La opción A promete que el modelo nunca apaga un aviso del GFS, marca los avisos que el GFS no ve y ordena los caseríos. El GFS queda como piso de seguridad (análisis del equipo, 6-dic-2026, `LISTA_CORTA.md`).
- **H34.** El índice de rancha del CIP (cip_85) cuenta las horas con RH de 85 % o más y su temperatura media, y las convierte en BU con la tabla de Fry (1983). Blitecast da 0 en todos los caseríos y queda descartado (análisis del equipo, 5-dic-2026, diseño de A).
- **H35.** En la prueba de corte, en las lluvias de 2024, el modelo difiere del GFS corregido por altura en 20 de 68 ventanas de caserío y semana. En 17 de esas 20 coincide con el WRF (medición del equipo, 6-dic-2026, `corte.log`).
- **H36.** En esas lluvias, el acumulado de 7 días sigue al WRF con r = 0,937 en el modelo, 0,297 en el GFS tal cual y −0,057 en el GFS corregido por altura (misma medición). Es dentro del entrenamiento, con 4 semanas no independientes.
- **H37.** Del 6 al 11-dic, con la regla de 30 BU o más, el modelo pide proteger solo en Carachuco (35 BU). El GFS tal cual lo pide en 7 caseríos y el GFS corregido por altura en ninguno (misma medición).
- **H38.** El único brote documentado, Pamparomás en marzo de 2024 (Agraria.pe, 8-mar), favorece al GFS. En Huáscar avisan los tres; en Pisha, Nununga y Antaracá solo el GFS, con 55, 54 y 55 BU frente a 0 del modelo (medición del equipo, 5-dic-2026, `02_indice.log`).
- **H39.** El punto de Open-Meteo corrige T por altura pero no RH, y cuenta de más, +12,9 BU por ventana de 7 días frente al WRF. Siete de sus 8 avisos de esta semana caen en un solo punto del GFS (medición del equipo, 6-dic-2026, `corte.log` y `rev2.log`).
- **H40.** El cuadro de 3 km de un caserío queda en promedio 290 m más alto que el caserío. Conviene elegir el cuadro de altura más parecida entre los 3 × 3 vecinos (medición del equipo, 6-dic-2026, `rev_corte.log`).
- **H41.** La opción B, «Hora de vaciado», sale casi toda del viento, la variable más débil del modelo. Con el viento del modelo y lo demás del GFS corregido por altura, Huaraz da 46 horas frente a 45 del modelo (análisis del equipo, 6-dic-2026, `LISTA_CORTA.md`).
- **H42.** Cota de nieve, incendios, helada, abejas, cuyes y gorgojo se evalúan y no superan a la rancha, sobre todo por el sesgo frío del WRF o porque el valor sale del GFS (análisis del equipo, 6-dic-2026, `LISTA_CORTA.md`).
- **H43.** El producto va en hora de Perú (UTC − 5), no da dosis ni nombres de productos y remite a la etiqueta y al SENASA (análisis del equipo, 5-dic-2026, diseño de A).
- **H48.** En noviembre de 2026, el GFS de Open-Meteo no separa las tardes con granizo reportado (Huaraz el 19 y Recuay el 28) de las demás. Con los umbrales de inestabilidad de la oficina de Louisville del servicio meteorológico de Estados Unidos no marca ninguna. Una regla ajustada a esos dos casos marca 4 de 30 tardes en Huaraz y 9 de 30 en Recuay, es decir, 3 y 8 sin granizo reportado (medición del equipo del 6-dic-2026, con el detalle en `docs/equipo/04_producto_opciones.md`, sección Granizo).

## Infraestructura y contexto

- **H44.** El ensamble de 31 miembros de Open-Meteo guarda unos 3 días pasados y choca con límites de 50 puntos por minuto y 150 por hora. Queda fuera del MVP (medición del equipo, 6-dic-2026, `probe1.log` a `probe3.log`).
- **H45.** El repositorio público sale de la plantilla oficial, como piden las Bases. Desde el 6-dic es privado hasta el cierre y tiene la primera subida del equipo (`docs/equipo/10_decisiones.md`).
- **H46.** El ENFEN mantiene la alerta de El Niño costero hasta febrero de 2027 (comunicado N.° 20-2026, 13-nov). La helada se define con T de 0 °C o menos (síntesis de literatura del equipo, 27-nov-2026).
- **H47.** Solo el 58 % de los usuarios confía en los avisos y el 42 % no los entiende (Brausmann et al., 2021, citado en el análisis del equipo). El aviso sale la tarde anterior, con 24 a 48 h.
