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
   ┌────────────┴─────────────┐
   ↓                          ↓
Tableau Desktop          API FastAPI (puerto 8000)
(dashboards)                   ↓
                             Redis (cache, TTL 60s)
                                ↓
                          Node/Express (puerto 4000)
                                ↓
                          React + Vite (puerto 5173)
                                ↓
                          Dashboard web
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
| 8 | Redis (cache en el endpoint /summary) | ✅ Completada |
| 9 | Backend Node/Express (consume la API FastAPI) | ✅ Completada |
| 10 | Frontend React (dashboard con KPIs y filtros) | 🔄 En curso |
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
│   └── main.py              # API REST (FastAPI) + cache Redis
├── backend-node/
│   ├── package.json
│   └── server.js            # Backend Node/Express, consume la API FastAPI
├── frontend-react/
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   └── src/
│       ├── main.jsx
│       ├── api.js           # Llamadas al backend Node
│       └── App.jsx          # Dashboard: KPIs, tabla, filtro por departamento
├── main.py                  # Orquestador del pipeline ETL completo
├── load_to_postgres.py      # Carga de datos procesados a PostgreSQL
├── diagnostico.py           # Diagnóstico rápido de calidad de datos
├── test_transform.py        # Prueba manual de extract+transform
└── requirements.txt
```

## Cómo ejecutarlo

Requiere 4 procesos corriendo a la vez, cada uno en su propia terminal (más adelante, en la Fase 12, se empaquetará todo con Docker Compose para simplificar esto).

### 1. Entorno Python

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Pipeline ETL y base de datos

```bash
python3 main.py
psql reporting_economico -f sql/schema.sql
python3 load_to_postgres.py
psql reporting_economico -f sql/views.sql
```

Requiere PostgreSQL local (`brew install postgresql@16`) y Redis local (`brew install redis`), ambos arrancados con `brew services start`.

### 3. API (terminal 1)

```bash
uvicorn api.main:app --reload
```
Documentación interactiva en `http://127.0.0.1:8000/docs`.

### 4. Backend Node (terminal 2)

```bash
cd backend-node
pnpm install
pnpm start
```
Escucha en `http://127.0.0.1:4000`.

### 5. Frontend React (terminal 3)

```bash
cd frontend-react
pnpm install
pnpm dev
```
Dashboard disponible en `http://127.0.0.1:5173`.

Este proyecto usa **pnpm** en vez de npm como gestor de paquetes de Node (más rápido, resolución de dependencias más estricta).

## Notas sobre los datos

Los CSV de origen se generaron sintéticamente e incluyen a propósito problemas de calidad reales: formatos de fecha mixtos, importes en distintas monedas/formatos, identificadores inconsistentes, valores nulos y duplicados — para practicar limpieza y validación de datos como en un caso real.