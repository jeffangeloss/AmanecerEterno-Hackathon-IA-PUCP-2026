# app/backend · Rancha al día

- Qué contiene: cómo correr el cálculo por lotes de «Rancha al día», qué entra y qué sale, requisitos y tiempos.
- Cuándo leerlo: antes de correr `rancha.py`, de programarlo o de cambiar el formato de `rancha.json`.
- Actualizado: 8-dic-2026

## Comando

```bash
python app/backend/rancha.py --device auto
```

- Se corre desde la raíz del repo. Baja el GFS actual de Open-Meteo, corre `models/final` (el envío `sub_i00`: envío 6 con el ajuste por hora I00, los valores por defecto de `Pronosticador.predecir`) y escribe `app/frontend/public/data/rancha.json`.
- Opciones: `--device auto|cpu|cuda`, `--dias 7`, `--salida RUTA`, `--models models/final`, `--sin-lluvia` (no pide la lluvia), `--entrada gfs.npz --ahora YYYYMMDDHH` (usa un GFS ya bajado, sin descarga ni lluvia).
- La salida imprime, por caserío, el nivel, quién lo marca, las BU de cada fuente y la mañana sugerida.

## Requisitos

- Python con `numpy`, `pandas` y `torch` (`requirements.txt` de la raíz). `requests` es opcional: `gfs_forecast.py` usa `urllib` si falta.
- `models/final` completo (652 MB, pesos fuera de GitHub) y salida a internet hacia `api.open-meteo.com`. No necesita `data/` de la competencia.
- El GFS descargado queda en `app/backend/gfs_cache_rancha.npz` (ignorado por git) y se reutiliza durante 1 hora, pero solo si cubre el pedido: los días completos que se piden y las 6 horas de contexto a cada lado (hasta s0 + 24·días + 5 h). Si no cubre, se vuelve a bajar. `generar_pronostico.py` hace lo mismo con `horas` + 6 de futuro. Open-Meteo gratis limita las llamadas: no correr más de unas pocas veces por hora.

## Tiempos

- Con GPU (RTX 3080), la corrida completa tarda unos 15 s (9 s si el GFS ya está en caché): 6 s de descarga y el resto en cargar el modelo, predecir 168 horas y escribir el JSON. El modelo mismo tarda unos 3 s (medición del equipo, 6-dic-2026, bench.log).
- Solo con CPU, unos 150 s y 2,1 GB de memoria (medición del equipo, 6-dic-2026, bench_cpu.log). Con la CPU del IA LAB, la corrida completa del 8-dic-2026 tardó 218 s (217 s hasta terminar el modelo) y dio los mismos niveles y BU que la GPU.
- Sin GPU conviene correrlo como trabajo programado con cada corrida del GFS (cuatro al día), no a pedido.

## Ventana de 7 días

- Los días son los del índice cip_85, de 13:00 a 12:59 hora de Perú (18 a 17:59 UTC). Empiezan en el último inicio de día que no pasa de «ahora» y siguen 7 días, 168 horas. La fecha de cada día es la de su inicio, así que el primer día puede estar casi todo en el pasado (las horas pasadas vienen del mismo GFS de Open-Meteo).
- Se piden 6 horas de contexto a cada lado, porque el modelo usa de t-6 a t+6. Si faltan horas, el modelo avisa (`UserWarning`); `rancha.py` copia el aviso a `meta.avisos` y, si el GFS no trae un día completo, calcula con los días que hay y lo dice en `meta.avisos`.
- La hora de las 7 p. m. (00 UTC) se suaviza solo en el modelo: se reemplaza por el promedio de las 6 p. m. y las 8 p. m., porque el WRF se reinicia a esa hora y el modelo imita ese salto (diseño, sección «Suavización de la caída de las 7 p. m.»).

## Cómo se decide cada caserío

- Índice cip_85 (CIP), variedad susceptible: unidades de tizón (BU) por día con la tabla de Fry (1983), horas con humedad de 85 % o más, 30 BU o más, 5 días entre aplicaciones. El acumulado se reinicia al aplicar. Si el GFS trae menos de 5 días, no cabe la regla de los días entre aplicaciones: el primer día en que el acumulado llega a 30 BU cuenta como cruce (el piso y los niveles siguen igual) y `meta.avisos` lo dice. Con la tabla de Fry un día da 7 BU como máximo, así que con 4 días (28 BU) no se llega a 30.
- Se calcula con tres fuentes por caserío: el modelo, el GFS tal cual y el GFS corregido por altura (T baja 6,5 K por km de dz y humedad específica constante). El mapa de 70 × 35 usa el modelo y el GFS tal cual.
- Cada caserío usa el cuadro de 3 km más parecido en altura dentro de 3 × 3 (`caserios.json`, con `fila`, `col` y `dz_m`).

| Nivel | Regla | Mensaje |
|---|---|---|
| `proteja` | el modelo llega a 30 BU, con o sin el GFS | Proteja el cultivo, con la mañana sugerida |
| `revise` | solo el GFS tal cual llega a 30 BU | Revise el cultivo en los próximos 3 días |
| `atento` | el modelo suma de 20 a 29 BU (umbral 20 propio del equipo) | Esté atento al cultivo |
| `bajo` | el modelo suma menos de 20 BU | Riesgo bajo por ahora |

- El modelo nunca apaga un aviso del GFS. `lo_marca` dice quién lo marca: `modelo_y_gfs`, `solo_modelo`, `solo_gfs` o `ninguno`.
- `manana_sugerida`: la primera mañana (6 a 10 a. m. de Perú) sin lluvia del GFS de 1 mm o más en las horas 7, 8, 9 y 10 (la lluvia de Open-Meteo es la suma de la hora anterior) y con viento del modelo menor de 4 m/s en las horas 6, 7, 8 y 9, desde ahora y hasta el día en que se cruza el umbral. Si no hay, la mañana de ese día (`manana_motivo` vale `dia_del_cruce`). La lluvia es «lluvia del GFS de 27 km, el modelo no la reduce»; si no se pudo bajar, queda `null` y la mañana se elige solo con el viento (queda dicho en `meta.avisos`).
- `parte_texto`: castellano llano; en «atento» y «bajo», si el GFS tal cual suma 20 BU o más, nombra las dos cifras («El modelo suma 19 BU, bajo las 30; el GFS de 27 km suma 28»); sin dosis ni marcas; remite a la etiqueta del producto y al SENASA.

## Archivos

| Archivo | Qué es |
|---|---|
| `rancha.py` | El comando. Descarga, modelo, índice, piso y JSON |
| `rancha_indice.py` | Tabla de Fry, `aplicaciones`, `clasificar`, `suavizar`, malla, GFS por altura, mañana sugerida y texto. Solo numpy y pandas |
| `test_rancha_indice.py` | Pruebas: tabla de Fry, regla de 30 BU o más, reinicio, piso (también con menos de 5 días), mañana sugerida, texto, caché del GFS, forma del JSON |
| `caserios.json` | Los 18 caseríos con `fila`, `col` y `dz_m`. Sin el DEM |
| `precalcular_caserios.py` | Genera `caserios.json`; necesita `data/static.npz` de la competencia (una sola vez) |
| `formato/rancha_ejemplo.json` | Ejemplo pequeño con el esquema exacto de `rancha.json` |
| `gfs_forecast.py` | Descarga del GFS de Open-Meteo |
| `generar_pronostico.py` | Pronóstico de 48 h para la helada (usa también el ajuste I00) |

## Pruebas

```bash
python3 -I -m unittest discover -s app/backend -p "test_*.py"
```

- Solo hace falta `numpy` y `pandas`. Termina con `OK`.

## Formato de `rancha.json`

- El esquema está en `formato/rancha_ejemplo.json` y en `docs/equipo/05_diseno_opcion_a.md` (sección «Formato de salida»). Los mapas van en enteros (BU por día, fila 0 al sur) y el archivo pesa unos 0,4 MB.
- No lleva el DEM de la competencia. De él solo sale `dz_m` por caserío.

## Límites conocidos

- El GFS corregido por altura solo existe por caserío, porque su dz sale del DEM.
- El modelo imita al WRF, no a la realidad. Los umbrales de los niveles `atento` y `bajo` son del equipo y no están calibrados con brotes observados.
- Varios caseríos comparten cuadro de 3 km (misma `fila` y `col`) y dan cifras idénticas: Pisha, Antaracá y Huarac Hurán; Nununga y Ocshapampa; Olleros y Collahuasi. La página lo dice en cada uno.
- La lluvia del GFS es de 27 km: el modelo no la reduce.
