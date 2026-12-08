# Contexto para IA

Este archivo junta AGENTS.md y los documentos de docs/equipo para dar contexto completo a una IA. Lo genera docs/equipo/armar_contexto.py; no se edita a mano.

Generado: 2026-12-08 15:14:23

## Indice

- AGENTS.md
- docs/equipo/00_estado.md
- docs/equipo/01_reto_reglas_rubrica.md
- docs/equipo/02_modelo.md
- docs/equipo/03_gfs_open_meteo.md
- docs/equipo/04_producto_opciones.md
- docs/equipo/05_diseno_opcion_a.md
- docs/equipo/06_tareas.md
- docs/equipo/07_como_correr.md
- docs/equipo/08_hallazgos.md
- docs/equipo/09_glosario.md
- docs/equipo/10_decisiones.md
- docs/equipo/tareas/T01_subir_repo.md
- docs/equipo/tareas/T02_alojar_pesos.md
- docs/equipo/tareas/T03_pronostico_i00.md
- docs/equipo/tareas/T04_readmes_desactualizados.md
- docs/equipo/tareas/T05_notebook_reproducible.md
- docs/equipo/tareas/T06_instalacion_cpu.md
- docs/equipo/tareas/T07_licencia_estaticos.md
- docs/equipo/tareas/T08_readme_producto.md
- docs/equipo/tareas/T09_reporte_producto.md
- docs/equipo/tareas/T10_prueba_clon_limpio.md
- docs/equipo/tareas/T11_video_pitch.md
- docs/equipo/tareas/T12_formulario_y_envios.md
- docs/equipo/tareas/T13_portar_codigo_rancha.md
- docs/equipo/tareas/T14_caserios_cuadro_y_dz.md
- docs/equipo/tareas/T15_niveles_y_piso.md
- docs/equipo/tareas/T16_rancha_lotes.md
- docs/equipo/tareas/T17_lluvia_gfs.md
- docs/equipo/tareas/T18_fechas_pasadas.md
- docs/equipo/tareas/T19_frontend.md
- docs/equipo/tareas/T20_panel_por_que_modelo.md
- docs/equipo/tareas/T21_parte_whatsapp_audio.md
- docs/equipo/tareas/T22_mejor_manana.md
- docs/equipo/tareas/T23_pages_y_refresco.md
- docs/equipo/tareas/T24_trabajo_programado.md
- docs/equipo/tareas/T25_validacion_con_usuarios.md
- docs/equipo/tareas/T26_plan_b_hora_de_vaciado.md
- docs/equipo/tareas/T27_granizo.md

---

<!-- ARCHIVO: AGENTS.md -->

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

---

<!-- ARCHIVO: docs/equipo/00_estado.md -->

# 00. Estado del proyecto

- Qué contiene: qué está hecho, qué falta, qué decide el equipo, las fechas y la elección pendiente entre A y B.
- Cuándo leerlo: al empezar el día o al retomar el proyecto, antes de cualquier otro archivo de `docs/equipo/`.
- Actualizado: 6-dic-2026

## En una línea

- El modelo está cerrado y en su techo con estos datos. Falta todo el producto, el repositorio público con el código, el reporte y el video.

## Términos de este archivo

- «El modelo» convierte el GFS (pronóstico mundial en cuadros de 27 km) en mapas de 70 × 35 cuadros de 3 km de humedad relativa (RH), temperatura (T) y viento (U, V).
- «El WRF» es la simulación de referencia de 3 km que el modelo imita. No es la realidad.
- «El GFS tal cual» es el GFS sin corrección (en los archivos, crudo). «El GFS corregido por altura» ajusta T con −6,5 °C por km de diferencia de altura hasta el cuadro de 3 km y recalcula RH (en los archivos, con gradiente).
- «Tabla pública» es la tabla de posiciones de Kaggle visible durante la competencia; «tabla privada», la que se revela al cierre y cuenta.

## Fechas (hora de Lima)

| Hito | Fecha |
|---|---|
| Cierre de inscripciones | lunes 7-dic, 23:59 |
| Cierre de Kaggle y de los 4 entregables | martes 8-dic, 23:59 (9-dic, 04:59 UTC), sin prórroga |
| Anuncio de finalistas | jueves 10-dic |
| Final presencial | sábado 12-dic, 2:00 a 5:00 p. m., auditorio de la FACI (PUCP) |

- Fuente: sección «Fechas clave» de la plantilla oficial (`README.md`).
- El video necesita el producto listo hacia el 7-dic (análisis del equipo, 5-dic-2026, en el diseño de A).

## Lo que está hecho

- **Modelo final.** `sub_i00`, el envío 6 más el ajuste por hora I00, con 0,51381 de puntaje público (`models/final/README.md`).
- **Posición.** Puesto 18 de 76 en la tabla pública del 6-dic (consulta en Kaggle, 6-dic-2026). La tabla que cuenta es la privada.
- **Envío.** `sub_i00` se sube la noche del 4-dic en hora de Lima (5-dic, 04:22 UTC).
- **Paquete.** `models/final`, con los 39 archivos del manifest (41 con `manifest.json` y `README.md`) y 652 MB, predice sin abrir datos de la competencia (`models/final/README.md`).
- **Cuaderno.** `train/submission_notebook.ipynb` reproduce el envío con los pesos en 29 s y reentrena todo en 89,2 min en una GPU (medición del equipo, 4 y 5-dic-2026, `notebook_pesos.log` y `notebook_completo.log`).
- **Techo.** 19 ideas de mejora probadas en las rondas 3 a 5b no pasan la regla de aceptación (análisis del equipo, 5-dic-2026).
- **Producto, análisis.** La lista corta de ideas y la prueba de corte están hechas; el resumen está en `docs/equipo/04_producto_opciones.md`.
- **Repositorio.** Existe en GitHub, creado desde la plantilla oficial. Desde el 6-dic es privado, con la primera subida del equipo, y vuelve a público el martes 8-dic antes del formulario (`docs/equipo/10_decisiones.md`).

## Lo que falta

- Volver público el repositorio el martes 8-dic, después de marcar los envíos finales de Kaggle y antes del formulario. Sin eso no hay entregable B.
- Alojar los pesos en Google Drive o Hugging Face, como pide la plantilla (`README.md`, sección 4), o en un Release de GitHub, y poner el enlace en el `README.md`.
- Construir el producto elegido (backend, página y textos) y publicarlo o dejar instrucciones para correrlo en local.
- Reescribir `README.md` y llenar `REPORTE_PRODUCTO.md`; hoy los dos son la plantilla.
- Corregir la celda 0 del cuaderno, que dice que el modo por defecto es `pesos`, cuando el código usa `completo`.
- Corregir `app/backend/generar_pronostico.py`, que no aplica el ajuste por hora I00 y dice «envío 7».
- Probar la instalación limpia en CPU y que alguien ajeno clone el repo y siga solo el `README.md`.
- Grabar el video de 5 minutos o menos y registrar los 4 entregables en el formulario oficial.
- La lista completa, con criterio de aceptación, está en `docs/equipo/06_tareas.md`.

## Lo que el equipo decide hoy

1. **A o B.** El análisis recomienda A, «Rancha al día con piso de seguridad», y deja B, «Hora de vaciado», como plan B. Sigue pendiente.
2. **La promesa de A.** El modelo nunca apaga un aviso del GFS, marca los avisos que el GFS no ve y ordena los caseríos. Cambia el guion del video.
3. **El piso de seguridad.** Con el GFS tal cual, esta semana salen 6 «Revise el cultivo en los próximos 3 días» y 1 «Proteja el cultivo». Con el GFS corregido por altura, solo sale el «Proteja el cultivo» de Carachuco.
4. **Los umbrales de los niveles del semáforo.** La propuesta parte de la regla del CIP, con «Proteja el cultivo» desde 30 BU en variedad susceptible. Los niveles intermedios no tienen fuente, así que los decide el equipo y la pantalla lo dice.
5. **El granizo.** La propuesta es dejarlo fuera del producto, como testimonio en el video, con una frase fija en la página que remite al SENAMHI (`docs/equipo/04_producto_opciones.md`, sección Granizo).
6. **Contacto con usuarios.** Quién llama a la agencia agraria de Huaraz, a la oficina zonal del SENAMHI o al SENASA Áncash.
7. **Reparto de roles.** Propuesta por habilidad en `docs/equipo/04_producto_opciones.md`.

- Las preguntas 2, 3, 4 y 6 salen del análisis del equipo del 6-dic-2026 (`LISTA_CORTA.md`). El detalle y las cifras, también las del granizo, están en `docs/equipo/04_producto_opciones.md`.

## Kaggle, envíos finales

- Al cierre cuentan 2 envíos finales por equipo. Los sugeridos son `sub_i00` (0,51381) y `sub_s19t45_00utc_T12` (0,51291).
- `sub_s19t45_00utc_T12` ya figura como final. Falta cambiar `sub_s19t45_00utc` (0,51119) por `sub_i00`. No verificado en Kaggle.
- El nombre del equipo en Kaggle es el mismo del formulario, AmanecerEterno.

## Riesgos abiertos

- No hay verdad de campo. El árbitro del producto es el WRF, hasta 4 °C más frío que la realidad sobre los 2000 m (análisis del equipo, `LISTA_CORTA.md`).
- Ningún técnico ni productor confirma todavía que usaría el producto.
- Sin los 652 MB de pesos, nadie fuera del equipo puede correr el modelo.
- Publicar `models/final/estaticos.npz`, que trae canales derivados del DEM de la competencia, es un riesgo legal no resuelto (`models/final/README.md`, sección «Límites»).

## Dónde seguir

- Reglas y rúbrica en `docs/equipo/01_reto_reglas_rubrica.md`.
- Modelo en `docs/equipo/02_modelo.md`; GFS en `docs/equipo/03_gfs_open_meteo.md`.
- Opciones de producto en `docs/equipo/04_producto_opciones.md`; diseño de A en `docs/equipo/05_diseno_opcion_a.md`.
- Comandos en `docs/equipo/07_como_correr.md`; decisiones en `docs/equipo/10_decisiones.md`.

---

<!-- ARCHIVO: docs/equipo/01_reto_reglas_rubrica.md -->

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

---

<!-- ARCHIVO: docs/equipo/02_modelo.md -->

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

---

<!-- ARCHIVO: docs/equipo/03_gfs_open_meteo.md -->

# 03. El GFS de hoy con Open-Meteo

- Qué contiene: cómo bajar el GFS actual con `app/backend/gfs_forecast.py`, sus variables, la caché, los límites de la API gratuita, el contexto de ±6 h y las tres formas de usar el GFS.
- Cuándo leerlo: antes de escribir cualquier código del producto que pida datos del clima.
- Actualizado: 6-dic-2026

## Términos de este archivo

- El GFS (Global Forecast System) es el pronóstico mundial gratuito en cuadros de 27 km (0,25 grados). Se actualiza 4 veces al día.
- Open-Meteo es el servicio gratuito, sin clave, que entrega el GFS por punto. El GFS de los datos oficiales también sale de Open-Meteo (página Data de Kaggle).
- El modelo convierte el GFS en mapas de 70 × 35 cuadros de 3 km de humedad relativa (RH), temperatura (T) y viento (U, V).

## Regla de uso

- `gfs_forecast.py` sirve solo al producto. Nunca baja datos para entrenar ni para el envío de Kaggle, que usan solo los datos oficiales (plantilla, `README.md`, sección 3).

## La función

```python
from gfs_forecast import get_gfs_forecast   # con app/backend en sys.path

X, times = get_gfs_forecast(forecast_hours=48, past_hours=2, start_date=None,
                            end_date=None, chunk=50, cache_path=None, cache_max_age_h=1.0)
```

- **`X`.** float32 de forma (horas, 17, 13, 4), con RH en %, T en K, U y V en m/s, fila 0 al norte y columna 0 al oeste.
- **`times`.** Marcas `YYYYMMDDHH` en UTC. La hora de Perú es UTC − 5.
- **Mapa del GFS.** Latitudes de −7,25 a −11,25 y longitudes de −79,0 a −76,0, cada 0,25 grados, en total 221 puntos.
- **Variables pedidas.** `temperature_2m`, `relative_humidity_2m`, `wind_speed_10m` y `wind_direction_10m`, con `models=gfs_global`.
- **Conversiones.** T llega en °C y se le suma 273,15. U y V salen de la velocidad y la dirección del viento.
- **Horas incompletas.** Las horas con algún valor faltante se descartan.
- **Reintentos.** Reintenta hasta 5 veces solo ante el error 429 de límite, con esperas de 30, 60, 90… segundos. Otros errores HTTP cortan la descarga.
- Fuente: `app/backend/gfs_forecast.py`.

## Pronóstico actual y fechas pasadas

- **Actual.** Con `past_hours` y `forecast_hours` usa `https://api.open-meteo.com/v1/forecast`. El docstring da un máximo de unas 384 h hacia adelante.
- **Fechas pasadas.** Con `start_date` y `end_date` (`YYYY-MM-DD`) usa `https://historical-forecast-api.open-meteo.com/v1/forecast` y espera 5 s entre bloques.
- Con fechas pasadas no usa la caché.
- En las 16 horas comunes del 5-dic (08 a 23 UTC), la API histórica devuelve los mismos valores que la API en vivo (medición del equipo, 5-dic-2026, `05_vivo_vs_hist.json`).
- Cuántos días hacia atrás acepta `past_hours` no está probado (no verificado).
- El GFS 06 UTC del 6-dic está disponible en Open-Meteo a las 12:05 UTC, unas 6 h después (medición del equipo, 6-dic-2026, `corte.log`).

```bash
curl -s https://api.open-meteo.com/data/ncep_gfs025/static/meta.json
```

- Ese comando muestra cuándo sale la última corrida del GFS.

## El contexto de ±6 h que necesita el modelo

- La MOS del modelo usa de 6 h antes a 6 h después de cada hora que predice. MOS (Model Output Statistics) es una regresión que corrige el GFS.
- Por eso se pide `past_hours=6` y `forecast_hours = horas + 6`, y se predicen solo las horas con contexto completo.
- Con menos contexto, el modelo avisa con `UserWarning` y la calidad baja (`amanecer/final.py`).
- `make_windows()` de `gfs_forecast.py` arma ventanas por posición y no sirve para el modelo final. No usarla.

```python
X, times = get_gfs_forecast(forecast_hours=168 + 6, past_hours=6, cache_path='app/backend/gfs_cache_p6_h168.npz')
salida = times[times >= ahora_utc][:168]   # ahora_utc como 'YYYYMMDDHH'
```

- Ese es el patrón de `app/backend/ejemplo_producto.py` y `app/backend/generar_pronostico.py`, con una caché propia para 168 h.
- Esos dos scripts comparten `app/backend/gfs_cache_p6.npz` con `horas` + 6 distintas. Si uno corre y antes de 1 h se llama con otra cantidad de horas, vuelve la forma vieja sin error (`ejemplo_producto.py`, líneas 104 y 105; `generar_pronostico.py`, líneas 57 y 58).
- Una descarga del 5-dic baja 196 horas, 6 pasadas y 190 futuras, en 32 s (medición del equipo, 5-dic-2026, `01_descarga.log`).

## La caché

- Con `cache_path`, la descarga se guarda en un `.npz` y se reusa mientras tenga menos de `cache_max_age_h` horas.
- **Riesgo.** La caché no guarda con qué `forecast_hours` y `past_hours` se bajó. Si se llama con otros valores y la caché es reciente, devuelve la forma vieja.
- Conviene un archivo de caché distinto por cada combinación de parámetros.
- `.gitignore` excluye `gfs_cache.npz` y `app/backend/gfs_cache*.npz`.

## Límites de la API gratuita

| Límite | Valor |
|---|---|
| Llamadas por minuto | unas 600 |
| Llamadas por hora | 5000 |
| Llamadas por día | 10 000 |
| Costo de un mapa completo del GFS | unas 221 llamadas, una por punto |

- Fuente: `app/backend/gfs_forecast.py` y plantilla, `README.md`, sección 3.
- El producto no descarga en cada consulta del usuario. Refresca la caché cada 1 a 6 horas.
- Si Open-Meteo falla el día del cierre, no hay prórroga. El producto muestra la última descarga guardada.

## El ensamble de 31 miembros

- Open-Meteo ofrece un ensamble del GFS con 31 miembros, el control y 30 variantes, hasta unos 10 días.
- Solo guarda unos 3 días pasados, así que no se puede comparar con el WRF de 2024.
- Bajar el mapa completo choca con límites de 50 puntos por minuto y 150 por hora, y 11 de los 221 puntos llegan con el valor de un vecino.
- Fuente: medición del equipo, 6-dic-2026 (`probe1.log` a `probe3.log`). Queda fuera del MVP (producto mínimo viable).

## Tres formas de usar el GFS

| Nombre fijo | En los archivos | Qué es |
|---|---|---|
| El GFS tal cual | crudo | El GFS de 27 km llevado a los cuadros de 3 km, sin corrección de altura |
| El GFS corregido por altura | con gradiente | Baja T con −6,5 °C por km de diferencia de altura y recalcula RH con la humedad específica constante |
| El punto de Open-Meteo | punto, Open-Meteo | El valor que Open-Meteo da para una coordenada; sube T a la altura del punto y deja la RH del GFS |

- La comparación justa del modelo es contra el GFS corregido por altura, no solo contra el GFS tal cual.
- El punto de Open-Meteo no sirve como base corregida. Cuenta horas húmedas de más, +12,9 BU por ventana de 7 días frente al WRF en las lluvias de 2024 (medición del equipo, 6-dic-2026, `corte.log`).
- BU son las unidades de tizón del índice de rancha del CIP; el detalle está en `docs/equipo/05_diseno_opcion_a.md`.
- El GFS corregido por altura necesita la altura de cada cuadro, que sale del DEM de la competencia. El DEM no se sube, así que la diferencia de altura se precalcula por caserío.

## Lo que Open-Meteo no da en `gfs_forecast.py`

- La función no pide precipitación. La lluvia del GFS necesita otra llamada chica por caserío y va rotulada «lluvia del GFS de 27 km».
- Si `precipitation`, `showers`, CAPE o `freezing_level_height` llegan con `models=gfs_global` en la API actual no está probado (no verificado).

---

<!-- ARCHIVO: docs/equipo/04_producto_opciones.md -->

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

---

<!-- ARCHIVO: docs/equipo/05_diseno_opcion_a.md -->

# 05. Diseño de la opción A, Rancha al día con piso de seguridad

- Qué contiene: arquitectura, flujo de datos, los 17 caseríos, el índice cip_85, el piso de seguridad, el formato de salida, la suavización de las 7 p. m. y lo que queda fuera del MVP.
- Cuándo leerlo: antes de escribir `app/backend/rancha.py`, `app/backend/rancha_indice.py` o la página de `app/frontend/`.
- Actualizado: 8-dic-2026

## Términos de este archivo

- El GFS es el pronóstico global en cuadros de 27 km. «El GFS tal cual» no lleva cambios (en el código, «crudo»).
- «El GFS corregido por altura» ajusta la temperatura con −6,5 °C por km de diferencia de altura hasta el cuadro de 3 km y recalcula la humedad con humedad específica constante (en el código, «con gradiente»). Donde dz es negativo, sube la temperatura (Huaraz +4,92 K, corte.log, línea 2).
- El WRF es la simulación de referencia de 3 km que el modelo imita, no la realidad.
- El índice de rancha del CIP (Centro Internacional de la Papa), cip_85, da unidades de tizón (BU, blight units) por día.
- Las horas van en hora de Perú, con UTC entre paréntesis. 00 UTC son las 7 p. m. de Perú.

## Arquitectura (lotes y página estática)

- Un comando por lotes, `python app/backend/rancha.py`, baja el GFS, corre el modelo y escribe `app/frontend/public/data/rancha.json`.
- Una página estática (`index.html`, `app.js`, `estilo.css`, sin compilación) lee ese JSON. Usa Leaflet desde un CDN, teselas de OpenStreetMap y un canvas para los 70 × 35 cuadros de 3 km.
- GitHub Pages publica la última corrida. El jurado abre un enlace sin instalar nada y la página no recalcula al hacer clic.
- Con GPU, 7 días (168 mapas) tardan unos 3 s. Solo con CPU tardan unos 150 s y 2,1 GB de memoria (medición del equipo, 6-dic-2026, bench.log y bench_cpu.log).
- Sin GPU, el comando corre como trabajo programado con cada corrida del GFS, no a pedido.
- Se descartan Streamlit (difícil de desplegar con 652 MB de pesos) y una API en Hugging Face Spaces (más riesgo en tres días).

## Flujo de datos de punta a punta

1. `get_gfs_forecast` (`app/backend/gfs_forecast.py`) baja de Open-Meteo X de forma (horas, 17, 13, 4), con RH (%), T (K), U y V (m/s), fila 0 al norte y horas en UTC.
2. X cubre 7 días hacia adelante y 6 h de contexto a cada lado, porque el modelo usa de t−6 a t+6 (`models/final/README.md`).
3. `amanecer.final.Pronosticador("models/final").predecir(X, times, salida=horas)` devuelve P de forma (horas, 70, 35, 4), fila 0 al sur. Ya aplica el ajuste por hora I00.
4. La base sin modelo, G, es el mismo X interpolado de forma bilineal a los cuadros de 3 km. La interpolación usa las latitudes y longitudes de `models/final/estaticos.npz`.
5. El GFS corregido por altura sale de G con la diferencia de altura (dz) de cada caserío, precalculada una vez y guardada.
6. La suavización de las 7 p. m. se aplica solo a P (sección de abajo).
7. cip_85 se calcula por cuadro de 3 km para P y G, y por caserío para P, G y el GFS corregido por altura, que solo existe por caserío porque su dz sale del DEM.
8. La regla del piso de seguridad da el mensaje de cada caserío.
9. La lluvia del GFS se pide por punto para los caseríos y lleva el rótulo «lluvia del GFS de 27 km, el modelo no la reduce».
10. `rancha.json` reúne todo. Un texto por caserío alimenta el botón de WhatsApp y, si hay tiempo, un audio.

- La descarga de 196 h para 168 h de salida tarda 32 s con `work/sc/rancha_recon/gfs_hoy/01_descarga.py` (medición del equipo, 5-dic-2026, 01_descarga.log, fuera del repo).
- El prototipo `03_producto.py` de esa carpeta no descarga: lee `pron_actual.npz`, lee el DEM de `data/static.npz`, trae solo 8 caseríos y usa Wallin, que está descartado.
- Pedir 14 días hacia atrás para el acumulado no está probado.

## Los 17 caseríos

| Caserío | Lat | Lon | Altitud (m) | dz (m) | De dónde sale |
|---|---|---|---|---|---|
| Huaraz | −9,5333 | −77,5333 | 3052 | −757 | Wikipedia, distrito (1) |
| Olleros | −9,66697 | −77,46587 | 3336 | −520 | Wikipedia, distrito (1) |
| Recuay | −9,7169 | −77,4669 | 3394 | −564 | Wikipedia, distrito (1) |
| Cátac | −9,8 | −77,4369 | 3566 | −495 | Wikipedia, media distrital (1) |
| Ticapampa | −9,75851 | −77,44376 | 3465 | −582 | Wikipedia, distrito (1) |
| Chavín (de Huántar) | −9,58865 | −77,17719 | 3137 | −611 | Wikipedia, media distrital (1) |
| Marcará | −9,32261 | −77,60441 | 2757 | −1090 | Wikipedia, distrito (1) |
| Yungay | −9,1393 | −77,7455 | 2458 | −776 | Wikipedia, distrito (1) |
| Pisha | −9,222187 | −77,924631 | 3543 | 248 | OpenStreetMap, Pamparomás (2) |
| Huáscar | −9,1923691 | −77,9812479 | 3447 | 285 | OpenStreetMap, Pamparomás (2) |
| Nununga | −9,2267051 | −77,9028929 | 3758 | 707 | OpenStreetMap, Pamparomás (2) |
| Antaracá | −9,2190076 | −77,9120102 | 3554 | 248 | OpenStreetMap, Pamparomás (2) |
| Ocshapampa | −9,2201763 | −77,9046444 | 3627 | 634 | OpenStreetMap, Pamparomás (2) |
| Huarac Hurán | −9,2374559 | −77,969082 | 3581 | 474 | OpenStreetMap, Pamparomás (2) |
| Carachuco | −9,1907381 | −77,9977566 | 2899 | −355 | OpenStreetMap, Pamparomás (2) |
| Vicos | −9,3284958 | −77,5533058 | 3007 | −733 | OpenStreetMap, Marcará (2) |
| Huayllabamba | −8,5345307 | −77,5670096 | 3309 | 5 | OpenStreetMap, Sihuas, capital distrital como referencia (2) |

- (1) Coordenadas y altitud del cuadro de información de Wikipedia de cada distrito, consultado el 27-nov-2026. Son capitales distritales y la altitud es referencial (`app/backend/generar_alertas.py`, líneas 28 a 49).
- (2) Coordenadas de OpenStreetMap (Nominatim) del 5-dic-2026. La altitud es del DEM Copernicus de 90 m vía la API de elevación de Open-Meteo, no oficial. El origen está en `work/sc/rancha_recon/investigacion/notas.md`, líneas 70 a 86, y los valores en `work/sc/rancha_recon2/indice_andino/datos.py`, líneas 16 a 21 (los dos fuera del repo).
- dz es la altura del cuadro de 3 km menos la altura del GFS (medición del equipo, 6-dic-2026, corte.log, línea 2).
- Pisha y Antaracá caen en el mismo cuadro de 3 km. El cuadro más cercano queda de 78 a 584 m más alto que el caserío, 290 m en promedio (medición del equipo, 6-dic-2026, rev_corte.log, línea 36). Por eso conviene elegir el más parecido en altura dentro de 3 × 3 cuadros y guardar solo su índice.

## Índice cip_85

- Entra la humedad relativa (%) y la temperatura (°C) por hora, por cuadro de 3 km, con marcas YYYYMMDDHH en UTC.
- El día del CIP va de 13:00 a 12:59 del día siguiente (18 UTC a 17:59 UTC). Solo cuentan bloques completos de 24 h.
- Por día, n es la suma de horas con humedad de 85 % o más y Tm la temperatura media de esas horas.
- Las BU del día salen de la tabla de Fry (1983) según la banda de Tm y n. Las bandas son menos de 3, de 3 a 7,5, de 7,5 a 12,5, de 12,5 a 22,5, de 22,5 a 27 y más de 27 °C.
- Ejemplo en variedad susceptible. Con Tm de 15 °C, 6 horas dan 0 BU, de 7 a 9 dan 5, de 10 a 12 dan 6 y de 13 a 24 dan 7.
- Regla de 30 BU o más. Se recomienda proteger el día d si el acumulado desde la última aplicación llega a 30 BU (MS 35, MR 40) y pasó el mínimo de días.
- Se supone una aplicación el día previo al primero. Tras aplicar, el acumulado vuelve a 0.
- Mínimo de días entre aplicaciones. Es 5 en `blight.py` (UC IPM) y 7 en el código del CIP. Está sin decidir.
- Código de referencia, fuera del repo, en `work/sc/rancha_recon2/indice_andino/`. `blight.py` (188 líneas) trae la tabla, `bu`, `ventanas`, `conteo_dia`, `bu_horario` y `aplicaciones`. `test_blight.py` (76 líneas) termina con «TODAS LAS PRUEBAS OK».
- `blight.py`, línea 146, usa «más de 30». La versión con «30 o más» es `aplic` en `work/sc/producto_lab/corte/02_corte.py`, líneas 70 a 76.
- Destino en el repo. `app/backend/rancha_indice.py` y `app/backend/test_rancha_indice.py`, sin `wallin` ni rutas absolutas. La ficha es `docs/equipo/tareas/T13_portar_codigo_rancha.md`.
- Archivos nuevos de A, todos con nombre propuesto. En `app/backend/`, `rancha.py` (T16), `rancha_indice.py`, `test_rancha_indice.py`, `rancha_malla.py` y `caserios.json` (T13) y `precalcular_caserios.py` (T14). En `app/backend/formato/`, `rancha_ejemplo.json` (T19). En `app/frontend/`, `MASTER.md` (T19) y `public/data/evidencia.json` (T20).

## Piso de seguridad

| Lo marca | Mensaje |
|---|---|
| El modelo y el GFS | «Proteja el cultivo», con la mañana sugerida |
| Solo el modelo | «Proteja el cultivo», con la mañana sugerida |
| Solo el GFS | «Revise su chacra esta semana» (nunca «no fumigue») |
| Ninguno | Nivel bajo, con el orden de los caseríos |

- El modelo nunca apaga un aviso del GFS. Su aporte es marcar avisos que el GFS no ve y ordenar los caseríos.
- El GFS del piso está sin decidir. LISTA_CORTA.md usa el GFS tal cual, que esta semana da 6 «Revise» y 1 «Proteja» (medición del equipo, 6-dic-2026, corte.log).
- Los umbrales de los 4 niveles del semáforo son propios, están sin decidir y se muestran en pantalla.
- Ningún texto da dosis ni marcas. El texto remite a la etiqueta del producto y al SENASA.

## Formato de salida (`rancha.json`, propuesta)

- Hoy existen `pronostico.json` y `alertas.json` (helada), con ejemplos en `app/backend/formato/`. `rancha.json` todavía no existe y los nombres de abajo son una propuesta.

```json
{
  "version": 1,
  "meta": {"generado_utc": "2026-12-06T15:00:00Z", "gfs_corrida_utc": "2026-12-06T06:00:00Z",
           "modelo": "envío 6 + ajuste por hora I00 (models/final)", "indice": "cip_85", "cultivar": "S",
           "umbral_bu": 30, "min_dias": 5, "piso": "gfs_tal_cual", "periodo": "pronostico"},
  "malla": {"lats": [70 valores], "lons": [35 valores]},
  "dias": ["2026-12-06", "..."],
  "mapas": {"modelo": [[[0]]], "gfs": [[[0]]]},
  "caserios": [{
    "id": "carachuco", "nombre": "Carachuco", "lat": -9.1907, "lon": -77.9978, "altitud_m": 2899,
    "fila": 0, "col": 0, "dz_m": -355,
    "dias": [{"fecha": "2026-12-06", "modelo": {"horas_humedas": 0, "t_media_c": 0, "bu": 0},
              "gfs": {}, "gfs_altura": {}}],
    "lo_marca": "modelo_y_gfs", "mensaje": "Proteja el cultivo", "manana_sugerida": "2026-12-11T07:00-05:00",
    "horas": [{"t_peru": "2026-12-06T13:00-05:00", "rh_pct": 0, "t_c": 0, "viento_ms": 0, "lluvia_gfs_mm": 0}],
    "parte_texto": "...", "audio": null
  }]
}
```

- `min_dias` vale 5 en el ejemplo porque todas las cifras medidas (corte.log) usan 5 días; la decisión entre 5 y 7 sigue abierta.
- `mapas` lleva BU enteras por día en 70 × 35, con fila 0 al sur. `periodo` vale «entrenamiento» en el modo de fechas pasadas.
- El JSON no lleva el DEM de la competencia, que no se puede redistribuir.

## Suavización de la caída de las 7 p. m.

- El WRF se reinicia cada día a las 00 UTC (7 p. m.) desde el GFS. A esa hora, en Marcará, Yungay y Huaraz, la temperatura cae de 6 a 8 °C y se recupera a la hora siguiente.
- La caída media es −7,1 °C en el WRF y −7,3 °C en el modelo. El GFS tal cual da −0,8 °C (medición del equipo, 6-dic-2026, corte.log).
- El producto reemplaza la hora de las 7 p. m. (00 UTC) del modelo por el promedio de las 6 p. m. (23 UTC) y las 8 p. m. (01 UTC), si ambas existen.
- Código de referencia `suavizar` en `work/sc/producto_lab/corte/02_corte.py`, líneas 244 a 249 (fuera del repo).
- Efecto pequeño. En lluvias, el WRF pasa de 862 a 868 BU y el modelo de 730 a 722. Esta semana Carachuco baja de 35 a 33 BU (medición del equipo, 6-dic-2026, corte.log).
- La página dice que esa hora está suavizada.

## Fuera del MVP

- Wallin o Blitecast, que da 0 en todos los caseríos porque las horas húmedas caen bajo 7,2 °C.
- El audio en quechua sin un hablante de Huaylas que lo valide. Nunca lo genera un modelo de lenguaje.
- El ensamble de 31 miembros del GFS, porque la descarga gratuita no alcanza para los 221 puntos del GFS.
- El envío automático por WhatsApp o SMS. Basta el enlace `wa.me` con el texto.
- Dosis, marcas, calibrar umbrales con brotes observados y la pestaña de helada de la época seca.

---

<!-- ARCHIVO: docs/equipo/06_tareas.md -->

# 06. Tareas pendientes

- Qué contiene: el índice de las 27 tareas pendientes, con su opción, sus dependencias y su ficha, y el orden sugerido hasta el cierre.
- Cuándo leerlo: al repartir el trabajo o al elegir la próxima tarea.
- Actualizado: 6-dic-2026

## Cómo usar este índice

- Cada tarea tiene una ficha autocontenida en `docs/equipo/tareas/`, con objetivo, pasos y un criterio de aceptación verificable.
- «Común» vale para A y para B. Las tareas de A esperan la elección del producto, salvo T13, que no cuesta nada si el equipo cambia a B.
- T26 solo se activa si el equipo elige B. Las opciones están en `docs/equipo/04_producto_opciones.md` y el diseño de A en `docs/equipo/05_diseno_opcion_a.md`.
- Al terminar una tarea, se marca en esta tabla con «hecha» y la fecha.

## Índice

| ID | Tarea | Opción | Depende de | Ficha |
|---|---|---|---|---|
| T01 | Subir el trabajo al repositorio oficial | común | T02, T07 | `tareas/T01_subir_repo.md` |
| T02 | Alojar los pesos y publicar el enlace | común | decisión del destino, T07 | `tareas/T02_alojar_pesos.md` |
| T03 | Corregir `generar_pronostico.py` al ajuste por hora I00 | común | T02 | `tareas/T03_pronostico_i00.md` |
| T04 | Actualizar los README desactualizados | común | ninguna | `tareas/T04_readmes_desactualizados.md` |
| T05 | Cuadrar el cuaderno y probarlo en Kaggle o Colab | común | T01, T02 | `tareas/T05_notebook_reproducible.md` |
| T06 | Probar la instalación limpia en CPU | común | T02 | `tareas/T06_instalacion_cpu.md` |
| T07 | Decidir si `estaticos.npz` se publica | común | lectura de las bases, decisión del equipo | `tareas/T07_licencia_estaticos.md` |
| T08 | Reescribir el README para el producto | común | T02, T06, T11, producto | `tareas/T08_readme_producto.md` |
| T09 | Llenar `REPORTE_PRODUCTO.md` | común | elección, T06, T11 | `tareas/T09_reporte_producto.md` |
| T10 | Prueba de una persona ajena con un clon limpio | común | T01, T02, T08, producto | `tareas/T10_prueba_clon_limpio.md` |
| T11 | Video pitch de 5 minutos o menos | común | producto | `tareas/T11_video_pitch.md` |
| T12 | Inscripción, formulario oficial y envíos finales | común | T01, producto, T11 | `tareas/T12_formulario_y_envios.md` |
| T13 | Subir al repo el código de referencia de la rancha | A | ninguna | `tareas/T13_portar_codigo_rancha.md` |
| T14 | Elegir el cuadro de 3 km de cada caserío y precalcular dz | A | T13 | `tareas/T14_caserios_cuadro_y_dz.md` |
| T15 | Piso de seguridad, niveles y mensajes | A | T13, decisiones | `tareas/T15_niveles_y_piso.md` |
| T16 | Escribir `rancha.py`, el cálculo por lotes | A | T02, T13, T14, T15 | `tareas/T16_rancha_lotes.md` |
| T17 | Lluvia del GFS en los caseríos | A | T16 | `tareas/T17_lluvia_gfs.md` |
| T18 | Modo de fechas pasadas, rotulado | A | T16 | `tareas/T18_fechas_pasadas.md` |
| T19 | Construir la página estática | A | formato de `rancha.json` | `tareas/T19_frontend.md` |
| T20 | Panel «¿Por qué el modelo?» | A | ninguna (T19 para mostrarlo) | `tareas/T20_panel_por_que_modelo.md` |
| T21 | Parte para WhatsApp y audio | A | T15, T16 | `tareas/T21_parte_whatsapp_audio.md` |
| T22 | Línea de la mejor mañana para fumigar (C) | A | T13, T15, T17 | `tareas/T22_mejor_manana.md` |
| T23 | Publicar en GitHub Pages y refrescar los datos | A | T01, T16, T19 | `tareas/T23_pages_y_refresco.md` |
| T24 | Trabajo programado con cada corrida del GFS (opcional) | A | T16 | `tareas/T24_trabajo_programado.md` |
| T25 | Consultar a técnicos de Áncash | A | ninguna | `tareas/T25_validacion_con_usuarios.md` |
| T26 | Plan B, Hora de vaciado | B | elección de B, T02 | `tareas/T26_plan_b_hora_de_vaciado.md` |
| T27 | Granizo, frase fija y testimonio | común | T11, T19 | `tareas/T27_granizo.md` |

- «Producto» en la columna de dependencias significa T16 y T19 si el equipo elige A, o T26 si elige B.

## Plazos que mandan el orden

- Inscripciones hasta el lunes 7-dic a las 23:59 de Lima.
- Cierre de Kaggle y entregables el martes 8-dic a las 23:59 de Lima, sin prórroga (`README.md`, sección «Fechas clave»).
- El video necesita el producto listo hacia el 7-dic.

## Orden sugerido

### Hoy, domingo 6-dic

1. Elegir entre A y B, y cerrar las tres decisiones de T15 si se elige A.
2. T12, primer paso. Confirmar la inscripción.
3. T13, que desbloquea casi todo A, y T04, que no depende de nada.
4. T02, decidir el destino de los pesos y empezar la subida, que tarda por los 652 MB.

### Día 1, lunes 7-dic (backend y datos)

1. Carril de Python. T14, T15, T16 y T17, en ese orden. Después T03.
2. Carril de página. T19 con el `rancha_ejemplo.json` hecho a mano, y T20.
3. Carril de documentos. T07, T06, el borrador de T08 y T09, y T27 (frase fija en la página y límites en el reporte).
4. Carril de usuarios. T25 en paralelo, y el guion de T11.
5. Antes de las 23:59, inscripción confirmada (T12).

### Día 2, martes 8-dic (producto, repositorio y video)

1. Mañana. T21, T22 y T18. Corrida de `rancha.py` con el GFS vigente para Pages y T23. La primera corrida real cierra T16 el día 1.
2. Mediodía. T05 y T10 con una persona ajena, sobre un clon limpio del repositorio, que sigue privado (`docs/equipo/10_decisiones.md`).
3. Tarde. Grabar y subir el video (T11), con el producto corriendo en local. Cerrar T08 y T09 con sus enlaces.
4. Antes de las 23:59, en este orden y con margen. Envíos finales marcados en Kaggle (T12), la última subida y el repositorio vuelto a público (T01), T23 y el formulario oficial con los enlaces (T12).
5. T24 solo si sobra tiempo. Antes de la final del 12-dic, repetir T23 con el GFS vigente.

### Si el equipo elige B

- Hoy, T26 hasta su paso 3. Si B se descarta, se vuelve a A sin perder T13.
- Las tareas comunes siguen el mismo orden, y T13 a T25 quedan en espera.

## Fuentes

- Tareas pendientes del inventario del equipo, 6-dic-2026, sin la del caserío 18, que se quita.
- `README.md`, secciones 4 y «Fechas clave»; `docs/equipo/05_diseno_opcion_a.md`; sección «MVP en dos días (A)» de `docs/equipo/04_producto_opciones.md`.

---

<!-- ARCHIVO: docs/equipo/07_como_correr.md -->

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

---

<!-- ARCHIVO: docs/equipo/08_hallazgos.md -->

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

---

<!-- ARCHIVO: docs/equipo/09_glosario.md -->

# 09. Glosario

- Qué contiene: los términos del proyecto en orden alfabético, cada uno en una línea, con el nombre que usan los archivos cuando es otro.
- Cuándo leerlo: ante cualquier término desconocido y antes de escribir un texto para el repo, la página o el video.
- Actualizado: 8-dic-2026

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
- **Mensajes del producto.** «Proteja el cultivo» y «Revise su chacra esta semana»; nunca «no fumigue».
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

---

<!-- ARCHIVO: docs/equipo/10_decisiones.md -->

# 10. Decisiones y lecciones

- Qué contiene: las decisiones del equipo con fecha y razón, y las lecciones, es decir, lo que no hay que repetir.
- Cuándo leerlo: antes de reabrir una decisión, de proponer una idea ya descartada o de repetir un paso que ya falló.
- Actualizado: 8-dic-2026

## Términos y fuentes de este archivo

- El modelo convierte el GFS (pronóstico mundial en cuadros de 27 km) en mapas de 3 km de humedad relativa (RH), temperatura (T) y viento (U, V). El WRF es la simulación de referencia que imita, no la realidad.
- El índice de rancha del CIP (cip_85) suma unidades de tizón (BU). El piso de seguridad es la regla por la que el modelo nunca apaga un aviso del GFS.
- «El GFS tal cual» es el GFS sin corrección (en los archivos, crudo). «El GFS corregido por altura» ajusta T con −6,5 °C por km de diferencia de altura hasta el cuadro de 3 km y recalcula RH (en los archivos, con gradiente).
- Fuente general: registro de decisiones del equipo, fuera del repo. Cuando la fuente es otra, va entre paréntesis.
- Las fechas son de 2026. Una decisión posterior manda sobre una anterior.

## Decisiones del modelo y de Kaggle

- **27-nov. El modelo pasa a cerrado** y el trabajo pasa al producto. Las pruebas de persistencia, suavizado, corrida diaria y recencia no dan una mejora validable. Después, la única mejora que entra es el ajuste por hora I00 del 4-dic.
- **4-dic. El cómputo con datos va a una máquina con GPU.** Una computadora personal se cuelga al entrenar 3 U-Net a la vez, y la GPU es de 5 a 9 veces más rápida.
- **4-dic. Todo envío se reproduce solo con los datos oficiales.** Ningún ajuste se calibra contra la tabla pública, porque las Bases piden entrenar y predecir solo con los datos oficiales (Bases, p. 6).
- **4-dic. `sub_i00` se sube y se decide marcarlo como final** junto con el envío 7 (0,51291); el cambio en Kaggle sigue pendiente (ver `docs/equipo/00_estado.md`). El ajuste por hora I00 pasa un backtest con un hueco de dos semanas y un crítico independiente, y se reproduce con los datos oficiales.
- **5-dic. Toda mejora del modelo se acepta con la métrica oficial** en la validación local. La métrica interna pesaba la RH 1,48 veces de más (análisis del equipo, 5-dic, `metrica_oficial.md`).
- **5-dic. Solo se sube a Kaggle lo que pasa la regla de aceptación y el crítico.** `sub_p1` se arma y no se sube, porque falla el hueco y la media de dominio de la RH.
- **5-dic. Nada del código de otro equipo** entra al proyecto, por originalidad y por la regla de no colaborar entre equipos.

## Decisiones del repositorio

- **5-dic. Pasar a los entregables** (repo, cuaderno, producto y video). Producto y video suman 55 de los 100 puntos, y a esa fecha no hay repo, `README.md`, reporte, app ni video.
- **5-dic. El repo se recrea desde la plantilla oficial**, porque las Bases lo piden así. El repo vacío previo queda renombrado.
- **5-dic. El cuaderno corre por defecto en modo completo**, porque la regla pide entrenar el modelo. El modo pesos reproduce el envío en unos 30 s.

## Decisiones del producto

- **5-dic. Enfoque A, cálculo por lotes y página estática.** La demo funciona con caché y el jurado abre un enlace; Streamlit y una API en Hugging Face Spaces tienen más riesgo de despliegue (análisis del equipo, 5-dic, diseño de A).
- **5-dic. Blitecast queda descartado y entra el índice de rancha del CIP**, con RH de 85 % o más. Blitecast da 0 en todos los caseríos, porque las horas húmedas caen bajo 7,2 °C.
- **5-dic. El parte en audio va solo en castellano.** Sin un hablante del quechua de Huaylas que lo valide, no hay versión en quechua, y nunca la genera un modelo de lenguaje.
- **6-dic. La promesa de A cambia.** El modelo nunca apaga un aviso del GFS, el GFS queda como piso de seguridad y la regla pasa a 30 BU o más (análisis del equipo, 6-dic, `LISTA_CORTA.md`).
- Razón del cambio. La prueba de corte muestra que el modelo cambia recomendaciones, pero el único brote documentado favorece al GFS y no hay evidencia fuera del entrenamiento.
- **6-dic. «Hora de vaciado» queda como plan B** y la mejor mañana para fumigar, como una línea dentro de A. B depende del viento, lo más débil del modelo, y la mañana sola no se sostiene en diciembre.
- **6-dic. Quedan fuera del MVP** el ensamble de 31 miembros, Blitecast y el audio en quechua. La descarga del ensamble no está resuelta.
- **6-dic. El salto de las 7 p. m. (00 UTC) se suaviza en el producto** y la pantalla lo dice. Está en el propio WRF, el modelo lo aprende y suavizarlo cambia poco el índice.
- **6-dic. Toda idea de producto se mide contra el GFS corregido por altura**, no solo contra el GFS tal cual. El GFS tal cual exagera la ventaja del modelo, y el punto de Open-Meteo no corrige la humedad.
- **6-dic, propuesta. El granizo queda fuera del producto.** Entra solo como testimonio en el video, y la página remite a los avisos del SENAMHI. El modelo no ve el granizo, el GFS no separa las tardes con granizo y un botón después del granizo repetiría el índice de rancha cip_85 que la tarjeta ya muestra (`docs/equipo/04_producto_opciones.md`, sección Granizo).
- **6-dic, decisión. El repositorio oficial pasa a privado hasta el cierre.** El equipo sube ahí su trabajo desde el 6-dic y lo lee con las invitaciones del integrante dueño. Los pesos esperan a T02, `estaticos.npz` a T07 y `train/referencia_envio_final.zip`, con las predicciones del test, a T01. El martes 8-dic, después de marcar los envíos finales de Kaggle y con margen antes de las 23:59, el repositorio vuelve a público, porque las Bases piden un repositorio público (p. 4) y sin ese entregable no hay preselección. Así el código y el cuaderno quedan a la vista de otros equipos el menor tiempo posible antes del cierre (Bases, p. 6, regla 7c; Kaggle, sección 6b; `docs/equipo/01_reto_reglas_rubrica.md`). GitHub Pages no funciona en un repositorio privado con la cuenta gratuita, así que T23 va después de volverlo público.
- **6-dic, pendiente. Qué GFS hace de piso en A.** Con el GFS tal cual salen 6 «Revise el cultivo en los próximos 3 días» y 1 «Proteja el cultivo»; con el GFS corregido por altura, solo Carachuco.
- **6-dic, pendiente.** A o B, los umbrales de los 4 niveles y quién llama a la agencia agraria o al SENAMHI. Ver `docs/equipo/00_estado.md`.
- **8-dic. Arreglos de la auditoría pensando en el cliente** (`work/producto/auditoria_web_2026-12-08.md`, fuera del repo). «Revise el cultivo en los próximos 3 días» pasa a «Revise su chacra esta semana», porque los 3 días no tenían fuente; el parte deja de decir «noches y mañanas húmedas», que contradecía al modelo; la página calcula el día en curso con el reloj y avisa si el dato tiene más de 24 h; los datos de ejemplo solo salen con `?demo`.

## Lo que no hay que repetir

1. **Entrenar varias redes a la vez en una computadora personal.** El 25-nov una se cuelga con 3 U-Net en paralelo. El cómputo con datos va a una máquina con GPU.
2. **Subir un `.gz` a Kaggle.** Da el error «No .csv or .parquet found». Se sube siempre el `.zip` del CSV.
3. **Subir un envío que no se reproduce con los datos oficiales.** Ningún ajuste sale de la tabla pública (Bases, p. 6).
4. **Citar horas húmedas sin umbral, período ni si está dentro del entrenamiento.** «58 frente a 175 h» vale solo para RH de 90 % o más en junio. Con 85 % o más, el modelo da −20 % en lluvias y −41 % en junio.
5. **Fijar un índice agronómico sin probarlo antes contra el WRF** en los cuadros de 3 km del usuario. Blitecast da 0.
6. **Decir «20 ms» (o 18 ms) por mapa sin aclarar que vale solo en lotes de 128.** Una hora suelta toma 0,24 s.
7. **Decir que el ensamble «cabe» sin medir la descarga**, o llamar «GFS corregido» al punto de Open-Meteo, que solo corrige T.
8. **Contar sin la unidad.** «48 de 66» son horas de tarde, de 12 a 4 p. m., no tardes.
9. **Afirmar que en Pamparomás el modelo y el WRF dan 0.** En Huáscar avisan los tres. Tampoco escribir «12-11» por 11-dic.
10. **Usar «más de 30» BU.** La regla del CIP es 30 o más. El `blight.py` de fuera del repo usa «más de 30» y se corrige al portarlo.
11. **Pedir a un análisis automático salidas largas sin control.** Dos rondas de ideas se pierden por un JSON truncado; los campos de salida van cortos.
12. **Dar por bueno un resultado sin comprobar que responde lo pedido** y que la síntesis recibe todas las verificaciones.
13. **Validar una receta distinta de la que se envía.** La receta del envío, con 19 épocas y el entrenamiento completo, se valida tarde.
14. **Prometer lluvia, granizo o cualquier variable que el modelo no da.** Si se muestra, va rotulada «GFS de 27 km».
15. **Prometer que el producto predice brotes.** Es un índice de condiciones favorables, medido contra el WRF y no contra la realidad.
16. **Llamar al modelo con una sola hora de GFS.** Necesita 6 h antes y 6 h después de cada hora (`models/final/README.md`).

---

<!-- ARCHIVO: docs/equipo/tareas/T01_subir_repo.md -->

# T01. Subir el trabajo del equipo al repositorio oficial

- Qué contiene: la ficha de la tarea T01, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- El repositorio oficial, creado desde la plantilla, recibe el código, el cuaderno, el reporte y el enlace a los pesos, y es público al cierre.
- El 6-dic el repositorio pasa a privado y recibe la primera subida, sin los pesos, sin `estaticos.npz` y sin `train/referencia_envio_final.zip`. La copia local de trabajo ya tiene `.git`, con el repositorio como `origin`.

## Por qué importa

- La URL del repositorio es el entregable B. Sin los cuatro entregables no hay preselección (`README.md`, sección 0).
- Mueve reproducibilidad (10 puntos) y el uso del modelo y funcionamiento (15 puntos).

## Archivos que toca

- Todo el repositorio, sobre todo `.gitignore`.

## Pasos

1. Confirmar con el integrante dueño del repositorio el permiso para cada subida. El repositorio es privado hasta el martes 8-dic y vuelve a público después de marcar los envíos finales de Kaggle, con margen antes de las 23:59 (`docs/equipo/10_decisiones.md`).
2. Trabajar en la copia local, que ya tiene `.git`, o en un clon del repositorio, y subir con commit y push.
3. Agregar al `.gitignore` la regla que decida T02, porque hoy no excluye `*.pt` ni `*.npy` y vuelve a incluir `models/final/*.npz` (`!models/final/*.npz`), con `estaticos.npz` (T07). Repetir `git add -n .` y comprobar que no entre `models/final`.
4. Revisar que no entren `.venv/`, `logs/`, `.orchestra/`, `.DS_Store`, `data/`, `gfs_cache*.npz`, `*.csv`, `.env` ni `kaggle.json`.
5. Revisar que ningún script lleve rutas absolutas ni datos de la máquina de cómputo, por ejemplo los `.ps1` y `.cmd` de `train/`, `train/experimentos.csv` y `models/final/README.md`.
   - Decidir si `train/referencia_envio_final.zip`, con las predicciones del test, va público (Bases, p. 6, regla 7c; T07).
6. Correr la revisión de la memoria, hacer commit y push.
7. El martes 8-dic, volver público el repositorio antes de T23 y del formulario (T12), y comprobarlo con `gh repo view <dueño>/<repositorio> --json visibility`. El enlace público a los pesos (T02) se abre en el mismo momento, porque con el cuaderno y los pesos otro equipo reproduce el envío.

```bash
python3 docs/equipo/armar_contexto.py --solo-revisar
grep -rniE "c:.users|ssh " --include=*.py --include=*.ps1 --include=*.cmd --include=*.md .
```

## Criterio de aceptación

```bash
git ls-files | grep -E "^models/final/.*\.(pt|npy|npz)$|^data/.*\.npz$|\.env$|kaggle\.json|^logs/"
gh api repos/<dueño>/<repositorio>/contents --jq '.[].name'
```

- El primer comando no imprime nada. `models/modelo.pt`, el modelo de la plantilla que T04 conserva, queda fuera del patrón.
- El segundo lista `amanecer`, `app`, `docs`, `models`, `train`, `README.md` y `REPORTE_PRODUCTO.md`.
- El armado de la memoria dice «Revision limpia».
- Al cierre, `gh repo view` da `PUBLIC`.

## Depende de

- T02 (dónde van los pesos) y T07 (si `estaticos.npz` se publica).

## Fuentes

- `.gitignore`; `README.md`, secciones 0 y 4; `docs/equipo/armar_contexto.py`.

---

<!-- ARCHIVO: docs/equipo/tareas/T02_alojar_pesos.md -->

# T02. Alojar los pesos y publicar el enlace

- Qué contiene: la ficha de la tarea T02, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Subir `models/final` (39 archivos, 652 196 616 bytes) a Google Drive, a un Release o a Hugging Face, con acceso para cualquiera con el enlace.
- Agregar un script que baje los archivos y compare cada MD5 con `models/final/manifest.json`.

## Por qué importa

- La plantilla pide los pesos en `models/` o su enlace en el README si pasan de 100 MB (`README.md`, sección 4).
- Sin los pesos nadie fuera del equipo corre el modelo, y caen reproducibilidad y uso del modelo.

## Archivos que toca

- `models/final/*`, `models/README.md`, `README.md` y un script nuevo, por ejemplo `models/descargar_pesos.py` (nombre propuesto).

## Pasos

1. Decidir el destino con el integrante dueño del repositorio. Cada archivo pesa menos de 100 MB; el mayor, `mos_global_W2.npy`, pesa 46 MB (`models/final/manifest.json`).
2. Subir la carpeta y copiar el enlace público.
3. Escribir el script, que baja los 39 archivos a una carpeta y compara el MD5 de cada uno con `manifest.json`.
4. Poner el enlace y el comando en `README.md` y en `models/README.md`.
5. Probar en una carpeta vacía, fuera de la copia de trabajo.

## Criterio de aceptación

```bash
python models/descargar_pesos.py --destino pesos_prueba
python -c "from amanecer.final import Pronosticador; Pronosticador('pesos_prueba', device='cpu'); print('carga OK')"
```

- El script informa 39 de 39 MD5 iguales y el segundo comando imprime «carga OK».
- `grep -n "drive.google\|huggingface\|releases" README.md` muestra el enlace.

## Depende de

- La decisión del destino y T07, si `estaticos.npz` no puede publicarse.

## Fuentes

- `models/final/manifest.json`; `models/final/README.md`; `README.md`, sección 4.

---

<!-- ARCHIVO: docs/equipo/tareas/T03_pronostico_i00.md -->

# T03. Corregir generar_pronostico.py al ajuste por hora I00

- Qué contiene: la ficha de la tarea T03, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `app/backend/generar_pronostico.py` usa el modelo del envío final tal como está en `models/final`, con el ajuste por hora I00.
- I00 es la corrección final de temperatura y humedad a las 7 a. m., 10 a. m., 1 p. m. y 4 p. m. (12, 15, 18 y 21 UTC).

## Por qué importa

- El producto debe usar el mismo modelo del envío de Kaggle (regla 2 de `AGENTS.md`). Mueve uso del modelo y funcionamiento (15 puntos).
- Hoy la línea 65 llama `p.combinar(comp, correccion_12utc=False)`, que apaga I00, y las líneas 66 a 70 restan 0,4 K a las 12 UTC en julio y agosto.
- La línea 37 describe el modelo como «envío 7», que ya no es el vigente.

## Archivos que toca

- `app/backend/generar_pronostico.py`.

## Pasos

1. Conservar la línea 63, que crea `p`, y reemplazar las líneas 64 a 70 por `P = p.predecir(X, times, salida=salida)`, que aplica I00 desde `models/final/config.json`. Ajustar el `return` de la línea 71, que devuelve `mask`, y su uso en la línea 75.
2. Quitar `MESES_C12`, la opción `--correccion-12utc` y la clave `correccion_12utc` del JSON.
3. Cambiar el texto `MODELO` a «envío 6 + ajuste por hora I00».
4. Agregar `--desde` y `--hasta`, que pasan `start_date` y `end_date` a `get_gfs_forecast` y dejan 6 h de contexto a cada lado.
5. Usar un nombre de caché distinto por cada valor de `--horas`, porque la caché no guarda con qué horas se bajó (`app/backend/gfs_forecast.py`, líneas 112 a 116). Con `--desde` la función no usa la caché (línea 112).

## Criterio de aceptación

```bash
grep -n "envío 7\|correccion_12utc\|MESES_C12" app/backend/generar_pronostico.py
python app/backend/generar_pronostico.py --horas 24 --device auto
python app/backend/generar_pronostico.py --desde 2024-03-01 --hasta 2024-03-02 --salida pron_prueba.json
```

- El `grep` no imprime nada y las dos corridas terminan sin error.
- Con el mismo X, la salida es idéntica a `Pronosticador.predecir(X, times, salida)` sin parámetros extra.

## Depende de

- T02 para tener los pesos en la máquina que corre la prueba.

## Fuentes

- `app/backend/generar_pronostico.py`, líneas 37 y 54 a 71; `models/final/README.md`; `amanecer/final.py`.

---

<!-- ARCHIVO: docs/equipo/tareas/T04_readmes_desactualizados.md -->

# T04. Actualizar los README desactualizados

- Qué contiene: la ficha de la tarea T04, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `models/README.md` y `app/frontend/README.md` describen el modelo y los datos vigentes.

## Por qué importa

- El jurado y la organización pueden probar el repositorio siguiendo los README. Un README que contradice al código resta reproducibilidad (10 puntos).

## Archivos que toca

- `models/README.md`, líneas 5 a 25. Hablan del «envío 7» (0,51291) y de un modelo viejo de 3 semillas.
- `app/frontend/README.md`, línea 9. Dice que el JSON trae `dem`, pero `generar_pronostico.py` lo omite porque el DEM no se redistribuye.
- El `README.md` raíz se reescribe entero en T08.

## Pasos

1. En `models/README.md`, describir el modelo vigente, envío 6 + ajuste por hora I00 (0,51381 en la tabla pública), y remitir a `models/final/README.md`.
2. Dejar `models/modelo.pt` y `models/normalizacion.npz` descritos como modelo inicial de la plantilla, sin uso.
3. En `app/frontend/README.md`, quitar `dem`, describir `rancha.json` si se eligió A y quitar «Framework por decidir».

## Criterio de aceptación

```bash
grep -nE "env[ií]o 7|0,51291|3 semillas" models/README.md
grep -nw "dem" app/frontend/README.md
```

- Ninguno de los dos comandos imprime líneas que presenten esos datos como vigentes.

## Depende de

- Ninguna.

## Fuentes

- `models/README.md`; `models/final/README.md`; `models/final/config.json`; `app/frontend/README.md`; `app/backend/generar_pronostico.py`, líneas 13 y 14.

---

<!-- ARCHIVO: docs/equipo/tareas/T05_notebook_reproducible.md -->

# T05. Cuadrar el cuaderno y probarlo en Kaggle o Colab

- Qué contiene: la ficha de la tarea T05, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `train/submission_notebook.ipynb` describe bien su modo por defecto y corre en Kaggle o Colab con los datos oficiales.

## Por qué importa

- La plantilla exige este cuaderno, con semillas fijas, rutas relativas y salidas guardadas, y que corra en Kaggle o Colab (`README.md`, sección 4).
- Mueve reproducibilidad (10 puntos). La organización puede pedir reproducir el envío.

## Archivos que toca

- `train/submission_notebook.ipynb` y `train/referencia_envio_final.zip`.

## Pasos

1. Corregir el texto de la celda 0. Hoy dice que el modo por defecto es `pesos`, pero el código usa `completo`, que es lo decidido el 5-dic.
2. Agregar una celda que clone el repositorio público y baje los pesos con el script de T02, para Kaggle o Colab.
3. Esperar la decisión de T01 y T07 sobre `train/referencia_envio_final.zip`, que el modo `pesos` usa para comparar. El `.gitignore` lo deja fuera por la regla 7c de las Bases (p. 6).
4. Correr el modo `pesos` en Kaggle o Colab con los datos oficiales. Correr ahí el modo `completo` no está verificado.
5. Mantener las salidas guardadas de la corrida completa.

## Criterio de aceptación

```bash
AMANECER_MODO=pesos jupyter nbconvert --to notebook --execute train/submission_notebook.ipynb --ExecutePreprocessor.timeout=-1 --output prueba_pesos.ipynb
```

- La salida termina con «OK: el modo pesos reproduce el envio final».
- Hay un enlace a una corrida guardada en Kaggle o Colab, con la celda de clonado, que termina con esa misma línea. La corrida local no basta para el objetivo.
- El texto de la celda 0 dice que el modo por defecto es `completo`.

## Depende de

- T01 (repositorio subido) y T02 (pesos alojados).

## Fuentes

- `train/submission_notebook.ipynb`, celdas 0, 2 y 18; `README.md`, sección 4.
- Modo `pesos` en unos 30 s y modo `completo` en 89,2 min en una GPU (medición del equipo, 5-dic-2026, notebook_pesos.log y notebook_completo.log).

---

<!-- ARCHIVO: docs/equipo/tareas/T06_instalacion_cpu.md -->

# T06. Probar la instalación limpia en CPU

- Qué contiene: la ficha de la tarea T06, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Comprobar que `requirements.txt` instala en un entorno nuevo y que el modelo corre solo con CPU.

## Por qué importa

- La persona del jurado quizá no tenga GPU. Mueve reproducibilidad (10 puntos) y el uso del modelo y funcionamiento (15 puntos).
- La instalación limpia en CPU no está probada.

## Archivos que toca

- `requirements.txt` y la sección de instalación de `README.md`.

## Pasos

1. Crear un entorno nuevo en una laptop sin GPU e instalar las dependencias.
2. Bajar los pesos con el script de T02.
3. Correr 48 h con el GFS de hoy en CPU y anotar tiempo y memoria.
4. Si torch baja la versión con CUDA y pesa demasiado, probar el índice de paquetes de CPU de PyTorch y anotarlo en el README.

```bash
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python app/backend/ejemplo_producto.py --horas 48 --device cpu
```

## Criterio de aceptación

- Los comandos terminan sin error en una máquina sin GPU y crean `app/backend/salidas/alerta_heladas.png`.
- El README anota el tiempo y la memoria medidos, con el procesador.
- Referencia del equipo en una CPU de escritorio de 20 hilos. Cargar el modelo tarda 1,6 s, 48 h tardan 44 s y 7 días unos 150 s, con 2,1 GB de memoria (medición del equipo, 6-dic-2026, bench_cpu.log).

## Depende de

- T02 (pesos alojados).

## Fuentes

- `requirements.txt`; `README.md`, sección 2; `app/backend/ejemplo_producto.py`.

---

<!-- ARCHIVO: docs/equipo/tareas/T07_licencia_estaticos.md -->

# T07. Decidir si estaticos.npz se publica

- Qué contiene: la ficha de la tarea T07, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Decidir si `models/final/estaticos.npz` puede ir al repositorio público o si se recalcula desde el `static.npz` de cada usuario.

## Por qué importa

- `estaticos.npz` trae canales derivados del DEM de la competencia; el canal 0 es el DEM estandarizado (`models/final/README.md`, sección «Límites»).
- Los datos de la competencia no se redistribuyen (regla 7 de `AGENTS.md`). Un error aquí arriesga el cumplimiento de las bases.
- El `.gitignore` deja fuera `models/final/*.npz` y `models/normalizacion.npz` hasta esta decisión.
- `unet_stats.npz`, `mos_local.npz`, `especialista00.npz` y `models/normalizacion.npz` traen estadísticas derivadas de los datos de entrenamiento, como la climatología horaria del WRF. También van en la consulta.
- `train/referencia_envio_final.zip` trae las predicciones del test, y las Bases prohíben compartir predicciones con otros equipos (regla 7c).

## Archivos que toca

- `models/final/estaticos.npz`, `amanecer/geometria.py`, `amanecer/final.py` y `.gitignore`, solo si la decisión cambia algo.

## Pasos

1. Leer las bases sobre redistribución de datos y derivados, y sobre publicar predicciones del test.
2. Si hay duda, preguntar a la organización por el canal oficial y guardar la respuesta.
3. Si no se publica, recalcular esos canales al cargar desde `data/static.npz`, comprobado por hash, y excluir el archivo en `.gitignore`.
4. Anotar la decisión en `docs/equipo/10_decisiones.md`.

## Criterio de aceptación

- La decisión está escrita en `docs/equipo/10_decisiones.md`, con fecha y fuente.
- Si el código cambia, el modo `pesos` del cuaderno sigue terminando con «OK: el modo pesos reproduce el envio final».

```bash
AMANECER_MODO=pesos jupyter nbconvert --to notebook --execute train/submission_notebook.ipynb --ExecutePreprocessor.timeout=-1 --output prueba_pesos.ipynb
```

## Depende de

- La lectura de las bases y la decisión del equipo.

## Fuentes

- `models/final/README.md`, sección «Límites»; `.gitignore`; `AGENTS.md`, regla 7.

---

<!-- ARCHIVO: docs/equipo/tareas/T08_readme_producto.md -->

# T08. Reescribir el README para el producto

- Qué contiene: la ficha de la tarea T08, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `README.md` deja de ser la plantilla y explica el producto, para quién es y cómo correrlo en pocos pasos.

## Por qué importa

- La plantilla lo pide con qué hace, para quién, instalación, ejecución, enlace al video e integrantes (`README.md`, sección 4).
- La organización puede probar el README en la preselección. Mueve reproducibilidad (10 puntos) y valor al usuario (20 puntos).

## Archivos que toca

- `README.md`.

## Pasos

1. Escribir qué hace el producto y para quién, en un párrafo, con la opción elegida (`docs/equipo/04_producto_opciones.md`).
2. Escribir la instalación, la descarga de pesos (T02), el comando del producto y cómo abrir la página.
3. Corregir la estructura, porque los scripts del producto viven en `app/backend/` y no en `app/`.
4. Agregar el enlace de GitHub Pages, el del video y los nombres de los integrantes, con su permiso para publicarlos.
5. Anotar los tiempos en CPU de T06 y agradecer al IA LAB de la Universidad de Lima por la GPU.
6. Conservar la referencia a los datos oficiales y la cita que piden las bases para su uso.

## Criterio de aceptación

```bash
grep -nE "\[link\]|Repositorio base|Use this template" README.md
grep -n "app/gfs_forecast.py\|app/ejemplo_producto.py" README.md
grep -nE "^\s+├── gfs_forecast.py|app/salidas" README.md
```

- Ninguno de los tres comandos imprime nada, y el bloque «Estructura» pone los scripts bajo `app/backend/`.
- Una persona ajena llega a ver el producto siguiendo solo el README (T10).

## Depende de

- T02, T16 y T19 (o la ficha de B, T26), T06 para los tiempos y T11 para el enlace del video.

## Fuentes

- `README.md`, secciones 0 a 4; `docs/equipo/05_diseno_opcion_a.md`; `docs/equipo/07_como_correr.md`.

---

<!-- ARCHIVO: docs/equipo/tareas/T09_reporte_producto.md -->

# T09. Llenar REPORTE_PRODUCTO.md

- Qué contiene: la ficha de la tarea T09, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `REPORTE_PRODUCTO.md` responde sus 6 preguntas con cifras y fuentes, sin corchetes de plantilla.

## Por qué importa

- El jurado lo lee en la preselección antes del video (`README.md`, sección «El reporte del producto»). Toca valor, uso del modelo y originalidad.

## Archivos que toca

- `REPORTE_PRODUCTO.md`.

## Pasos

1. Tabla del modelo. Arquitectura con 30 U-Net, MOS global y local, especialista de las 7 p. m. (00 UTC) y ajuste por hora I00 (`models/final/README.md`).
2. Tamaño de los pesos, 652 MB (`models/final/manifest.json`). El número de parámetros no está medido, así que se mide o se dice «no medido».
3. Puntaje de la tabla pública, 0,51381 (`models/final/config.json`). Validación local con la métrica oficial, tomada de `docs/equipo/08_hallazgos.md`.
4. Tiempo de inferencia. La plantilla pide 24 h; el equipo midió 48 h, 1,06 s en GPU y 44 s en CPU (medición del equipo, 6-dic-2026, bench.log y bench_cpu.log).
5. Preguntas 2 a 5 desde `docs/equipo/04_producto_opciones.md` y `docs/equipo/05_diseno_opcion_a.md`.
6. Pregunta 6, límites. El WRF no es la realidad, el modelo cuenta menos horas húmedas, no da lluvia y la evidencia sale de semanas del entrenamiento.
7. Encabezado con integrantes, enlace del producto y enlace del video.

## Criterio de aceptación

```bash
grep -nE "\[Nombre|\[link|\[Nombre del equipo\]" REPORTE_PRODUCTO.md
```

- El comando no imprime nada.
- Cada número del reporte trae su origen, archivo del repo o medición del equipo con fecha y log.

## Depende de

- La elección entre A y B, T06 para tiempos en CPU y T11 para el enlace del video.

## Fuentes

- `REPORTE_PRODUCTO.md`; `README.md`, sección «El reporte del producto»; `docs/equipo/08_hallazgos.md`.

---

<!-- ARCHIVO: docs/equipo/tareas/T10_prueba_clon_limpio.md -->

# T10. Prueba de una persona ajena con un clon limpio

- Qué contiene: la ficha de la tarea T10, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Alguien que no conoce el proyecto clona el repositorio y sigue solo el README hasta ver el producto.

## Por qué importa

- La organización puede probar el README y pedir reproducir el resultado. Mueve reproducibilidad (10 puntos).

## Archivos que toca

- `README.md` y lo que falle durante la prueba.

## Pasos

1. Elegir a una persona fuera del equipo, con una laptop sin la copia de trabajo.
2. Darle solo la URL del repositorio. Mientras sea privado, la persona necesita una invitación del integrante dueño.
3. Anotar cada paso donde se traba, sin ayudarla.
4. Corregir el README o el código y repetir el paso que falló.

## Criterio de aceptación

- La persona ve el mapa y la tarjeta de un caserío (o la pantalla de B) sin ayuda.
- Si algo falla, el paso corregido queda en el README y la prueba se repite hasta pasar.
- El clon no trae `data/*.npz`, `.venv/` ni `logs/`.

```bash
git clone https://github.com/<dueño>/<repositorio>.git prueba_limpia && cd prueba_limpia
ls data logs .venv 2>&1 | head
```

## Depende de

- T01, T02, T08 y el producto (T16 y T19, o T26).

## Fuentes

- `README.md`, sección 4; `docs/equipo/01_reto_reglas_rubrica.md`.

---

<!-- ARCHIVO: docs/equipo/tareas/T11_video_pitch.md -->

# T11. Video pitch de 5 minutos o menos

- Qué contiene: la ficha de la tarea T11, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Un video de 5 minutos o menos muestra el producto funcionando, con enlace público.

## Por qué importa

- El video es el entregable D y vale 10 puntos. También es donde el jurado ve el valor al usuario (20 puntos).

## Archivos que toca

- El enlace del video en `README.md` y en `REPORTE_PRODUCTO.md`.

## Pasos

1. Abrir con el testimonio anónimo de T27, de 15 a 20 s, y cerrar esa parte con «el granizo no se puede pronosticar con este modelo, la rancha sí».
2. Guion de A en cinco partes, que son el usuario y su decisión, el mapa de 3 km, el interruptor «modelo / GFS 27 km», la tarjeta con su mensaje y el texto para WhatsApp.
3. Cerrar con los límites dichos con claridad. El WRF no es la realidad, la evidencia sale de semanas del entrenamiento y el producto no predice brotes.
4. Usar solo cifras con fuente de `docs/equipo/08_hallazgos.md`, con su rótulo de dentro o fuera del entrenamiento.
5. Todas las horas en hora de Perú.
6. Agradecer al IA LAB de la Universidad de Lima por la GPU.
7. Grabar con el producto real, subirlo con acceso público y probar el enlace en una ventana privada.

## Criterio de aceptación

- La duración es de 5 minutos o menos y se ve el producto funcionando.
- El enlace abre sin iniciar sesión antes del martes 8-dic a las 23:59 de Lima.
- Ninguna frase dice que el modelo pronostica lluvia, granizo o brotes.

## Depende de

- El producto listo hacia el 7-dic (T16 y T19, o T26).

## Fuentes

- `README.md`, sección «Fechas clave»; `docs/equipo/01_reto_reglas_rubrica.md`; `docs/equipo/04_producto_opciones.md`; `docs/equipo/tareas/T27_granizo.md`.

---

<!-- ARCHIVO: docs/equipo/tareas/T12_formulario_y_envios.md -->

# T12. Inscripción, formulario oficial y envíos finales de Kaggle

- Qué contiene: la ficha de la tarea T12, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- El equipo queda inscrito, registra los cuatro entregables en el formulario oficial y deja marcados sus dos envíos finales en Kaggle.

## Por qué importa

- Sin inscripción ni formulario no hay preselección, aunque todo lo demás esté listo. Kaggle vale 35 puntos.

## Archivos que toca

- Ninguno del repositorio. Se trabaja en Kaggle y en el formulario oficial.

## Pasos

1. Confirmar la inscripción antes del lunes 7-dic a las 23:59 de Lima. Su estado no está verificado.
2. En Kaggle, confirmar los dos envíos finales, `sub_i00` (0,51381) y `sub_s19t45_00utc_T12` (0,51291).
3. Según la revisión de cifras del equipo, solo falta cambiar `sub_s19t45_00utc` (0,51119) por `sub_i00`. No está verificado en Kaggle.
4. Subir solo envíos que se reproducen con los datos oficiales; ningún ajuste sale de la tabla pública (Bases, p. 6).
5. Registrar en el formulario la URL de Kaggle, la del repositorio, la del producto y la del video antes del martes 8-dic a las 23:59 de Lima, con el repositorio ya público (T01).

## Criterio de aceptación

- La confirmación de la inscripción y la del formulario están guardadas.
- La página de envíos de Kaggle muestra `sub_i00` y `sub_s19t45_00utc_T12` marcados como finales.
- `gh repo view` da `PUBLIC` para el repositorio antes de enviar el formulario.

## Depende de

- T01, el producto y T11 para el formulario. La inscripción no depende de nada.

## Fuentes

- `README.md`, sección «Fechas clave»; `models/final/config.json`; `docs/equipo/01_reto_reglas_rubrica.md`.

---

<!-- ARCHIVO: docs/equipo/tareas/T13_portar_codigo_rancha.md -->

# T13. Subir al repo el código de referencia de la rancha

- Qué contiene: la ficha de la tarea T13, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Llevar al repositorio el código del índice de rancha del CIP (cip_85), sus pruebas, la lista de 17 caseríos y las funciones de la prueba de corte.
- Hoy ese código vive fuera del repo, en la carpeta `work/sc/` del equipo. Lo hace quien tenga esa carpeta.

## Por qué importa

- Sin este código no hay índice ni producto A. Es la primera tarea de A y mueve el uso del modelo y funcionamiento (15 puntos).

## Archivos que toca

- Nuevos `app/backend/rancha_indice.py`, `app/backend/test_rancha_indice.py`, `app/backend/rancha_malla.py` y `app/backend/caserios.json` (nombres propuestos).

## Pasos

1. Copiar de `work/sc/rancha_recon2/indice_andino/blight.py` a `rancha_indice.py` la tabla, `indice_banda`, `bu`, `ventanas`, `conteo_dia`, `bu_horario` y `aplicaciones`.
2. En `aplicaciones`, cambiar `acum > umbral` (línea 146) por `acum >= umbral`, como `aplic` de `work/sc/producto_lab/corte/02_corte.py`, líneas 70 a 76.
3. Dejar `min_dias` como parámetro, porque 5 o 7 días está sin decidir (T15). Quitar `wallin` y `UMB_WALLIN`.
4. Llevar a `rancha_indice.py` la función `suavizar` de `02_corte.py`, líneas 244 a 249.
5. Copiar `test_blight.py` como `test_rancha_indice.py` y agregar el caso «exactamente 30 BU aplican».
6. Pasar la lista `CASERIOS` de `work/sc/rancha_recon2/indice_andino/datos.py`, líneas 16 a 21, a `caserios.json`, con la fuente de cada fila.
7. Copiar `hacer_a_wrf` y `celdas` de `datos.py`, líneas 38 a 48, y `gfs_grad` de `02_corte.py`, líneas 53 a 59, a `rancha_malla.py`.
8. `rancha_malla.py` lee latitudes y longitudes de `models/final/estaticos.npz`, nunca de `data/static.npz`, y recibe dz ya calculado (T14).
9. Quitar rutas absolutas, la clase `Log` y toda lectura de archivos de `work/`.
10. En el docstring, quitar «otro agente» y «lab», y citar CIP, UC IPM y Fry (1983). Comprobar que la licencia del código del CIP permite la reimplementación (no verificado).

## Criterio de aceptación

```bash
python app/backend/test_rancha_indice.py
grep -nE "Path\(r'|wallin|static\.npz|Log\(" app/backend/rancha_indice.py app/backend/rancha_malla.py
python -c "import json; print(len(json.load(open('app/backend/caserios.json'))))"
```

- La prueba termina con «TODAS LAS PRUEBAS OK», el `grep` no imprime nada y el último comando imprime 17.
- Las pruebas solo usan numpy y pandas, así que corren en cualquier laptop.

## Depende de

- Ninguna. Desbloquea T14, T15, T16 y T22.

## Fuentes

- `docs/equipo/05_diseno_opcion_a.md`, secciones «Índice cip_85» y «Los 17 caseríos».
- Código fuera del repo `blight.py`, `test_blight.py`, `datos.py` y `02_corte.py` (medición del equipo, 5 y 6-dic-2026, test_blight.log y corte.log).

---

<!-- ARCHIVO: docs/equipo/tareas/T14_caserios_cuadro_y_dz.md -->

# T14. Elegir el cuadro de 3 km de cada caserío y precalcular dz

- Qué contiene: la ficha de la tarea T14, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Guardar en `app/backend/caserios.json`, para cada caserío, la fila y la columna del cuadro de 3 km y su dz.
- dz es la altura del cuadro de 3 km menos la altura del GFS, y sirve para el GFS corregido por altura.

## Por qué importa

- El cuadro más cercano queda en promedio 290 m más alto que el caserío (medición del equipo, 6-dic-2026, rev_corte.log). Sin este cuidado, el índice de los caseríos de ladera sale sesgado.
- El DEM de la competencia no se redistribuye, así que el repo guarda solo índices y dz, nunca el DEM.

## Archivos que toca

- `app/backend/caserios.json` y un script de una sola vez, por ejemplo `app/backend/precalcular_caserios.py` (nombre propuesto).

## Pasos

1. Correr en una máquina que tenga `data/static.npz` de la competencia.
2. Para cada caserío, mirar los 3 × 3 cuadros alrededor del más cercano y elegir el de altura más parecida a la del caserío.
3. Calcular dz con la orografía del GFS estimada en cajas de 0,25 grados, como `work/sc/producto_lab/corte/02_corte.py`, líneas 22 a 50 (fuera del repo).
4. Escribir en `caserios.json` solo la fila (0 a 69, fila 0 al sur), la columna (0 a 34) y dz en metros, junto al nombre y las coordenadas.
5. No escribir ningún valor del DEM, la altura absoluta del cuadro ni la diferencia de altura entre el cuadro y el caserío, porque con la altitud del caserío daría la altura del DEM.
6. Imprimir en pantalla, sin guardarlo, el dz del cuadro más cercano de cada caserío, para el criterio de aceptación.

## Criterio de aceptación

```bash
python -c "import json; c=json.load(open('app/backend/caserios.json')); print(all(0<=x['fila']<70 and 0<=x['col']<35 and 'dz_m' in x for x in c), len(c))"
```

- Imprime `True 17`.
- El dz del cuadro más cercano que imprime el script coincide con la tabla de `docs/equipo/05_diseno_opcion_a.md` (Huaraz −757 m, Marcará −1090 m). `caserios.json` guarda el cuadro elegido, que puede ser otro.

## Depende de

- T13.

## Fuentes

- `docs/equipo/05_diseno_opcion_a.md`, sección «Los 17 caseríos»; corte.log, línea 2 (medición del equipo, 6-dic-2026).

---

<!-- ARCHIVO: docs/equipo/tareas/T15_niveles_y_piso.md -->

# T15. Piso de seguridad, niveles y mensajes

- Qué contiene: la ficha de la tarea T15, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Una función da, por caserío, quién marca el aviso, el mensaje y el nivel del semáforo.
- El equipo cierra tres decisiones abiertas antes de fijar el código.

## Por qué importa

- El piso de seguridad es la promesa de A. El modelo nunca apaga un aviso del GFS. Mueve valor al usuario (20 puntos) y uso del modelo (15 puntos).

## Archivos que toca

- `app/backend/rancha_indice.py` y `app/backend/test_rancha_indice.py`.

## Decisiones abiertas

- Qué GFS hace de piso. Con el GFS tal cual, esta semana salen 6 «Revise» y 1 «Proteja»; con el GFS corregido por altura, solo Carachuco (medición del equipo, 6-dic-2026, corte.log).
- Los umbrales de los 4 niveles del semáforo. Son propios y se muestran en pantalla.
- El mínimo entre aplicaciones, 5 días (UC IPM) o 7 (CIP).

## Pasos

1. Anotar las tres decisiones en `docs/equipo/10_decisiones.md`.
2. Escribir la función con la regla de 30 BU o más para el modelo y para el GFS del piso.
3. Devolver uno de cuatro casos en el campo `lo_marca` (`modelo_y_gfs`, `solo_modelo`, `solo_gfs` o `ninguno`), con estos mensajes exactos.
   - El modelo y el GFS, o solo el modelo, dan «Proteja el cultivo», con la mañana sugerida (T22).
   - Solo el GFS da «Revise el cultivo en los próximos 3 días».
   - Ninguno da nivel bajo, con el orden de los caseríos por BU del modelo.
4. Agregar una prueba por cada caso.
5. Remitir a la etiqueta del producto y al SENASA, sin dosis ni marcas.

## Criterio de aceptación

```bash
python app/backend/test_rancha_indice.py
grep -rniE "no fumigue|brote" app/backend/rancha_indice.py
```

- Las pruebas pasan con los cuatro casos y el `grep` no imprime textos para el usuario con esas palabras.
- El nivel y su regla se pueden mostrar en la tarjeta del caserío.

## Depende de

- T13 y las tres decisiones del equipo.

## Fuentes

- `docs/equipo/05_diseno_opcion_a.md`, sección «Piso de seguridad»; `docs/equipo/04_producto_opciones.md`.

---

<!-- ARCHIVO: docs/equipo/tareas/T16_rancha_lotes.md -->

# T16. Escribir rancha.py, el cálculo por lotes

- Qué contiene: la ficha de la tarea T16, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Un comando, `python app/backend/rancha.py`, baja el GFS, corre el modelo y escribe `app/frontend/public/data/rancha.json` con 17 caseríos y 7 días horarios.

## Por qué importa

- Es el corazón de A. Sin este archivo la página no tiene datos. Mueve uso del modelo y funcionamiento (15 puntos).

## Archivos que toca

- `app/backend/rancha.py` (nuevo) y `app/frontend/public/data/rancha.json`.

## Pasos

1. Bajar el GFS con `get_gfs_forecast` para 7 días hacia adelante, más 6 h de contexto a cada lado. Usar un archivo de caché propio.
2. Cargar `Pronosticador("models/final")` una sola vez y llamar `predecir(X, times, salida=horas)`.
3. Llevar el GFS tal cual a los cuadros de 3 km y el GFS corregido por altura con `rancha_malla.py` y el dz de `caserios.json`.
4. Suavizar la hora de las 7 p. m. (00 UTC) solo en la salida del modelo.
5. Calcular cip_85 por cuadro de 3 km para el modelo y el GFS tal cual, y por caserío para las tres fuentes. El GFS corregido por altura solo existe por caserío, porque su dz sale del DEM.
6. Aplicar el piso de seguridad de T15 y escribir `rancha.json` con el formato de `docs/equipo/05_diseno_opcion_a.md`.
7. Escribir las horas en hora de Perú y la corrida del GFS desde su `meta.json`.
8. Tomar como esqueleto el prototipo `work/sc/rancha_recon/gfs_hoy/03_producto.py` (fuera del repo), cambiando Wallin por cip_85. No está revisado línea por línea. Lee el DEM de `data/static.npz`, lo que aquí no se hace, y trae solo 8 caseríos.

## Criterio de aceptación

```bash
python app/backend/rancha.py --device auto
python -c "import json; d=json.load(open('app/frontend/public/data/rancha.json')); print(len(d['caserios']), d['meta']['generado_utc'])"
```

- Imprime 17 y la hora de generación.
- Referencia de tiempo. 7 días tardan unos 3 s en GPU y unos 150 s en CPU (medición del equipo, 6-dic-2026, bench.log y bench_cpu.log).
- Referencia, no criterio. Con la entrada del GFS guardada el 5-dic, el cuadro más cercano y sin suavizar, Carachuco da 35 BU con el modelo y 32 con el GFS tal cual, y Pisha 0 y 30; suavizando las 7 p. m., Carachuco da 33 (medición del equipo, 6-dic-2026, corte.log, líneas 65 y 131). `rancha.py` no lo reproduce, porque baja el GFS de hoy y usa el cuadro de T14.
- Ningún archivo escrito contiene el DEM.

## Depende de

- T02 (pesos), T13, T14 y T15. T17 agrega la lluvia.

## Fuentes

- `docs/equipo/05_diseno_opcion_a.md`; `app/backend/gfs_forecast.py`; `amanecer/final.py`; `docs/equipo/03_gfs_open_meteo.md`.

---

<!-- ARCHIVO: docs/equipo/tareas/T17_lluvia_gfs.md -->

# T17. Lluvia del GFS en los caseríos

- Qué contiene: la ficha de la tarea T17, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `rancha.json` trae la lluvia horaria del GFS en cada caserío, con el rótulo «lluvia del GFS de 27 km, el modelo no la reduce».

## Por qué importa

- El modelo no pronostica lluvia. Mostrarla sin rótulo haría pasar al GFS por el modelo, y eso choca con la regla del modelo no decorativo.
- La línea de la mejor mañana para fumigar (T22) necesita saber si llueve.

## Archivos que toca

- `app/backend/rancha.py`.

## Pasos

1. Pedir a Open-Meteo, modelo `gfs_global`, la variable `precipitation` solo en los 17 puntos, en una llamada chica.
2. `get_gfs_forecast` no pide precipitación (`app/backend/gfs_forecast.py`, líneas 72 a 80), así que la llamada es aparte.
3. Probar si `showers` y CAPE existen para `gfs_global`. No está verificado.
4. Guardar la lluvia en la serie horaria de cada caserío, en mm, con el rótulo en `meta`.

## Criterio de aceptación

```bash
python -c "import json; d=json.load(open('app/frontend/public/data/rancha.json')); print(d['caserios'][0]['horas'][0].get('lluvia_gfs_mm'))"
```

- Imprime un número, no `None`, y `meta` trae el rótulo.
- Cada corrida hace una sola llamada pequeña para la lluvia.

## Depende de

- T16.

## Fuentes

- `app/backend/gfs_forecast.py`; `docs/equipo/03_gfs_open_meteo.md`; `docs/equipo/05_diseno_opcion_a.md`, paso 9 del flujo.

---

<!-- ARCHIVO: docs/equipo/tareas/T18_fechas_pasadas.md -->

# T18. Modo de fechas pasadas, rotulado como periodo de entrenamiento

- Qué contiene: la ficha de la tarea T18, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `rancha.py --desde --hasta` corre con el GFS histórico de Open-Meteo y la página lo rotula «periodo de entrenamiento del modelo».

## Por qué importa

- Permite mostrar el único brote documentado, Pamparomás en marzo de 2024 (Agraria.pe, 8-mar), sin presentarlo como éxito del modelo.
- La honestidad sobre la evidencia sostiene el uso del modelo (15 puntos) ante preguntas del jurado.

## Archivos que toca

- `app/backend/rancha.py` y `app/frontend/`.

## Pasos

1. Pasar `start_date` y `end_date` a `get_gfs_forecast`, con 6 h de contexto a cada lado. Con fechas, la función no usa caché y pausa 5 s entre bloques.
2. Escribir `"periodo": "entrenamiento"` en `meta` y mostrar el rótulo en la página.
3. Probar del 18-feb al 8-mar de 2024, porque el análisis acumula desde el 18-feb.
4. Explicar en la página que en Pisha, Nununga y Antaracá solo avisa el GFS tal cual, y que el piso de seguridad diría «Revise el cultivo en los próximos 3 días».

## Criterio de aceptación

```bash
python app/backend/rancha.py --desde 2024-02-18 --hasta 2024-03-08 --salida rancha_marzo.json
```

- Genera el JSON con `periodo` igual a «entrenamiento».
- En Huáscar el modelo pide proteger hacia el 2-mar y el GFS tal cual hacia el 27-feb (medición del equipo, 5-dic-2026, 02_indice.log).
- Con el 25-feb como inicio esas fechas no pueden salir, porque un día da 7 BU como máximo (`blight.py`). El GFS histórico de Open-Meteo puede diferir del de la competencia; si las fechas se mueven, se anota la diferencia.
- La página muestra el rótulo de periodo de entrenamiento.

## Depende de

- T16. Los límites de Open-Meteo, unas 5000 llamadas por hora, con unas 221 por descarga completa del GFS (`app/backend/gfs_forecast.py`, líneas 20 a 27).

## Fuentes

- `app/backend/gfs_forecast.py`; `docs/equipo/04_producto_opciones.md`, riesgos de A.

---

<!-- ARCHIVO: docs/equipo/tareas/T19_frontend.md -->

# T19. Construir la página estática

- Qué contiene: la ficha de la tarea T19, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Una página sin paso de compilación (`index.html`, `app.js`, `estilo.css`) lee `rancha.json` y muestra los seis bloques del diseño.

## Por qué importa

- Es lo que ve el jurado en el video y en la final del 12-dic. Mueve valor al usuario (20 puntos), originalidad (10) y video (10).

## Archivos que toca

- `app/frontend/index.html`, `app/frontend/app.js`, `app/frontend/estilo.css`, `app/backend/formato/rancha_ejemplo.json` (nuevo) y su copia `app/frontend/public/data/rancha.json`, que T16 reemplaza.

## Pasos

1. Escribir a mano `rancha_ejemplo.json` con el formato de `docs/equipo/05_diseno_opcion_a.md`, para no esperar a T16, y copiarlo a `app/frontend/public/data/rancha.json`, porque el servidor del criterio solo sirve `app/frontend/`.
2. Fijar primero el sistema visual (colores, tipografía y componentes) en `app/frontend/MASTER.md` y después la pantalla.
3. Mapa con Leaflet desde un CDN, teselas de OpenStreetMap y un canvas para los 70 × 35 cuadros de 3 km, con selector de día (hoy a +6).
4. Interruptor «modelo / GFS 27 km», que cambia el mapa y el semáforo.
5. Tarjeta del caserío con semáforo, mensaje, regla del nivel y barras diarias del modelo frente al GFS.
6. Línea de la mejor mañana para fumigar (T22), formulario «¿Cuándo protegió por última vez?» con su acumulado, botón de WhatsApp (T21) y panel «¿Por qué el modelo?» (T20).
7. Rótulos visibles «lluvia del GFS de 27 km» e «índice de condiciones favorables, no pronóstico de brotes».
8. Todas las horas en hora de Perú, nunca UTC.

## Criterio de aceptación

```bash
cd app/frontend && python -m http.server 8000
```

- `http://localhost:8000` abre la página sin instalar nada más.
- El interruptor cambia el mapa y el semáforo, y ninguna hora aparece en UTC.
- Los dos rótulos son visibles sin hacer clic.

## Depende de

- El formato de `rancha.json`. Con el ejemplo a mano, puede avanzar en paralelo a T16.

## Fuentes

- `docs/equipo/05_diseno_opcion_a.md`, secciones «Arquitectura» y «Formato de salida».

---

<!-- ARCHIVO: docs/equipo/tareas/T20_panel_por_que_modelo.md -->

# T20. Panel «¿Por qué el modelo?»

- Qué contiene: la ficha de la tarea T20, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Un panel de la página muestra las cifras que justifican el modelo, cada una con su fuente y su rótulo de dentro o fuera del entrenamiento.

## Por qué importa

- Responde de frente la regla del modelo no decorativo. Mueve uso del modelo (15 puntos) y prepara las preguntas de la final.

## Archivos que toca

- `app/frontend/public/data/evidencia.json` (nombre propuesto) y el bloque del panel en `app/frontend/`.

## Pasos

1. Copiar las cifras de `docs/equipo/08_hallazgos.md`, sin redondear de nuevo.
2. Validación de junio de 2024, fuera de la muestra, en los 8 caseríos del backend de helada. Error de temperatura de 0,86 °C con el modelo, 2,50 °C con el GFS corregido por altura y 5,48 °C con el GFS tal cual (medición del equipo, 5-dic-2026, resultados.log).
3. Lluvias de 2024, dentro del entrenamiento, con la cifra inflada. r del acumulado de 7 días con el WRF de 0,937 (modelo), 0,297 (GFS tal cual) y −0,057 (GFS corregido por altura) (medición del equipo, 6-dic-2026, corte.log).
4. Mismo periodo. Recomendación distinta del GFS corregido por altura en 20 de 68 ventanas, con 17 a favor del modelo (corte.log).
5. Cuidado. El modelo cuenta menos horas húmedas que el WRF, −20 % en lluvias y −41 % en junio, con humedad de 85 % o más (medición del equipo, 5-dic-2026, 03_humedad.log).
6. Aclarar que el WRF es la simulación de referencia y no la realidad.

## Criterio de aceptación

```bash
python -c "import json; e=json.load(open('app/frontend/public/data/evidencia.json')); print(all('fuente' in x and 'muestra' in x for x in e['cifras']))"
```

- Imprime `True`. Cada cifra lleva `fuente` y `muestra` («dentro» o «fuera» del entrenamiento).
- El panel no dice que el modelo acierta más que el GFS fuera del entrenamiento.

## Depende de

- Ninguna para el JSON. T19 para mostrarlo.

## Fuentes

- `docs/equipo/08_hallazgos.md`; `docs/equipo/04_producto_opciones.md`.

---

<!-- ARCHIVO: docs/equipo/tareas/T21_parte_whatsapp_audio.md -->

# T21. Parte para WhatsApp y audio

- Qué contiene: la ficha de la tarea T21, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Cada caserío con aviso trae un texto corto y un enlace `wa.me` que abre WhatsApp con ese texto. El audio en castellano es opcional.

## Por qué importa

- Llega al usuario por el canal que ya usa. Mueve valor al usuario (20 puntos) y se ve bien en el video.

## Archivos que toca

- `app/backend/rancha.py` (campo `parte_texto`), `app/frontend/` (botón) y, si hay audio, `app/frontend/public/data/audio/`.

## Pasos

1. Armar el texto con el caserío, la fecha en hora de Perú, el mensaje del piso de seguridad y la mañana sugerida.
2. Cerrar el texto remitiendo a la etiqueta del producto y al SENASA, sin dosis ni marcas.
3. Construir el enlace `https://wa.me/?text=` con el texto codificado.
4. Si hay tiempo, generar un audio de unos 60 s con un motor de voz que corra sin internet. Una candidata es Piper con una voz en castellano, cuya calidad nadie escuchó todavía.
5. No hacer versión en quechua sin un hablante de Huaylas que la valide, y nunca con un modelo de lenguaje.

## Criterio de aceptación

- Cada caserío con «Proteja el cultivo» o «Revise el cultivo en los próximos 3 días» tiene `parte_texto` no vacío.
- El botón abre WhatsApp con el texto completo en un teléfono.
- Si hay audio, cada archivo dura unos 60 s y se descarga desde la tarjeta.

```bash
python -c "import json; d=json.load(open('app/frontend/public/data/rancha.json')); print([c['nombre'] for c in d['caserios'] if c['lo_marca']!='ninguno' and not c.get('parte_texto')])"
```

- Imprime una lista vacía.

## Depende de

- T15 y T16.

## Fuentes

- `docs/equipo/05_diseno_opcion_a.md`, secciones «Piso de seguridad» y «Fuera del MVP».

---

<!-- ARCHIVO: docs/equipo/tareas/T22_mejor_manana.md -->

# T22. Línea de la mejor mañana para fumigar (opción C)

- Qué contiene: la ficha de la tarea T22, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Cuando la tarjeta dice «Proteja el cultivo», una línea marca la primera hora buena para aplicar entre las 6 y las 11 a. m.

## Por qué importa

- Convierte el aviso en una acción con hora. Mueve valor al usuario (20 puntos). Sola no se sostiene, por eso va dentro de A.

## Archivos que toca

- `app/backend/rancha_indice.py` (función `ventana_aplicacion`) y su prueba.

## Pasos

1. Buscar, por caserío y día, horas de 6 a 11 a. m. con viento de 15 km/h (4,2 m/s) o menos, humedad bajo 90 % y temperatura sobre 5 °C, todo del modelo.
2. Exigir que no llueva según el GFS en esas horas, con el rótulo «GFS 27 km».
3. Los umbrales son provisionales. La guía de buenas prácticas de papa del SENASA (páginas 15 y 16) pide aplicar hasta las 9 o 10 a. m., con humedad de 40 % o más y viento de 15 km/h o menos.
4. Falta confirmar que esa franja valga para fungicidas y no solo para biocontroladores.
5. Devolver una hora en hora de Perú o `None`, y mostrarla solo con «Proteja el cultivo».
6. Si el modelo cambia menos del 10 % de las mañanas frente al GFS, la línea se presenta como regla del SENASA, sin atribuírsela al modelo.

## Criterio de aceptación

```bash
python app/backend/test_rancha_indice.py
```

- Las pruebas incluyen un día con hora buena, uno con lluvia del GFS que da `None` y uno con viento fuerte que da `None`.
- La tarjeta muestra la línea solo con el mensaje «Proteja el cultivo».

## Depende de

- T13, T15 y T17.

## Fuentes

- `docs/equipo/04_producto_opciones.md`, opción C; en diciembre de 2025 el GFS da franja buena los 31 días en Huaraz (medición del equipo, 6-dic-2026, LISTA_CORTA.md).

---

<!-- ARCHIVO: docs/equipo/tareas/T23_pages_y_refresco.md -->

# T23. Publicar en GitHub Pages y refrescar los datos

- Qué contiene: la ficha de la tarea T23, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- GitHub Pages publica `app/frontend/` con una corrida de menos de 24 h antes del video y antes de la final del 12-dic.

## Por qué importa

- El jurado abre un enlace sin instalar nada. Mueve uso del modelo y funcionamiento (15 puntos) y protege la demo en vivo si falla internet.

## Archivos que toca

- `app/frontend/public/data/rancha.json`, la configuración de Pages y, si hace falta, `.github/workflows/pages.yml` (nombre propuesto).

## Pasos

1. Pedir al integrante dueño del repositorio que active Pages después de volverlo público, porque Pages no funciona en un repositorio privado con la cuenta gratuita (`docs/equipo/10_decisiones.md`).
2. Pages sirve la raíz o `docs/`. Servir `docs/` publicaría la memoria del equipo, así que conviene una acción de GitHub que publique solo `app/frontend/`. No está verificado.
3. Correr `python app/backend/rancha.py` con el GFS vigente en una máquina con los pesos.
4. Hacer commit y push del nuevo `rancha.json`.
5. Repetir antes de grabar el video y la mañana del 12-dic.

## Criterio de aceptación

```bash
curl -s https://<dueño>.github.io/<repositorio>/public/data/rancha.json | python -c "import json,sys; print(json.load(sys.stdin)['meta']['generado_utc'])"
```

- La URL de Pages abre la página sin instalar nada.
- La hora de generación tiene menos de 24 h.

## Depende de

- T01, T16 y T19, y el permiso del dueño del repositorio.

## Fuentes

- `docs/equipo/05_diseno_opcion_a.md`, sección «Arquitectura».

---

<!-- ARCHIVO: docs/equipo/tareas/T24_trabajo_programado.md -->

# T24. Trabajo programado con cada corrida del GFS (opcional)

- Qué contiene: la ficha de la tarea T24, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `rancha.py` corre solo con cada corrida nueva del GFS y publica el JSON sin intervención.

## Por qué importa

- Sin GPU, el producto corre como trabajo programado y no a pedido. Es opcional y solo suma si sobra tiempo.

## Archivos que toca

- Un script o una tarea programada nuevos, fuera del código del índice.

## Pasos

1. El GFS sale 4 veces al día. La corrida de 06 UTC estuvo disponible a las 12:05 UTC, es decir 7:05 a. m. de Perú (medición del equipo, 6-dic-2026, corte.log).
2. Programar la corrida unas 6 h después de cada inicio del GFS, con caché de 1 a 6 h.
3. Leer la hora de la corrida desde `https://api.open-meteo.com/data/ncep_gfs025/static/meta.json` y saltar si no cambió.
4. Respetar los límites del plan gratuito de Open-Meteo, unas 5000 llamadas por hora con unas 221 por descarga completa del GFS (`app/backend/gfs_forecast.py`, líneas 20 a 27).

## Criterio de aceptación

```bash
curl -s https://api.open-meteo.com/data/ncep_gfs025/static/meta.json
```

- Durante un día, `generado_utc` de `rancha.json` avanza cada 6 h, sin errores HTTP 429.

## Depende de

- T16 y una máquina encendida con los pesos.

## Fuentes

- `app/backend/gfs_forecast.py`; `app/backend/generar_pronostico.py`, líneas 36 y 44 a 51.

---

<!-- ARCHIVO: docs/equipo/tareas/T25_validacion_con_usuarios.md -->

# T25. Consultar a técnicos de Áncash

- Qué contiene: la ficha de la tarea T25, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Obtener al menos un comentario de un técnico sobre los umbrales, el mensaje y si el producto le serviría.

## Por qué importa

- Ningún técnico confirma todavía que usaría el producto. Mueve valor al usuario (20 puntos), el más débil hoy.

## Archivos que toca

- Notas para `REPORTE_PRODUCTO.md` y para el guion del video (T11).

## Pasos

1. Llamar a la agencia agraria de Huaraz, a la Dirección Zonal 4 del SENAMHI o al SENASA Áncash.
2. Mostrar la tarjeta de un caserío y el mensaje del piso de seguridad.
3. Preguntar si el mensaje se entiende, si la regla de 30 BU o más es razonable y si lo usarían para repartir visitas.
4. Pedir permiso explícito para citar el comentario con nombre y cargo.
5. Guardar la cita textual y la fecha, sin datos personales que no estén autorizados.

## Criterio de aceptación

- Hay al menos un comentario citable con cargo e institución, con permiso para publicarlo.
- Si nadie responde a tiempo, el REPORTE dice que el usuario no está validado.

## Depende de

- La disponibilidad del técnico. Puede hacerse en paralelo a todo lo demás.

## Fuentes

- `docs/equipo/04_producto_opciones.md`, usuario y riesgos de A.
- Solo el 58 % confía en los avisos y el 42 % no los entiende (Brausmann et al., 2021, según la memoria del equipo; la fuente no está en el repo).

---

<!-- ARCHIVO: docs/equipo/tareas/T26_plan_b_hora_de_vaciado.md -->

# T26. Plan B, Hora de vaciado (solo si el equipo elige B)

- Qué contiene: la ficha de la tarea T26, para la opción B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Solo si el equipo elige B. Un producto dice al residente de obra qué día y hasta qué hora vaciar concreto en su cuadro de 3 km.
- Si el equipo elige A, esta ficha no se toca.

## Por qué importa

- Reemplaza a A entero y cambia todas las tareas de A. Su valor depende de que el modelo le gane al GFS corregido por altura frente a la medición del aeropuerto de Anta.

## Archivos que toca

- `app/backend/vaciado.py` y `app/frontend/` (nombres propuestos). No hay código previo.

## Pasos

1. Bajar el reporte meteorológico del aeropuerto de Anta (METAR, estación SPHZ).
2. Calcular la evaporación de la losa en kg/m² por hora con temperatura, humedad y viento, para el modelo, el GFS corregido por altura y la medición.
3. Comparar las tres fuentes en las tardes (12 a 4 p. m.) desde el 20-nov y decidir si B sigue.
4. Si sigue, marcar riesgo con 0,5 kg/m² por hora o más y fisura muy probable con 1,0 o más, como el manual del SENCICO (jun-2023, pp. 63 y 64) y la propuesta de norma E.060 de 2019 (5.11.3 y 5.14.2). Los conteos de B (48 de 66 horas) usan 0,5 o más (juicio.json).
5. Página con el cuadro de 3 km de la obra, el día y la hora límite para vaciar, y la medición de Anta como testigo.

```bash
curl -s "https://aviationweather.gov/api/data/metar?ids=SPHZ&hours=400&format=raw" | head
```

## Criterio de aceptación

- Una tabla compara, en las mismas horas de tarde, las horas con 0,5 kg/m² por hora o más del modelo, del GFS corregido por altura y de la medición.
- Si el modelo no se acerca más a la medición que el GFS corregido por altura, B se descarta y se anota en `docs/equipo/10_decisiones.md`.

## Depende de

- La decisión del equipo de cambiar a B y T02 para correr el modelo.

## Fuentes

- `docs/equipo/04_producto_opciones.md`, opción B.
- El 4-dic a las 2 p. m. (19 UTC), la medición da 1,12 kg/m² por hora y el GFS 0,09 (medición del equipo, 6-dic-2026, juicio.json).
- La ventaja sale casi toda del viento, la variable más débil del modelo (medición del equipo, 6-dic-2026, LISTA_CORTA.md).

---

<!-- ARCHIVO: docs/equipo/tareas/T27_granizo.md -->

# T27. Granizo

- Qué contiene: la ficha de la tarea T27, sobre el granizo, con pasos y criterio de aceptación.
- Cuándo leerlo: al armar la página, al escribir el guion del video o el `REPORTE_PRODUCTO.md`, o si el jurado pregunta por el granizo.
- Actualizado: 6-dic-2026

## Objetivo

- Dejar claro en la página, el video y el reporte que el producto no pronostica granizo, y usar el testimonio solo como motivación.

## Por qué importa

- El granizo es un daño real en el Callejón y el jurado lo puede preguntar. Un aviso de granizo no usaría el modelo, y en noviembre de 2026 el GFS no separa las tardes con granizo de las demás (`docs/equipo/04_producto_opciones.md`, sección Granizo).
- Cuesta cerca de media hora y no toca el núcleo de A.

## Archivos que toca

- La página de `app/frontend/` (T19), en la tarjeta del caserío o al pie.
- El guion del video y `REPORTE_PRODUCTO.md`, en los límites del producto.

## Pasos

1. Poner en la página una frase fija y visible, que dice «Este producto no pronostica granizo. Para el granizo, siga los avisos del SENAMHI.», con el enlace a la página de avisos del SENAMHI. Comprobar la URL al construir.
2. No agregar ninguna regla de granizo, ni con CAPE, ni con índice de elevación, ni con weather_code, ni un botón después del granizo.
3. En el guion, el testimonio dura de 15 a 20 s y sigue con el dato del pronóstico de papa del SENAMHI, que no descarta granizadas por la temporada (02949SENA-282, p. 1). Termina con una frase como «el granizo no se puede pronosticar con este modelo, la rancha sí».
4. El testimonio va sin nombre, parentesco, caserío exacto, fecha, foto ni voz de la persona, y solo con su permiso.
5. En `REPORTE_PRODUCTO.md`, en los límites, escribir que el modelo no pronostica lluvia ni granizo, que la lluvia que muestra la página es la del GFS de 27 km, rotulada como tal, y que el granizo queda fuera porque el modelo no lo ve.
6. Tener lista la respuesta al jurado. El modelo no ve el granizo, el GFS no separa las tardes con granizo y el SENAMHI ya da el aviso.

## Criterio de aceptación

```bash
grep -rniE "granizo" app/frontend/ | grep -viE "no pronostica granizo"
grep -niE "granizo" REPORTE_PRODUCTO.md
```

- El primer comando no imprime nada, porque la única mención del granizo en la página es la frase fija.
- El segundo imprime al menos una línea con el límite del granizo.
- El guion del video trae el testimonio anónimo y la frase de cierre, y nadie atribuye al modelo un dato de granizo.

