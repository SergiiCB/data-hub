# Reporting Económico — Proyecto de práctica

Proyecto de simulación de un sistema de gestión económica de proyectos (presupuestos, gastos, empleados, proveedores), construido como preparación práctica para un puesto de Técnico de Reporting Económico y Análisis de Datos.

Todo el proyecto está pensado para ejecutarse **100% local y gratis**, sin servicios de pago.

## Arquitectura

```
CSV (ERP / RRHH / Excel / API simulados)
        ↓
   Python ETL (extract → transform → validate → load)
        ↓
     PostgreSQL (modelo estrella: dimensiones + hechos)
        ↓
   ┌────────────┴────────────┐
   ↓                         ↓
Tableau/Power BI         API (FastAPI)
(dashboards)              ↓
                        Redis (caché) — pendiente
                          ↓
                        Node.js — pendiente
                          ↓
                        React — pendiente
```

## Estado del proyecto

| Fase | Contenido | Estado |
|---|---|---|
| 0 | Arquitectura conceptual | ✅ Completada |
| 1 | Datos de origen (5 CSV con problemas de calidad simulados) | ✅ Completada |
| 2 | Pipeline ETL en Python (extract/transform/validate/load) | ✅ Completada |
| 3 | PostgreSQL local, modelo estrella | ✅ Completada |
| 4 | Consultas SQL de KPIs económicos | ✅ Completada |
| 5 | Vistas SQL de reporting | ✅ Completada |
| 6 | Dashboard en Tableau Desktop | 🔄 En curso |
| 7 | API REST con FastAPI | ✅ Completada |
| 8 | Redis (caché) | ⏳ Pendiente |
| 9 | Node.js | ⏳ Pendiente |
| 10 | React | ⏳ Pendiente |
| 11 | Integración completa | ⏳ Pendiente |
| 12 | Docker | ⏳ Pendiente |
| 13 | Equivalencias en Azure | ⏳ Pendiente |
| 14 | Data Spaces | ⏳ Pendiente |
| 15 | Seguridad | ⏳ Pendiente |
| 16 | Revisión final | ⏳ Pendiente |

## Estructura del repositorio

```
data-hub/
├── data/                    # CSV de origen (ERP, RRHH, Excel, API simulados)
├── src/
│   ├── extract/             # Lectura cruda de los CSV
│   ├── transform/           # Limpieza y normalización
│   ├── validate/            # Reglas de negocio e integridad referencial
│   └── load/                # Guardado de datos limpios/validados
├── sql/
│   ├── schema.sql           # DDL: dimensiones y hechos (modelo estrella)
│   ├── kpis.sql             # Consultas de KPIs económicos
│   └── views.sql            # Vistas de reporting reutilizables
├── api/
│   └── main.py              # API REST (FastAPI) sobre PostgreSQL
├── main.py                  # Orquestador del pipeline ETL completo
├── load_to_postgres.py      # Carga de datos procesados a PostgreSQL
├── diagnostico.py           # Diagnóstico rápido de calidad de datos
├── test_transform.py        # Prueba manual de extract+transform
└── requirements.txt
```

## Cómo ejecutarlo

### 1. Entorno Python

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Pipeline ETL

```bash
python3 main.py
```

Lee los CSV de `data/`, los limpia, valida reglas de negocio, y deja el resultado en `data/processed/` (datos válidos) y `logs/errores_validacion/` (filas que no pasaron validación).

### 3. Base de datos PostgreSQL

Requiere PostgreSQL instalado localmente (`brew install postgresql@16` en Mac) y la base de datos `reporting_economico` creada:

```bash
psql reporting_economico -f sql/schema.sql
python3 load_to_postgres.py
psql reporting_economico -f sql/views.sql
```

### 4. API REST

```bash
uvicorn api.main:app --reload
```

Documentación interactiva en `http://127.0.0.1:8000/docs`. Endpoints disponibles:

- `GET /projects` — lista todos los proyectos
- `GET /projects/{id}` — detalle de un proyecto
- `GET /projects/{id}/expenses` — gastos de un proyecto
- `GET /projects/{id}/budget` — presupuesto de un proyecto
- `GET /projects/{id}/summary` — resumen de ejecución presupuestaria

## Notas sobre los datos

Los CSV de origen se generaron sintéticamente (`generate_data.py`, no incluido en producción) e incluyen a propósito problemas de calidad reales: formatos de fecha mixtos, importes en distintas monedas/formatos, identificadores inconsistentes, valores nulos y duplicados — para practicar limpieza y validación de datos como en un caso real.
