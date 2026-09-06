"""
api/main.py
API REST sobre PostgreSQL usando FastAPI, con cache en Redis
para el endpoint /summary (el mas costoso, por sus JOIN/agregaciones).
Ejecutar con: uvicorn api.main:app --reload
Documentacion automatica en: http://127.0.0.1:8000/docs
"""
import json
import logging
from fastapi import FastAPI, HTTPException
from sqlalchemy import create_engine, text
import pandas as pd
import redis

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api")

app = FastAPI(title="API Reporting Economico")

ENGINE = create_engine("postgresql+psycopg2://localhost/reporting_economico")
CACHE = redis.Redis(host="localhost", port=6379, db=0, decode_responses=True)

TTL_SEGUNDOS = 60  # tiempo que vive un resumen en cache antes de refrescarse


def query_df(sql: str, params: dict = None) -> pd.DataFrame:
    with ENGINE.connect() as conn:
        return pd.read_sql(text(sql), conn, params=params or {})


@app.get("/projects")
def listar_proyectos():
    df = query_df("SELECT * FROM dim_proyecto ORDER BY id_proyecto")
    return df.to_dict(orient="records")


@app.get("/projects/{project_id}")
def obtener_proyecto(project_id: str):
    df = query_df("SELECT * FROM dim_proyecto WHERE id_proyecto = :pid", {"pid": project_id})
    if df.empty:
        raise HTTPException(status_code=404, detail=f"Proyecto {project_id} no encontrado")
    return df.iloc[0].to_dict()


@app.get("/projects/{project_id}/expenses")
def obtener_gastos(project_id: str):
    df = query_df("SELECT * FROM fact_gasto WHERE id_proyecto = :pid ORDER BY fecha", {"pid": project_id})
    return df.to_dict(orient="records")


@app.get("/projects/{project_id}/budget")
def obtener_presupuesto(project_id: str):
    df = query_df("SELECT * FROM fact_presupuesto WHERE id_proyecto = :pid", {"pid": project_id})
    return df.to_dict(orient="records")


@app.get("/projects/{project_id}/summary")
def obtener_resumen(project_id: str):
    """
    Resumen de ejecucion presupuestaria, con cache en Redis.
    1. Busca en Redis (clave 'summary:{project_id}').
    2. Si esta (HIT), devuelve directo, sin tocar PostgreSQL.
    3. Si no esta (MISS), consulta PostgreSQL, guarda en Redis con TTL, y devuelve.
    """
    clave_cache = f"summary:{project_id}"

    en_cache = CACHE.get(clave_cache)
    if en_cache is not None:
        logger.info(f"Redis HIT para {clave_cache}")
        resultado = json.loads(en_cache)
        resultado["_origen"] = "cache"
        return resultado

    logger.info(f"Redis MISS para {clave_cache} -> consultando PostgreSQL")
    df = query_df(
        "SELECT * FROM v_ejecucion_presupuestaria WHERE id_proyecto = :pid",
        {"pid": project_id}
    )
    if df.empty:
        raise HTTPException(status_code=404, detail=f"Proyecto {project_id} no encontrado")

    resultado = df.iloc[0].to_dict()
    CACHE.setex(clave_cache, TTL_SEGUNDOS, json.dumps(resultado, default=str))

    resultado["_origen"] = "postgresql"
    return resultado
