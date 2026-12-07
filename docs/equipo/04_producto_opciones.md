# 04. Producto, opciones A, B y C

- Qué contiene: lo que la rúbrica pide al producto, las opciones A, B y C con su evidencia y sus límites, el granizo y el estado de la elección.
- Cuándo leerlo: antes de decidir el producto, antes de escribir el guion del video o el REPORTE_PRODUCTO.md.
- Actualizado: 6-dic-2026

## Términos de este archivo

- El GFS es el pronóstico global gratuito en cuadros de 27 km. «El GFS tal cual» es el GFS sin cambios (en los logs, «crudo»).
- «El GFS corregido por altura» ajusta la temperatura con −6,5 °C por km de diferencia de altura hasta el cuadro de 3 km y recalcula la humedad (en los logs, «con gradiente»).
- El WRF es la simulación de referencia de 3 km que el modelo imita. No es la realidad.
- «El modelo» convierte el GFS en mapas de 3 km de humedad relativa, temperatura y viento (U, V).
- La prueba de corte compara las recomendaciones del modelo con las del GFS corregido por altura y con las del WRF.

## Qué pide la rúbrica al producto

- El producto y el video valen 55 de 100 puntos en la preselección (valor 20, uso del modelo y funcionamiento 15, originalidad 10, reproducibilidad 10, video 10). El detalle de la rúbrica está en `docs/equipo/01_reto_reglas_rubrica.md`.
- Usuario concreto. El REPORTE_PRODUCTO.md pregunta quién es el usuario y qué decide distinto con el producto (REPORTE_PRODUCTO.md, pregunta 2).
- Decisión real. El usuario toma una acción con fecha, no solo mira un mapa.
- Depende del modelo. Si el producto funciona igual sin el modelo, no cumple (regla 1 de `AGENTS.md`).
- Corre con el GFS de hoy. El producto usa el mismo modelo del envío final con el GFS de Open-Meteo (README.md, sección 3).
- Se muestra en 5 minutos. El video dura 5 minutos o menos (Guía del participante, p. 7, en `docs/equipo/01_reto_reglas_rubrica.md`) y la final del 12-dic es en vivo (Bases, p. 5).

## Opción A. Rancha al día, con piso de seguridad (recomendada)

- Idea. El producto calcula el índice de rancha del CIP (Centro Internacional de la Papa), llamado cip_85, en el cuadro de 3 km de 17 caseríos.
- La rancha (tizón tardío) es la enfermedad de la papa que crece con humedad alta y tiempo fresco. Diciembre es temporada de lluvias.
- El índice suma unidades de tizón (BU, blight units) por día. Con 30 BU o más en variedad susceptible, la regla del CIP pide proteger el cultivo.
- Usuario. El técnico de la agencia agraria o del SENASA que reparte sus visitas, y el productor de papa sobre los 3000 m. Ningún técnico confirma todavía que lo usaría.
- Decisión. Cada tarde, por caserío, a qué caserío ir primero y en qué mañana proteger el cultivo.
- Piso de seguridad. El modelo nunca apaga un aviso del GFS. La tabla completa de mensajes está en `docs/equipo/05_diseno_opcion_a.md`.

### Por qué necesita el modelo (A)

- En la validación de junio de 2024, fuera de la muestra, en los 8 caseríos del backend de helada, el GFS tal cual sale 4,7 °C más frío que el WRF y 11,9 puntos de humedad más húmedo (medición del equipo, 5-dic-2026, resultados.log).
- En el mismo periodo y los mismos 8 caseríos, el error de temperatura es 0,86 °C con el modelo, 2,50 °C con el GFS corregido por altura y 5,48 °C con el GFS tal cual. El GFS corregido por altura, la comparación justa, tiene −0,33 °C de sesgo y 12,88 puntos de error de humedad (misma medición).
- Dentro del entrenamiento (lluvias de 2024), el acumulado de 7 días del modelo sigue al WRF con r = 0,937. El GFS tal cual da 0,297 y el GFS corregido por altura −0,057 (medición del equipo, 6-dic-2026, corte.log).
- Dentro del entrenamiento, el modelo y el GFS corregido por altura recomiendan distinto en 20 de 68 ventanas de caserío y semana. En esas 20, el modelo coincide con el WRF en 17 (medición del equipo, 6-dic-2026, corte.log).
- Límite. Esas 68 ventanas salen de 4 semanas del entrenamiento, así que la cifra del modelo está inflada. En junio, fuera del entrenamiento, nadie recomienda aplicar, así que no hay prueba fuera de muestra.

### Qué da esta semana (A)

- Pronóstico del 6 al 11-dic, 6 días completos (medición del equipo, 6-dic-2026, corte.log).
- El modelo pide proteger solo en Carachuco, con 35 BU, apenas 5 sobre el umbral. Suavizando las 7 p. m. (00 UTC), baja a 33.
- El GFS tal cual pide proteger en 7 caseríos. El GFS corregido por altura no pide en ninguno.
- Con el GFS tal cual como piso, la tarjeta diría «Proteja el cultivo» en Carachuco y «Revise el cultivo en los próximos 3 días» en 6 caseríos.
- El modelo ve riesgo en Vicos (18 BU) que el GFS tal cual no ve (0 BU), aunque queda bajo el umbral.

### Riesgos (A)

- No hay medición de campo. El WRF es hasta 4 °C más frío que la realidad sobre los 2000 m (Saavedra y Silva, 2017, según BRIEF_IDEAS2.md del equipo; la fuente no está en el repo).
- El modelo cuenta menos horas húmedas que el WRF con humedad de 85 % o más. Da −20 % en lluvias (dentro del entrenamiento) y −41 % en junio (fuera) (medición del equipo, 5-dic-2026, 03_humedad.log).
- El único brote documentado favorece al GFS. En marzo de 2024 (Agraria.pe, 8-mar), en Pisha, Nununga y Antaracá solo avisa el GFS tal cual (medición del equipo, 5-dic-2026, 02_indice.log).
- El cuadro de 3 km queda en promedio 290 m más alto que el caserío (medición del equipo, 6-dic-2026, rev_corte.log).
- No es un pronóstico de brotes. Es un índice de condiciones favorables y la pantalla lo dice así.

### MVP en dos días (A)

- Día 1. Salida horaria de 7 días, índice cip_85 con la regla de 30 BU o más, GFS corregido por altura como base, 17 caseríos y piso de seguridad.
- Día 2. Página estática con mapa, tarjeta por caserío, interruptor «modelo / GFS 27 km», panel «¿Por qué el modelo?», texto para WhatsApp y README.
- Las tareas están en `docs/equipo/06_tareas.md`.

## Opción B. Hora de vaciado (plan B)

- Idea. El producto le dice al residente de obra qué día y hasta qué hora vaciar concreto en su cuadro de 3 km, según la evaporación de la tarde.
- Usuario. El residente de obras municipales de concreto. Su necesidad no está verificada.
- Decisión. Vaciar temprano o mover el vaciado, y cuándo curar la losa.
- Evaporación. Se mide en kg/m² por hora. La propuesta de norma E.060 de 2019 pide curado con más de 0,5 kg/m² por hora y ve fisura muy probable con 1,0 o más (juicio.json del equipo).

### Por qué necesitaría el modelo (B)

- El 4-dic a las 2 p. m. (19 UTC), en el aeropuerto de Anta, la evaporación con la medición del aeropuerto (METAR) es 1,12 kg/m² por hora y con el GFS 0,09 (medición del equipo, 6-dic-2026, juicio.json).
- Entre el 20-nov y el 5-dic, de 12 a 4 p. m., la medición da 0,5 kg/m² por hora o más en 48 de 66 horas de tarde y el GFS en 12 (medición del equipo, 6-dic-2026, juicio.json).
- El 27 y 28-nov, el modelo marca 5 de 10 horas de tarde sobre 0,5, igual que la medición. El GFS marca 0 (medición del equipo, 6-dic-2026, LISTA_CORTA.md).
- Estas fechas están fuera del entrenamiento, pero son pocos días y un solo punto.

### Riesgos (B)

- La ventaja sale casi toda del viento, la variable más débil del modelo.
- Con la temperatura y la humedad del GFS corregido por altura y el viento del modelo, Huaraz da 46 horas de tarde con evaporación alta. El modelo da 45 (medición del equipo, 6-dic-2026, LISTA_CORTA.md; el umbral de esas horas no figura ahí).
- El modelo sale de 4 a 6 °C más frío que la medición por la tarde.
- La regla fija «vaciar temprano y curar» acierta en 48 de 66 horas de tarde.
- No hay código. Cambiar de idea tira el diseño de A a dos días del cierre.
- B muere si el modelo no le gana al GFS corregido por altura frente a la medición de Anta.

### MVP (B)

- Bajar el METAR de Anta, calcular la evaporación con el modelo, con el GFS corregido por altura y con la medición, y decidir.
- Ficha única en `docs/equipo/tareas/T26_plan_b_hora_de_vaciado.md`, que solo se activa si el equipo elige B.

## Opción C. Mejor mañana para fumigar (una línea dentro de A)

- Idea. Cuando A dice «Proteja el cultivo», la tarjeta marca una franja de la mañana con viento, humedad y temperatura dentro de umbrales. La franja de 6 a 11 a. m. y los umbrales de T22 (humedad bajo 90 %, T sobre 5 °C) son provisionales del diseño y no son la regla del SENASA.
- Regla. La guía de buenas prácticas de papa del SENASA pide aplicar hasta las 9 o 10 a. m. o después de las 4 p. m., con viento de 15 km/h o menos y humedad de 40 % o más (páginas 15 y 16).
- Falta confirmar que la franja valga para fungicidas y no solo para biocontroladores.
- La temperatura y la humedad salen del modelo. La lluvia sale del GFS y lleva el rótulo «GFS 27 km».
- Límite. Sola no se sostiene, porque en diciembre de 2025 el GFS da franja buena los 31 días en Huaraz (medición del equipo, 6-dic-2026, LISTA_CORTA.md).
- Si el modelo cambia menos del 10 % de las mañanas, la línea queda como regla del SENASA, sin atribuírsela al modelo.
- No da dosis ni nombres de productos. Remite a la etiqueta y al SENASA.

## Granizo

- Propuesta del 6-dic-2026. El granizo queda fuera del producto y entra solo como testimonio en el video y la presentación. Lo confirma el equipo al elegir entre A y B.
- Origen. El testimonio de una persona de Huaraz cercana al equipo dice que el granizo malogra la cosecha. El pronóstico de papa del SENAMHI del 12 al 21-dic-2025 no descarta granizadas «debido a la temporada», con la papa en crecimiento, floración y tuberización (https://www.senamhi.gob.pe/load/file/02949SENA-282.pdf, p. 1).
- El boletín 03811SENA-106 del SENAMHI, de diciembre de 2025 a febrero de 2026, pone a la papa de la sierra central en riesgo por rancha, alternaria y granizadas en la vertiente oriental en diciembre, y no descarta daños puntuales por granizadas en enero y febrero (https://www.senamhi.gob.pe/load/file/03811SENA-106.pdf, p. 5 del PDF, numerada 3). Para la vertiente occidental en diciembre, el riesgo que señala es la falta de lluvias.
- No es un producto aparte. El modelo solo da humedad relativa (RH), temperatura (T) y viento (U, V) de superficie (`docs/equipo/02_modelo.md`). El granizo que llega al suelo depende de la inestabilidad del aire, de la altura del nivel de 0 °C y de la altitud del terreno. Las dos primeras salen del GFS y la tercera del relieve. La inestabilidad se mide con el CAPE (energía disponible para tormentas, en J/kg) y con el índice de elevación (lifted index, negativo si el aire es inestable).
- Ninguna fuente revisada dice que la temperatura, la humedad o el viento de superficie en cuadros de 3 km mejoren el pronóstico del granizo. El modelo de granizo grande de Battaglioli et al. (2023) usa CAPE, cizalladura (cambio del viento con la altura) de 925 a 500 hPa, razón de mezcla (vapor de agua en el aire) y altura del cero de bulbo húmedo (https://nhess.copernicus.org/articles/23/3651/2023/). Un aviso de granizo daría casi lo mismo sin el modelo, y eso no cumple (Guía del participante, p. 5).
- No es una línea del GFS en A. La regla 7d de las Bases (p. 6) permite sumar datos alrededor del núcleo, pero la línea no aporta. Medición del equipo del 6-dic-2026 con el historical-forecast-api de Open-Meteo (`models=gfs_global`), tardes de 12 a 20 h de noviembre de 2026 en Huaraz y Recuay.
  - El índice de elevación es negativo en las 30 tardes, en los dos lugares.
  - Con los umbrales que publica la oficina de Louisville del servicio meteorológico de Estados Unidos (CAPE de 1000 J/kg o más, o índice de −3 o menos, https://weather.gov/lmk/indices), el GFS no marca el granizo de Huaraz del 19-nov ni el de Recuay del 28-nov.
  - Una regla ajustada a mano a esos dos casos marca 4 de 30 tardes en Huaraz y 9 de 30 en Recuay, es decir, 3 y 8 tardes sin granizo reportado. La regla es CAPE de 600 J/kg o más, índice de −2 o menos y chubascos de 5 mm o más.
  - El weather_code, el código del estado del tiempo que da Open-Meteo, no llega a 95 (tormenta) en noviembre. El GFS de Open-Meteo no tiene los códigos 96 y 99, de tormenta con granizo (https://open-meteo.com/en/docs/gfs-api).
- La línea, además, choca con la promesa de A, porque sería un aviso que el modelo no ve.
- No es un botón «Avisar granizo» que muestre el cip_85 de los 3 días siguientes. El cip_85 da el mismo número con granizo y sin él. Ninguna fuente revisada liga el granizo con la rancha, cuyo agente entra a la hoja por los estomas o perforando la cutícula de forma directa (MSU Extension, boletín E-1802, p. 2). El botón repetiría lo que la tarjeta ya muestra.
- El SENAMHI ya avisa. Sus avisos de corto plazo valen 24 h, alertan por departamento y prevén granizo sobre 2800 o 2900 m (avisos 125-2026 y 338-2026, https://www.senamhi.gob.pe/load/file/02244SENA-4293.pdf y https://www.senamhi.gob.pe/load/file/02244SENA-4506.pdf). El 125-2026 lista a Áncash, y el 338-2026 no lo lista en su PDF original, aunque el resumen del Congreso sí. Su Dirección Zonal 4, que cubre Áncash y Lima, recoge en su reporte del 13-ene-2026 el aviso N.° 010, con granizo en el sector andino (https://sinia.minam.gob.pe/sites/default/files/archivos/public/docs/13ENE2026_MM_DZ04.pdf, diapositiva 11).
- Las acciones con fuente para 1 a 3 días son generales, como no sembrar ni abonar con lluvia intensa y proteger cultivos jóvenes. Las recomiendan especialistas citados por Agro LATAM ante un aviso del SENAMHI (nota del 16-oct-2025, https://www.agrolatam.com/agricultura-latam/senamhi-lluvias-nevadas-granizo-sierra-peruana-agro-2025/). Las mallas las coordinan las autoridades regionales, y los avisos 125-2026 y 338-2026 no traen estas acciones en su texto.
- El Seguro Agrícola Catastrófico cubre el granizo después del daño, gratis y sin inscripción previa, en la póliza del 1-ago-2025 al 1-ago-2026. La campaña 2026-2027 no está verificada.
- No usar la cifra de 2930 ha, porque junta helada y granizada en cinco departamentos (https://www.senamhi.gob.pe/load/file/02949SENA-282.pdf, p. 3).
- Qué hace el equipo, en `docs/equipo/tareas/T27_granizo.md`. El detalle y las fuentes están fuera del repo, en `work/producto/equipo_insumos/` (granizo_evidencia.json, granizo_tres_lentes.json y granizo_boton_verificacion.json).

## Estado de la elección

- El equipo elige hoy, 6-dic, entre A y B. C no es una opción aparte, sino una línea dentro de A.
- A es la recomendada, porque el modelo cambia recomendaciones frente al GFS corregido por altura y la demo de diciembre trae un caserío sobre el umbral.
- Decisiones abiertas para A, que no bloquean el inicio.
  - Qué GFS hace de piso. Con el GFS tal cual salen 6 «Revise» y 1 «Proteja»; con el corregido por altura, solo Carachuco.
  - Qué umbrales llevan los 4 niveles del semáforo, que son propios y se dicen en pantalla.
  - Si el mínimo entre aplicaciones es 5 días (UC IPM) o 7 (CIP).
- Si el equipo elige B, las fichas de A quedan en espera y se activa T26.
- Las reglas están en `docs/equipo/01_reto_reglas_rubrica.md`, el modelo en `docs/equipo/02_modelo.md` y las cifras en `docs/equipo/08_hallazgos.md`.
