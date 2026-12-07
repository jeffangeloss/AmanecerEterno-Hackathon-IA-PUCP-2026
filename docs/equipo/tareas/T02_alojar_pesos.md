# T02. Alojar los pesos y publicar el enlace

- Qué contiene: la ficha de la tarea T02, común a A y B, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Subir `models/final` (39 archivos, 652 196 616 bytes) a Google Drive, a un Release o a Hugging Face, con acceso para cualquiera con el enlace.
- Agregar un script que baje los archivos y compare cada MD5 con `models/final/manifest.json`.

## Por qué importa

- La plantilla pide los pesos en `models/` o su enlace en el README si pasan de 100 MB (`README.md`, sección 4).
- Sin los pesos nadie fuera del equipo corre el modelo, y caen reproducibilidad y uso del modelo.

## Archivos que toca

- `models/final/*`, `models/README.md`, `README.md` y un script nuevo, por ejemplo `models/descargar_pesos.py` (nombre propuesto).

## Pasos

1. Decidir el destino con el integrante dueño del repositorio. Cada archivo pesa menos de 100 MB; el mayor, `mos_global_W2.npy`, pesa 46 MB (`models/final/manifest.json`).
2. Subir la carpeta y copiar el enlace público.
3. Escribir el script, que baja los 39 archivos a una carpeta y compara el MD5 de cada uno con `manifest.json`.
4. Poner el enlace y el comando en `README.md` y en `models/README.md`.
5. Probar en una carpeta vacía, fuera de la copia de trabajo.

## Criterio de aceptación

```bash
python models/descargar_pesos.py --destino pesos_prueba
python -c "from amanecer.final import Pronosticador; Pronosticador('pesos_prueba', device='cpu'); print('carga OK')"
```

- El script informa 39 de 39 MD5 iguales y el segundo comando imprime «carga OK».
- `grep -n "drive.google\|huggingface\|releases" README.md` muestra el enlace.

## Depende de

- La decisión del destino y T07, si `estaticos.npz` no puede publicarse.

## Fuentes

- `models/final/manifest.json`; `models/final/README.md`; `README.md`, sección 4.
