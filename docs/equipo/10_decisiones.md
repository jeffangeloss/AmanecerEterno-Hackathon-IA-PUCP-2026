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
