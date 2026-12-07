# T22. Línea de la mejor mañana para fumigar (opción C)

- Qué contiene: la ficha de la tarea T22, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Cuando la tarjeta dice «Proteja el cultivo», una línea marca la primera hora buena para aplicar entre las 6 y las 11 a. m.

## Por qué importa

- Convierte el aviso en una acción con hora. Mueve valor al usuario (20 puntos). Sola no se sostiene, por eso va dentro de A.

## Archivos que toca

- `app/backend/rancha_indice.py` (función `ventana_aplicacion`) y su prueba.

## Pasos

1. Buscar, por caserío y día, horas de 6 a 11 a. m. con viento de 15 km/h (4,2 m/s) o menos, humedad bajo 90 % y temperatura sobre 5 °C, todo del modelo.
2. Exigir que no llueva según el GFS en esas horas, con el rótulo «GFS 27 km».
3. Los umbrales son provisionales. La guía de buenas prácticas de papa del SENASA (páginas 15 y 16) pide aplicar hasta las 9 o 10 a. m., con humedad de 40 % o más y viento de 15 km/h o menos.
4. Falta confirmar que esa franja valga para fungicidas y no solo para biocontroladores.
5. Devolver una hora en hora de Perú o `None`, y mostrarla solo con «Proteja el cultivo».
6. Si el modelo cambia menos del 10 % de las mañanas frente al GFS, la línea se presenta como regla del SENASA, sin atribuírsela al modelo.

## Criterio de aceptación

```bash
python app/backend/test_rancha_indice.py
```

- Las pruebas incluyen un día con hora buena, uno con lluvia del GFS que da `None` y uno con viento fuerte que da `None`.
- La tarjeta muestra la línea solo con el mensaje «Proteja el cultivo».

## Depende de

- T13, T15 y T17.

## Fuentes

- `docs/equipo/04_producto_opciones.md`, opción C; en diciembre de 2025 el GFS da franja buena los 31 días en Huaraz (medición del equipo, 6-dic-2026, LISTA_CORTA.md).
