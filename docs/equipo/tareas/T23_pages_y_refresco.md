# T23. Publicar en GitHub Pages y refrescar los datos

- Qué contiene: la ficha de la tarea T23, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- GitHub Pages publica `app/frontend/` con una corrida de menos de 24 h antes del video y antes de la final del 12-dic.

## Por qué importa

- El jurado abre un enlace sin instalar nada. Mueve uso del modelo y funcionamiento (15 puntos) y protege la demo en vivo si falla internet.

## Archivos que toca

- `app/frontend/public/data/rancha.json`, la configuración de Pages y, si hace falta, `.github/workflows/pages.yml` (nombre propuesto).

## Pasos

1. Pedir al integrante dueño del repositorio que active Pages después de volverlo público, porque Pages no funciona en un repositorio privado con la cuenta gratuita (`docs/equipo/10_decisiones.md`).
2. Pages sirve la raíz o `docs/`. Servir `docs/` publicaría la memoria del equipo, así que conviene una acción de GitHub que publique solo `app/frontend/`. No está verificado.
3. Correr `python app/backend/rancha.py` con el GFS vigente en una máquina con los pesos.
4. Hacer commit y push del nuevo `rancha.json`.
5. Repetir antes de grabar el video y la mañana del 12-dic.

## Criterio de aceptación

```bash
curl -s https://<dueño>.github.io/<repositorio>/public/data/rancha.json | python -c "import json,sys; print(json.load(sys.stdin)['meta']['generado_utc'])"
```

- La URL de Pages abre la página sin instalar nada.
- La hora de generación tiene menos de 24 h.

## Depende de

- T01, T16 y T19, y el permiso del dueño del repositorio.

## Fuentes

- `docs/equipo/05_diseno_opcion_a.md`, sección «Arquitectura».
