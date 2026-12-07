# app/frontend/

Interfaz del producto. Lee `public/data/pronostico.json`, que genera el backend:

```bash
python app/backend/generar_pronostico.py
```

El JSON trae `times_utc`, `times_lima`, `lats`, `lons`, `dem` y, por hora, `RH`, `T` (K), `T_C` (°C), `U`, `V` con forma `[hora][fila][columna]` (fila 0 = sur, columna 0 = oeste), redondeados a 1 decimal.

Framework por decidir.
