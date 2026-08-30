"""
api/main.py
API REST minima sobre PostgreSQL usando FastAPI.
Ejecutar con: uvicorn api.main:app --reload
Documentacion automatica en: http://127.0.0.1:8000/docs
"""
from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, text
import pandas as pd

app = FastAPI(title="API Reporting Economico")

ENGINE = create_engine("postgresql+psycopg2://localhost/reporting_economico")


def query_df(sql: str, params: dict = None) -> pd.DataFrame:
    """Ejecuta una consulta y la devuelve como DataFrame."""
    with ENGINE.connect() as conn:
        return pd.read_sql(text(sql), conn, params=params or {})


@app.get("/projects")
def listar_proyectos():
    """Devuelve todos los proyectos."""
    df = query_df("SELECT * FROM dim_proyecto ORDER BY id_proyecto")
    return df.to_dict(orient="records")


@app.get("/projects/{project_id}")
def obtener_proyecto(project_id: str):
    """Devuelve el detalle de un proyecto concreto."""
    df = query_df(
        "SELECT * FROM dim_proyecto WHERE id_proyecto = :pid",
        {"pid": project_id}
    )
    if df.empty:
        raise HTTPException(status_code=404, detail=f"Proyecto {project_id} no encontrado")
    return df.iloc[0].to_dict()


@app.get("/projects/{project_id}/expenses")
def obtener_gastos(project_id: str):
    """Devuelve todos los gastos de un proyecto."""
    df = query_df(
        "SELECT * FROM fact_gasto WHERE id_proyecto = :pid ORDER BY fecha",
        {"pid": project_id}
    )
    return df.to_dict(orient="records")


@app.get("/projects/{project_id}/budget")
def obtener_presupuesto(project_id: str):
    """Devuelve el presupuesto de un proyecto."""
    df = query_df(
        "SELECT * FROM fact_presupuesto WHERE id_proyecto = :pid",
        {"pid": project_id}
    )
    return df.to_dict(orient="records")


@app.get("/projects/{project_id}/summary")
def obtener_resumen(project_id: str):
    """Devuelve el resumen de ejecucion presupuestaria (usa la vista de la Fase 5)."""
    df = query_df(
        "SELECT * FROM v_ejecucion_presupuestaria WHERE id_proyecto = :pid",
        {"pid": project_id}
    )
    if df.empty:
        raise HTTPException(status_code=404, detail=f"Proyecto {project_id} no encontrado")
    return df.iloc[0].to_dict()
