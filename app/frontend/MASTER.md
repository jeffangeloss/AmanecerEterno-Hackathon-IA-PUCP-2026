# MASTER.md, sistema de diseño de «Rancha al día»

- Qué contiene: el sistema visual de la página estática (`public/index.html`, `app.js`, `estilo.css`): contexto, diales, color, tipografía, espaciado, componentes por su nombre y lo prohibido.
- Cuándo leerlo: antes de tocar cualquier pantalla o componente de `app/frontend/`. Toda pantalla nueva sigue este archivo.
- Actualizado: 8-dic-2026

## 1. Contexto (los cuatro datos)

- Para quién: productores de papa y técnicos de la agencia agraria del Callejón de Huaylas y Pamparomás (Áncash). Usan el celular en el campo, al sol, con una mano, y a veces con poca señal.
- Qué problema resuelve: decir, por caserío y con 7 días de anticipación, cuándo las condiciones favorecen la rancha (tizón tardío) y cuándo conviene proteger el cultivo.
- Qué estilo: sobrio, de herramienta de campo. Alto contraste, letra grande, un solo lenguaje de color para el riesgo. Minimalismo funcional, de espíritu suizo, con un titular editorial asimétrico.
- Tecnología: HTML, CSS y JavaScript puros, sin compilación. Leaflet por CDN. SVG a mano para las gráficas. Rutas relativas (se publica en GitHub Pages bajo `/app/frontend/public/`).

## 2. Diales (ui-ux-pro-max)

| Dial | Valor | Qué significa aquí |
|---|---|---|
| `--variance` | 3 de 10 | Estructura clara y predecible. La única licencia es el encabezado asimétrico. |
| `--motion` | 2 de 10 | Transiciones de 150 a 250 ms en foco, hover y cambio de día. Todo se apaga con `prefers-reduced-motion`. |
| `--density` | 5 de 10 | Una lista de 18 filas legible de un vistazo, sin apretar. Objetivos táctiles de 48 px o más. |

## 3. Cambios al borrador del generador

- El generador propuso Fira Code (monoespaciada) para los títulos y verde `#15803D` como marca. Se cambia: una fuente monoespaciada cansa a quien lee en el campo, y un verde de marca se confunde con el nivel «bajo» del semáforo.
- Se eligió Lexend para títulos (dominio `typography`, par «Corporate Trust», pensado para la lectura) y Atkinson Hyperlegible para el texto (par «Accessibility First»). Son dos familias, no más.
- La marca pasa a azul pizarra, que no compite con los cuatro colores del riesgo.

## 4. Color (tokens)

Todos los colores del texto cumplen 4,5:1 o más sobre su fondo; el texto grande y los íconos, 3:1 o más.

| Token | Valor | Uso |
|---|---|---|
| `--papel` | `#F6F2E9` | Fondo de la página |
| `--superficie` | `#FFFFFF` | Tarjetas, filas |
| `--tinta` | `#17201B` | Texto principal (contraste 15:1 sobre papel) |
| `--tinta-suave` | `#47504A` | Texto secundario (7,5:1) |
| `--borde` | `#CFC8B8` | Divisores finos |
| `--marca` | `#1F3A5F` | Encabezado, enlaces, foco, mapa |
| `--sobre-marca` | `#FFFFFF` | Texto sobre la marca |
| `--proteja` | `#B42318` | Nivel 1, texto blanco encima |
| `--revise` | `#B54708` | Nivel 2, texto blanco encima |
| `--atento` | `#F2C230` | Nivel 3, texto `--tinta` encima |
| `--bajo` | `#1B6B3A` | Nivel 4, texto blanco encima |
| `--whatsapp` | `#0B6B3A` | Botón «Compartir por WhatsApp» (blanco encima, 6,6:1) |
| `--serie-modelo` | `#1F3A5F` | Barras del modelo |
| `--serie-gfs` | `#8A8F98` | Barras del GFS tal cual |
| `--serie-altura` | `#B54708` | Barras del GFS corregido por altura |

- El riesgo nunca se dice solo con color. Cada nivel lleva color, forma de ícono y texto: proteja = octógono con signo de exclamación; revise = triángulo; atento = rombo; bajo = círculo con visto bueno.
- Las tres series de barras se distinguen además por relleno (liso, rayado, punteado), por su rótulo directo y por el número encima.
- El mapa usa una sola rampa de azul pizarra, de 0 a 7 BU por día, con la leyenda numérica. No usa los colores del semáforo.

## 5. Tipografía

- Títulos: Lexend 600 y 700. Texto: Atkinson Hyperlegible 400 y 700. Respaldo: `system-ui, sans-serif`. Carga con `display=swap` y la página se lee igual sin la red de fuentes.
- Texto base 18 px en móvil y 18 px en escritorio, interlineado 1,5. Nada de cuerpo bajo 16 px. Las etiquetas de ejes de las gráficas llegan a 13 px.
- Escala: 13, 16, 18, 22, 28, 40 px. Números con `font-variant-numeric: tabular-nums`.

## 6. Espaciado, forma y sombra

- Escala de 4 px: 4, 8, 12, 16, 24, 32, 48, 64. Aire entre grupos, menos aire dentro de ellos.
- Radios: 6 px en chips y botones, 12 px en tarjetas. Bordes de 1 px `--borde`; el foco usa doble anillo.
- Sombras amplias y tenues, solo en el mapa, la tarjeta de detalle y el toast.
- Divisiones por contraste de fondo (encabezado de sección con fondo propio, filas alternadas), no por una línea en cada celda.

## 7. Componentes y layouts por su nombre

| Pieza | Nombre | Dónde |
|---|---|---|
| Portada | Encabezado editorial asimétrico: titular grande a la izquierda, ficha de la corrida a la derecha. No es un hero centrado ni lleva foto. | Arriba |
| Barra de enlaces | Sticky navbar con cuatro anclas (Semáforo, Caserío, Mapa, Límites) y salto al contenido. | Bajo el encabezado |
| Avisos fijos | Banner de aviso (rol `note`) para la frase de límites y otro, ámbar, para «datos de ejemplo». | Bajo la barra |
| Resumen | Barra segmentada proporcional con el conteo por nivel. | Sobre el semáforo |
| Semáforo | Lista de datos ordenada por riesgo: una fila-botón por caserío con etiqueta de nivel (ícono + texto), mensaje, mañana sugerida y barras pareadas de BU modelo frente a GFS. | Columna izquierda |
| Disposición de escritorio | Split screen de 5 y 7 columnas: semáforo fijo a la izquierda, detalle y mapa a la derecha. En móvil, una sola columna. | Desde 1024 px |
| Detalle | Tarjeta de detalle con regla del nivel, barras agrupadas de 7 días, gráfica de horas de humedad y temperatura, barras de lluvia y parte para WhatsApp. | Columna derecha |
| Selector de día | Control segmentado (grupo de botones con `aria-pressed`), hoy a +6. | Sobre el mapa |
| Interruptor del mapa | Botón de dos estados «Ver con GFS de 27 km». | Sobre el mapa |
| Mapa | Leaflet con teselas de OpenStreetMap y una capa de lienzo (canvas) de 70 × 35 cuadros de 3 km, marcadores de los 18 caseríos y lectura del cuadro tocado. | Sección Mapa |
| Toast | Aviso breve que confirma «Parte copiado» y se va solo en 3 s. | Abajo |
| Skeleton loader | Cajas grises que parpadean mientras carga el JSON. | Semáforo y detalle |
| Pie | Pie de página con modelo, fuentes, equipo y agradecimiento. | Al final |

## 8. Interacción y accesibilidad

- Todo se opera con teclado. Foco visible: anillo doble de 3 px (`--marca` y blanco). Objetivos de 48 px o más.
- Cada fila del semáforo es un `button` con `aria-pressed`; el mapa tiene una alternativa en texto (la misma lista) y sus marcadores llevan `title`.
- El estado de carga y los avisos usan `role="status"` o `aria-live="polite"`.
- Todas las horas van en hora de Perú. Ninguna aparece en UTC.
- Gráficas SVG con `role="img"`, título y descripción, y una tabla de los mismos números en un `details`.

## 9. Prohibido en esta página

- Hero centrado con foto de stock, titular «Bienvenidos a…», tres tarjetas iguales en fila, emojis como íconos, degradados morados o rosados, la tipografía por defecto del navegador como identidad.
- Riesgo expresado solo con color.
- Dosis, marcas comerciales y la palabra «no fumigue». La acción remite a la etiqueta del producto y al SENASA.
- Mostrar la lluvia sin su rótulo «lluvia del GFS de 27 km, el modelo no la reduce».
- Presentar el índice como pronóstico de brotes. Es un índice de condiciones favorables, medido contra el WRF y no contra la realidad.
- Cualquier regla, botón o gráfica de otros fenómenos del tiempo. Frase fija de límites (única mención del tema en `app/frontend/`): «Este producto no pronostica granizo. Para el granizo, siga los avisos del SENAMHI.»

## 10. Pendientes del diseño

- Fotos propias del proyecto: ninguna. No se rellena con imágenes de stock.
- Audio del parte y panel «¿Por qué el modelo?» (T20, T21): fuera de esta entrega.
- Formulario «¿Cuándo protegió por última vez?»: fuera de esta entrega.
