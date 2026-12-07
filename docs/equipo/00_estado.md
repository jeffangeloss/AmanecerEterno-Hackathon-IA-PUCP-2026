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
