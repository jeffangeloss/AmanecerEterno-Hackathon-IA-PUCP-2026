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
