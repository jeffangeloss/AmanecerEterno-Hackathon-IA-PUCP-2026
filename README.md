# Rancha al día · AmanecerEterno

Aviso diario de rancha (tizón tardío de la papa, *Phytophthora infestans*) para 18 localidades de Áncash, calculado con mapas de humedad y temperatura de 3 km que produce el modelo de downscaling del equipo a partir del pronóstico GFS de 27 km.

Hackathon IA PUCP 2026 · DSC PUCP × Grupo de Inteligencia Artificial PUCP.

| | |
|---|---|
| Producto en línea | https://jeffangeloss.github.io/AmanecerEterno-Hackathon-IA-PUCP-2026/ |
| Video pitch | [ENLACE DEL VIDEO] |
| Reporte del producto | [REPORTE_PRODUCTO.md](REPORTE_PRODUCTO.md) |
| Notebook reproducible | [train/submission_notebook.ipynb](train/submission_notebook.ipynb) |
| Pesos del modelo | [Release `pesos-v1`](https://github.com/jeffangeloss/AmanecerEterno-Hackathon-IA-PUCP-2026/releases/tag/pesos-v1) |
| Envío de Kaggle que usa el producto | `sub_i00`, puntaje público 0,51381 |

## Qué hace y para quién

La rancha avanza cuando se juntan varias horas de humedad alta con temperaturas templadas. El producto sirve al productor de papa sobre los 3000 m y al técnico de la agencia agraria o del SENASA que reparte sus visitas. Ambos cuentan hoy con pronósticos de cuadros de 27 km como el GFS, que ubica a pueblos como Huaraz, Cátac o Marcará de 495 a 1090 m más arriba de su altura real (medición del equipo, 5-dic-2026).

Cada vez que el lote se ejecuta, Rancha al día toma la última corrida del GFS y publica, para cada localidad y cada día del índice (el día en curso y los 6 siguientes), un nivel de riesgo con una frase de acción. Cuando toca proteger, la página también da el día en que se cruzaría el umbral y una mañana sugerida para aplicar. Hoy el equipo ejecuta el lote a mano; programarlo con cada corrida del GFS es un próximo paso.

| Nivel | Cuándo sale |
|---|---|
| Proteja | El modelo acumula 30 unidades de tizón (BU) o más en los días del pronóstico |
| Revise | Solo el GFS tal cual llega a 30 BU; el modelo no lo confirma |
| Atento | El modelo acumula de 20 a 29 BU |
| Bajo | Menos de 20 BU |

Las unidades de tizón salen del índice del Centro Internacional de la Papa para variedades susceptibles, con la tabla de Fry et al. (1983) en la versión de UC IPM, 85 % de humedad relativa y un mínimo de 5 días entre aplicaciones, el de UC IPM (el código del CIP usa 7). La cuenta empieza el primer día del pronóstico, supone que el cultivo se protegió el día anterior y vuelve a cero tras cada aplicación recomendada. El nivel «Revise» funciona como piso de seguridad, porque el modelo nunca apaga un aviso que el GFS sí da.

Las localidades son Huaraz, Olleros, Collahuasi, Recuay, Cátac, Ticapampa, Chavín, Marcará, Yungay, Vicos, Huayllabamba y los caseríos de Pamparomás (Pisha, Huáscar, Nununga, Antaracá, Ocshapampa, Huarac Hurán y Carachuco).

## Por qué el modelo cambia el aviso

En las ocho localidades con verdad del WRF, fuera del entrenamiento (16 a 30 de junio de 2024), el GFS tal cual se equivoca en 5,48 °C de temperatura y en 18,0 puntos de humedad; el modelo baja esos errores a 0,86 °C y 9,2 puntos. En temperatura, el error del modelo es seis veces menor (medición del equipo, 5-dic-2026). El GFS tal cual sale además 11,9 puntos más húmedo y 4,7 °C más frío que el WRF en esas localidades, y ese sesgo entra directo al conteo de horas húmedas del índice.

## Cómo correrlo en local

Probado con Python 3.14. No necesita GPU ni claves de API, porque el GFS se pide al plan gratuito de Open-Meteo.

```bash
git clone https://github.com/jeffangeloss/AmanecerEterno-Hackathon-IA-PUCP-2026.git
cd AmanecerEterno-Hackathon-IA-PUCP-2026
python -m venv .venv && source .venv/bin/activate   # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
python models/descargar_pesos.py        # baja el Release (605 MB) y verifica los 39 archivos con MD5
python app/backend/rancha.py            # GFS de hoy -> modelo -> índice -> app/frontend/public/data/rancha.json
python -m http.server -d app/frontend/public 8000
```

La página queda en http://localhost:8000. La corrida completa de 7 días tarda unos 220 s solo con CPU (8-dic-2026) y unos 15 s con una GPU de 10 GB, 9 s si el GFS ya está en caché (6 y 8-dic-2026); el paso del modelo usa 2,1 GB de memoria (medición del equipo). El script guarda el GFS en caché por una hora, así que una segunda corrida no vuelve a descargarlo.

`rancha.py` acepta `--device cpu|cuda`, `--dias N`, `--salida RUTA` y `--entrada gfs.npz --ahora YYYYMMDDHH`, esta última para correr con un GFS ya descargado.

## El modelo

El producto usa el mismo modelo del envío final `sub_i00` de Kaggle, cargado desde `models/final` con `amanecer.final.Pronosticador`.

| Pieza | Qué hace |
|---|---|
| 20 U-Net | Reciben las horas t−2 a t del GFS y dibujan el mapa de 3 km |
| 10 U-Net con atajo | Parten del GFS interpolado y aprenden solo la corrección |
| MOS global y local | Regresiones ridge sobre el GFS de t−6 a t+6 |
| Mezcla | Promedio con pesos por variable y recorte al rango del entrenamiento |
| Especialista de las 00 UTC | Ridge propio para la hora en que el WRF vuelve a arrancar |
| Ajuste por hora I00 | Corrige la temperatura a las 12, 15, 18 y 21 UTC y recalcula la humedad |

| Medida | Valor |
|---|---|
| Puntaje público de `sub_i00` | 0,51381 |
| Validación local (16 a 30 de junio de 2024, métrica oficial) | 0,50550 |
| Segundo envío final | `sub_s19t45_00utc_T12`, 0,51291 |

El notebook `train/submission_notebook.ipynb` reconstruye los dos envíos finales con la data oficial de Kaggle. Por defecto corre el modo completo, que reentrena desde cero y tarda horas en una RTX 3080. Con `AMANECER_MODO=pesos` carga los pesos del Release y termina en minutos:

```bash
AMANECER_MODO=pesos jupyter nbconvert --to notebook --execute train/submission_notebook.ipynb --ExecutePreprocessor.timeout=-1
```

## Pesos

Los pesos ocupan 652 MB en 39 archivos, más que el límite de GitHub, así que viajan en el Release [`pesos-v1`](https://github.com/jeffangeloss/AmanecerEterno-Hackathon-IA-PUCP-2026/releases/tag/pesos-v1) como `models_final.zip`. El zip trae las 30 U-Net, los coeficientes del MOS, la normalización y los estáticos del relieve, que el organizador permitió publicar junto a los pesos. `python models/descargar_pesos.py --verificar` comprueba los archivos sin red.

## Estructura

Los archivos principales, sin listar todos:

```text
├── README.md
├── REPORTE_PRODUCTO.md
├── requirements.txt
├── amanecer/                 ← código del modelo (final.py carga y combina las piezas)
├── train/
│   └── submission_notebook.ipynb
├── models/
│   ├── descargar_pesos.py
│   └── final/                ← manifest.json y config.json; los pesos llegan con el script
└── app/
    ├── backend/
    │   ├── rancha.py         ← lote del producto
    │   ├── rancha_indice.py  ← índice del CIP, piso de seguridad y niveles
    │   ├── caserios.json
    │   └── gfs_forecast.py   ← descarga del GFS de Open-Meteo
    └── frontend/public/      ← página estática (mapa y tarjetas por localidad)
```

## Reglas de datos

El modelo se entrena y genera el envío de Kaggle solo con la data oficial de la competencia. El GFS de Open-Meteo se usa solo en el producto. Ninguna clave de API va en el código.

## Integrantes

- Melissa Ruíz Delgado
- Jefferson Angelo Sánchez Palacios
- Samantha Rodríguez Meléndez
- Martín Tejada

## Agradecimientos

Al IA LAB de la Universidad de Lima, donde se entrenaron y midieron los modelos.

## Referencias

Carhuancho, C., Villanueva, E., Yarlequé, C., Principe, R. E., & Castromonte, M. (2025). Generating high-resolution climate data in the Andes using artificial intelligence: A lightweight alternative to the WRF model. *Artificial Intelligence in Geosciences, 6*, 100143. https://doi.org/10.1016/j.aiig.2025.100143

Fry, W. E., Apple, A. E., & Bruhn, J. A. (1983). Evaluation of potato late blight forecasts modified to incorporate host resistance and fungicide weathering. *Phytopathology, 73*(7), 1054–1059.
