# T21. Parte para WhatsApp y audio

- Qué contiene: la ficha de la tarea T21, para la opción A, con pasos y criterio de aceptación.
- Cuándo leerlo: al tomar esta tarea o al revisar si está terminada.
- Actualizado: 6-dic-2026

## Objetivo

- Cada caserío con aviso trae un texto corto y un enlace `wa.me` que abre WhatsApp con ese texto. El audio en castellano es opcional.

## Por qué importa

- Llega al usuario por el canal que ya usa. Mueve valor al usuario (20 puntos) y se ve bien en el video.

## Archivos que toca

- `app/backend/rancha.py` (campo `parte_texto`), `app/frontend/` (botón) y, si hay audio, `app/frontend/public/data/audio/`.

## Pasos

1. Armar el texto con el caserío, la fecha en hora de Perú, el mensaje del piso de seguridad y la mañana sugerida.
2. Cerrar el texto remitiendo a la etiqueta del producto y al SENASA, sin dosis ni marcas.
3. Construir el enlace `https://wa.me/?text=` con el texto codificado.
4. Si hay tiempo, generar un audio de unos 60 s con un motor de voz que corra sin internet. Una candidata es Piper con una voz en castellano, cuya calidad nadie escuchó todavía.
5. No hacer versión en quechua sin un hablante de Huaylas que la valide, y nunca con un modelo de lenguaje.

## Criterio de aceptación

- Cada caserío con «Proteja el cultivo» o «Revise el cultivo en los próximos 3 días» tiene `parte_texto` no vacío.
- El botón abre WhatsApp con el texto completo en un teléfono.
- Si hay audio, cada archivo dura unos 60 s y se descarga desde la tarjeta.

```bash
python -c "import json; d=json.load(open('app/frontend/public/data/rancha.json')); print([c['nombre'] for c in d['caserios'] if c['lo_marca']!='ninguno' and not c.get('parte_texto')])"
```

- Imprime una lista vacía.

## Depende de

- T15 y T16.

## Fuentes

- `docs/equipo/05_diseno_opcion_a.md`, secciones «Piso de seguridad» y «Fuera del MVP».
