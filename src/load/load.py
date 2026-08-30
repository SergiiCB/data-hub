"""
load.py
Deja los datos listos para su carga final en PostgreSQL (Fase 3).
Por ahora: guarda los datos validos en data/processed/ y los invalidos
en logs/validation_errors/ como informe.
"""
import os
import pandas as pd
import logging

logger = logging.getLogger(__name__)

PROCESSED_DIR = "data/processed"
ERRORES_DIR = "logs/validation_errors"


def guardar_resultados(resultados: dict[str, dict[str, pd.DataFrame]]) -> None:
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    os.makedirs(ERRORES_DIR, exist_ok=True)

    for nombre_tabla, partes in resultados.items():
        validos = partes["validos"]
        invalidos = partes["invalidos"]

        ruta_validos = f"{PROCESSED_DIR}/{nombre_tabla}.csv"
        validos.to_csv(ruta_validos, index=False)
        logger.info(f"Guardado {ruta_validos}: {len(validos)} filas")

        if len(invalidos) > 0:
            ruta_invalidos = f"{ERRORES_DIR}/{nombre_tabla}_errores.csv"
            invalidos.to_csv(ruta_invalidos, index=False)
            logger.warning(f"Guardado {ruta_invalidos}: {len(invalidos)} filas con errores")
