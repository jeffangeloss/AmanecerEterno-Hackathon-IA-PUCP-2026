# T06. Probar la instalación limpia en CPU

- Qué contiene: la ficha de la tarea T06, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Comprobar que `requirements.txt` instala en un entorno nuevo y que el modelo corre solo con CPU.

## Por qué importa

- La persona del jurado quizá no tenga GPU. Mueve reproducibilidad (10 puntos) y el uso del modelo y funcionamiento (15 puntos).
- La instalación limpia en CPU no está probada.

## Archivos que toca

- `requirements.txt` y la sección de instalación de `README.md`.

## Pasos

1. Crear un entorno nuevo en una laptop sin GPU e instalar las dependencias.
2. Bajar los pesos con el script de T02.
3. Correr 48 h con el GFS de hoy en CPU y anotar tiempo y memoria.
4. Si torch baja la versión con CUDA y pesa demasiado, probar el índice de paquetes de CPU de PyTorch y anotarlo en el README.

```bash
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python app/backend/ejemplo_producto.py --horas 48 --device cpu
```

## Criterio de aceptación

- Los comandos terminan sin error en una máquina sin GPU y crean `app/backend/salidas/alerta_heladas.png`.
- El README anota el tiempo y la memoria medidos, con el procesador.
- Referencia del equipo en una CPU de escritorio de 20 hilos. Cargar el modelo tarda 1,6 s, 48 h tardan 44 s y 7 días unos 150 s, con 2,1 GB de memoria (medición del equipo, 6-dic-2026, bench_cpu.log).

## Depende de

- T02 (pesos alojados).

## Fuentes

- `requirements.txt`; `README.md`, sección 2; `app/backend/ejemplo_producto.py`.
