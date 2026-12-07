# T05. Cuadrar el cuaderno y probarlo en Kaggle o Colab

- Qué contiene: la ficha de la tarea T05, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- `train/submission_notebook.ipynb` describe bien su modo por defecto y corre en Kaggle o Colab con los datos oficiales.

## Por qué importa

- La plantilla exige este cuaderno, con semillas fijas, rutas relativas y salidas guardadas, y que corra en Kaggle o Colab (`README.md`, sección 4).
- Mueve reproducibilidad (10 puntos). La organización puede pedir reproducir el envío.

## Archivos que toca

- `train/submission_notebook.ipynb` y `train/referencia_envio_final.zip`.

## Pasos

1. Corregir el texto de la celda 0. Hoy dice que el modo por defecto es `pesos`, pero el código usa `completo`, que es lo decidido el 5-dic.
2. Agregar una celda que clone el repositorio público y baje los pesos con el script de T02, para Kaggle o Colab.
3. Esperar la decisión de T01 y T07 sobre `train/referencia_envio_final.zip`, que el modo `pesos` usa para comparar. El `.gitignore` lo deja fuera por la regla 7c de las Bases (p. 6).
4. Correr el modo `pesos` en Kaggle o Colab con los datos oficiales. Correr ahí el modo `completo` no está verificado.
5. Mantener las salidas guardadas de la corrida completa.

## Criterio de aceptación

```bash
AMANECER_MODO=pesos jupyter nbconvert --to notebook --execute train/submission_notebook.ipynb --ExecutePreprocessor.timeout=-1 --output prueba_pesos.ipynb
```

- La salida termina con «OK: el modo pesos reproduce el envio final».
- Hay un enlace a una corrida guardada en Kaggle o Colab, con la celda de clonado, que termina con esa misma línea. La corrida local no basta para el objetivo.
- El texto de la celda 0 dice que el modo por defecto es `completo`.

## Depende de

- T01 (repositorio subido) y T02 (pesos alojados).

## Fuentes

- `train/submission_notebook.ipynb`, celdas 0, 2 y 18; `README.md`, sección 4.
- Modo `pesos` en unos 30 s y modo `completo` en 89,2 min en una GPU (medición del equipo, 5-dic-2026, notebook_pesos.log y notebook_completo.log).
