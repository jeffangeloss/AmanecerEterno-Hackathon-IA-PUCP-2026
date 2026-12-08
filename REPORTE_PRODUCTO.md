# Reporte del producto · AmanecerEterno

**Integrantes:** Melissa Ruíz Delgado, Jefferson Angelo Sánchez Palacios, Samantha Rodríguez Meléndez, Martín Tejada
**Producto:** Rancha al día. Página publicada en https://jeffangeloss.github.io/AmanecerEterno-Hackathon-IA-PUCP-2026/ con la última corrida; el lote que la actualiza se ejecuta en local (ver [README](README.md)).
**Video pitch:** [ENLACE DEL VIDEO]
**Envío de Kaggle que usa el producto:** `sub_i00` (puntaje público 0,51381), uno de los dos envíos finales marcados.

---

## 1. ¿Qué modelo o arquitectura usaron?

El modelo es un ensamble que combina redes neuronales con estadística clásica de pronóstico. Treinta U-Net reciben las horas t−2 a t del GFS (17 × 13 × 4) y dibujan el mapa de 70 × 35 × 4. Veinte de ellas predicen el campo completo, algunas con el relieve como entrada, y diez parten del GFS interpolado a 3 km y aprenden solo la corrección. Dos regresiones ridge (MOS, Model Output Statistics) corrigen el GFS con las horas t−6 a t+6, una global sobre 384 componentes principales y otra por cuadro de 3 km. Un promedio con pesos por variable mezcla las cuatro salidas, un ridge propio reemplaza la mezcla a las 00 UTC, cuando el WRF vuelve a arrancar desde el GFS, y un ajuste por hora (I00) corrige la temperatura a las 12, 15, 18 y 21 UTC y recalcula la humedad con humedad específica constante.

Las U-Net se entrenan con error cuadrático medio ponderado por variable y por antigüedad de la hora (escala de 45 días). La validación aparta las horas desde el 16 de junio de 2024, con corte por fecha y nunca al azar.

| | |
|---|---|
| Arquitectura | 30 U-Net + MOS ridge global y local + especialista de las 00 UTC + ajuste por hora I00 |
| Parámetros / tamaño de los pesos | 652 MB en 39 archivos (zip de 605 MB en el Release `pesos-v1`); número de parámetros no medido |
| Score en el leaderboard público | 0,51381 (`sub_i00`); el segundo final, `sub_s19t45_00utc_T12`, da 0,51291 |
| Score en tu validación local | 0,50550 con la métrica oficial, 16 a 30 de junio de 2024 |
| Tiempo de inferencia (24 horas de pronóstico) y hardware | Medido con 48 horas, 1,06 s en una GPU de 10 GB y 44 s en una CPU de 20 hilos; 7 días toman 3 s y 151 s |

## 2. ¿Para quién es y qué problema le resuelve?

El usuario es el productor de papa sobre los 3000 m en Áncash y el técnico de la agencia agraria o del SENASA que reparte sus visitas. La decisión es cuándo aplicar fungicida contra la rancha (*Phytophthora infestans*), que avanza con varias horas de humedad alta y temperaturas templadas. Hoy esa decisión se apoya en pronósticos de cuadros de 27 km como el GFS, que ubica a pueblos como Huaraz, Cátac o Marcará de 495 a 1090 m más arriba de su altura real. En esas localidades el GFS tal cual sale 4,7 °C más frío y 11,9 puntos de humedad más húmedo que el WRF.

Con Rancha al día, el usuario ve para su localidad, en el día en curso y los 6 siguientes, si toca proteger, revisar, estar atento o esperar. Cuando toca proteger, ve además el día en que se cruzaría el umbral y una mañana sugerida para aplicar.

## 3. ¿Cuál es la propuesta de valor del producto?

Un aviso de rancha por localidad que usa la humedad y la temperatura de 3 km en lugar de las de 27 km, con un error de temperatura seis veces menor que el GFS tal cual (0,86 °C frente a 5,48 °C, y 9,2 frente a 18,0 puntos de humedad, en ocho localidades fuera del entrenamiento). El aviso nunca es más laxo que el del GFS, corre sin GPU en menos de 4 minutos y no requiere claves ni pagos.

## 4. ¿Por qué tu producto es diferente a algo usual?

Las ideas de ejemplo del reto son alertas de helada para agricultores, viento y frío para andinistas y reportes de riesgo por distrito. Rancha al día lleva el mismo modelo a otra decisión, la de proteger la papa contra la rancha. Una app de clima entrega números de humedad y temperatura; Rancha al día entrega una acción. Convierte las horas húmedas en unidades de tizón con el índice del Centro Internacional de la Papa para variedades susceptibles (tabla de Fry et al., 1983, en la versión de UC IPM, con 85 % de humedad, 30 unidades y 5 días entre aplicaciones, el mínimo de UC IPM; el código del CIP usa 7). La cuenta de cada localidad empieza el primer día del pronóstico, supone que el cultivo se protegió el día anterior y vuelve a cero tras cada aplicación recomendada.

El producto tiene además un piso de seguridad. Si el GFS tal cual llega al umbral y el modelo no, el nivel es «Revise» y no «Bajo», así que el modelo puede subir o precisar un aviso pero nunca apagarlo. La mañana sugerida para aplicar es la primera de 6 a 10 a. m. sin lluvia del GFS de 1 mm o más y con viento del modelo menor de 4 m/s, y el parte de texto se comparte por WhatsApp con un botón.

## 5. ¿Cómo usa el producto la salida de tu modelo?

1. `app/backend/rancha.py` baja de Open-Meteo el GFS de los próximos 7 días, con 6 horas de contexto a cada lado, y lo guarda en caché por una hora.
2. Corre `amanecer.final.Pronosticador` desde `models/final`, con los mismos pesos y la misma receta de `sub_i00`, y obtiene RH, T, U y V cada hora en la malla de 3 km.
3. Suaviza la hora de las 7 p. m. (00 UTC), donde el WRF y el modelo dan un salto de temperatura por el reinicio diario.
4. Calcula el índice del CIP por cuadro de 3 km y por localidad, con la salida del modelo y con el GFS tal cual, y aplica el piso de seguridad y los niveles.
5. Elige la mañana sugerida con el viento del modelo y la lluvia del GFS, que el modelo no predice y la página rotula como «lluvia del GFS de 27 km».
6. Escribe `app/frontend/public/data/rancha.json`, que la página estática dibuja como mapa, tarjetas por localidad y parte de texto.

Sin el modelo, el producto solo tendría el GFS de 27 km y los niveles «Proteja» y «Atento» no existirían. La humedad y la temperatura de 3 km son la entrada del índice.

## 6. Limitaciones y próximos pasos

- El modelo se entrena con febrero a junio de 2024 y no conoce diciembre, así que la página pone las unidades del GFS tal cual junto a las del modelo en cada caserío y deja ver el mapa del GFS con un botón.
- El modelo imita al WRF y no a la realidad, y cuenta menos horas con humedad de 85 % o más que el WRF, un 20 % menos en lluvias y un 41 % menos en junio. Por eso existe el piso de seguridad.
- El umbral de 20 unidades para «Atento» es una decisión del equipo, y ningún técnico agrario valida todavía los niveles.
- La lluvia sale del GFS de 27 km, y el viento es la variable más débil del modelo.
- El GFS en vivo de Open-Meteo no es idéntico al de la competencia, sobre todo a plazos largos.

Para crecer, el mismo lote sirve a cualquier caserío papero dentro de la malla de 3 km con solo sumar sus coordenadas y su altitud, como se hizo con Collahuasi, y el parte puede llegar a la agencia agraria, al SENASA y a las cooperativas de productores. Los próximos pasos son validar los niveles con la agencia agraria y el SENASA, programar el lote para que corra solo con cada corrida del GFS, enviar el parte por WhatsApp o SMS y en audio en quechua, y registrar las aplicaciones reales para reiniciar la cuenta de cada localidad.

## Referencias

Fry, W. E., Apple, A. E., & Bruhn, J. A. (1983). Evaluation of potato late blight forecasts modified to incorporate host resistance and fungicide weathering. *Phytopathology, 73*(7), 1054–1059.
