# PFO 2 — Sistema de Gestión de Tareas con API y Base de Datos

## Integrante
- Noelia Belén Santillán

## Objetivo
Desarrollar un sistema cliente-servidor con API REST utilizando Flask y persistencia en SQLite.

## Archivos del proyecto
- `servidor.py` → API Flask con endpoints `/registro`, `/login`, `/tareas`.
- `cliente.py` → Cliente de consola para interactuar con la API.
- `tareas.db` → Base de datos SQLite (se genera automáticamente).
- `docs/` → Capturas de pruebas y documentación para GitHub Pages.

## Requisitos
- Python 3.12
- pip
- Librerías necesarias:
  ```bash
  pip install flask requests
