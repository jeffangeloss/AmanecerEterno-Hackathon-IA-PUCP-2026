# app/frontend/

Página estática de «Rancha al día»: riesgo de rancha (tizón tardío) de la papa por caserío, para productores y técnicos del Callejón de Huaylas y Pamparomás (Áncash). Sin compilación: HTML, CSS y JavaScript puros. Leaflet y las fuentes llegan por CDN, así que se necesita internet para el mapa base y la tipografía.

- Qué contiene: cómo abrirla en local, qué archivos lee y qué trae cada archivo.
- Cuándo leerlo: antes de abrir, publicar o cambiar la página.
- Sistema visual: `MASTER.md` (colores, tipografía, componentes por su nombre).

## Abrirla en local

```bash
cd app/frontend/public && python3 -m http.server 8000
```

Abra `http://localhost:8000`. No abra `index.html` con doble clic: el navegador bloquea la lectura de los JSON desde `file://`.

Para forzar los datos de ejemplo, abra `http://localhost:8000/?datos=demo`.

## Qué lee

| Archivo | Quién lo escribe | Qué pasa si falta |
|---|---|---|
| `public/data/rancha.json` | `python app/backend/rancha.py` (formato en `app/backend/formato/rancha_ejemplo.json`) | La página carga `rancha_demo.json` y muestra el aviso «Datos de ejemplo» |
| `public/data/rancha_demo.json` | A mano, con cifras inventadas (17 caseríos, 7 días, malla de 70 × 35) | Sin ninguno de los dos, la página muestra un mensaje de error con «Reintentar» |

- Todas las rutas son relativas, así que funciona bajo `/app/frontend/public/` en GitHub Pages.
- Si `meta.generado_utc` cae dentro del día 0 (13:00 a 12:59 de Perú), la página lo rotula «en curso» en el selector de días y en el mapa, y el encabezado dice «para el día en curso y los 6 siguientes».
- El número de caseríos del encabezado sale de los datos. Los caseríos con la misma `fila` y `col` llevan la línea «Mismo cuadro de 3 km que X e Y» en la tarjeta y en el detalle.
- Todas las horas salen en hora de Perú. El día del índice va de la 1:00 p. m. a las 12:59 p. m. del día siguiente.
- Si `rancha.json` no trae `nivel`, la página lo deduce de `lo_marca` y de las BU acumuladas (umbral de «Atento» en `meta.umbral_atento_bu`, 20 por defecto).

## Archivos

- `public/index.html`: estructura, íconos y patrones SVG compartidos.
- `public/estilo.css`: los tokens y componentes de `MASTER.md`.
- `public/app.js`: carga de datos, semáforo, detalle, gráficas SVG, mapa Leaflet con el lienzo de 70 × 35 cuadros y el parte para WhatsApp.
- `MASTER.md`: sistema de diseño.
- `public/data/alertas.json`, `pronostico.json`, `nodo/`: salidas del backend de helada, que esta página no usa.

## Qué no hace

- No da dosis ni marcas, y el modelo nunca apaga un aviso del GFS. Las frases fijas están en la página y en `MASTER.md`.
- Sin audio del parte, sin panel «¿Por qué el modelo?» y sin el formulario «¿Cuándo protegió por última vez?» (T20, T21 y parte de T19).
