"""
extract.py
Lectura "tal cual" de los CSV de origen. No limpia nada aquí a propósito:
Extract solo trae los datos crudos, Transform los limpia.
"""
import pandas as pd
import logging

logger = logging.getLogger(__name__)

DATA_DIR = "./data"


def extraer_csv(nombre_archivo: str) -> pd.DataFrame:
    """Lee un CSV del directorio de datos y devuelve un DataFrame sin modificar."""
    ruta = f"{DATA_DIR}/{nombre_archivo}"
    df = pd.read_csv(ruta, dtype=str)  # todo como texto: decidimos los tipos en Transform, no aquí
    logger.info(f"Extraído {nombre_archivo}: {df.shape[0]} filas, {df.shape[1]} columnas")
    return df


def extraer_todas_las_fuentes() -> dict[str, pd.DataFrame]:
    """Extrae las 5 fuentes y las devuelve en un diccionario."""
    return {
        "proyectos": extraer_csv("proyectos.csv"),
        "presupuestos": extraer_csv("presupuestos.csv"),
        "gastos": extraer_csv("gastos.csv"),
        "empleados": extraer_csv("empleados.csv"),
        "proveedores": extraer_csv("proveedores.csv"),
    }
