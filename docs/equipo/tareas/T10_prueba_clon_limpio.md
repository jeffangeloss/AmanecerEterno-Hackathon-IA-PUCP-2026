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
