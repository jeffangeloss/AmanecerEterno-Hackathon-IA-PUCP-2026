# 05. Diseño de la opción A, Rancha al día con piso de seguridad

- Qué contiene: arquitectura, flujo de datos, los 17 caseríos, el índice cip_85, el piso de seguridad, el formato de salida, la suavización de las 7 p. m. y lo que queda fuera del MVP.
- Cuándo leerlo: antes de escribir `app/backend/rancha.py`, `app/backend/rancha_indice.py` o la página de `app/frontend/`.
- Actualizado: 6-dic-2026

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
| Solo el GFS | «Revise el cultivo en los próximos 3 días» (nunca «no fumigue») |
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
