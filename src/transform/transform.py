"""
transform.py
Limpieza y normalización de cada tabla: nombres de columna, tipos,
formatos de fecha/importe, identificadores, texto.
"""
import pandas as pd
import re
import logging

logger = logging.getLogger(__name__)


# ---------- utilidades de limpieza reutilizables ----------

def normalizar_id_proyecto(valor: str) -> str:
    """Unifica formatos: 'p003', ' P003 ', 'PROY-003' -> 'P003'"""
    if pd.isna(valor):
        return valor
    v = str(valor).strip().upper()
    v = v.replace("PROY-", "P")
    return v


def normalizar_texto(valor: str) -> str:
    """Quita espacios extra y unifica capitalización básica."""
    if pd.isna(valor):
        return valor
    return str(valor).strip().capitalize()


def normalizar_importe(valor: str) -> float:
    """
    Convierte importes en distintos formatos a float:
    '1.234,56 €' -> 1234.56
    '$1,234.56'  -> 1234.56
    '1234.56'    -> 1234.56
    """
    if pd.isna(valor):
        return None
    v = str(valor).strip()
    v = re.sub(r"[€$]", "", v).strip()

    if "," in v and "." in v:
        # formato europeo: punto de miles, coma decimal -> "1.234,56"
        if v.rfind(",") > v.rfind("."):
            v = v.replace(".", "").replace(",", ".")
        else:
            # formato US: coma de miles, punto decimal -> "1,234.56"
            v = v.replace(",", "")
    elif "," in v:
        # solo coma: asumimos decimal europeo "1234,56"
        v = v.replace(",", ".")

    try:
        return round(float(v), 2)
    except ValueError:
        logger.warning(f"No se pudo convertir importe: '{valor}'")
        return None


def normalizar_fecha(valor: str) -> pd.Timestamp:
    """Intenta parsear fechas en varios formatos posibles."""
    if pd.isna(valor) or str(valor).strip() == "":
        return pd.NaT
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"):
        try:
            return pd.to_datetime(valor, format=fmt)
        except (ValueError, TypeError):
            continue
    return pd.NaT  # si ningún formato encaja


# ---------- transformación por tabla ----------

def transformar_proyectos(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["id_proyecto"] = df["id_proyecto"].apply(normalizar_id_proyecto)
    df["fecha_inicio"] = df["fecha_inicio"].apply(normalizar_fecha)
    df["fecha_fin"] = df["fecha_fin"].apply(normalizar_fecha)
    return df


def transformar_presupuestos(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # Renombramos columnas para que coincidan con el resto del sistema
    df = df.rename(columns={"Proyecto": "id_proyecto", "Anio": "anio"})
    df["id_proyecto"] = df["id_proyecto"].apply(normalizar_id_proyecto)
    df["categoria_gasto"] = df["categoria_gasto"].apply(normalizar_texto)
    df["importe_presupuestado"] = df["importe_presupuestado"].apply(normalizar_importe)
    df["anio"] = df["anio"].astype(int)
    return df


def transformar_gastos(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["id_proyecto"] = df["id_proyecto"].apply(normalizar_id_proyecto)
    df["categoria"] = df["categoria"].apply(normalizar_texto)
    df["fecha"] = df["fecha"].apply(normalizar_fecha)
    df["importe"] = df["importe"].apply(normalizar_importe)
    df["descripcion"] = df["descripcion"].fillna("Sin descripcion")
    df = df.drop_duplicates()
    return df


def transformar_empleados(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["nombre"] = df["nombre"].apply(normalizar_texto)
    df["departamento"] = df["departamento"].apply(normalizar_texto)
    df["id_proyecto_asignado"] = df["id_proyecto_asignado"].apply(normalizar_id_proyecto)
    df["coste_mensual"] = df["coste_mensual"].apply(normalizar_importe)
    df = df.drop_duplicates()
    return df


def transformar_proveedores(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["nombre"] = df["nombre"].apply(normalizar_texto)
    return df


def transformar_todas_las_fuentes(datos: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    return {
        "proyectos": transformar_proyectos(datos["proyectos"]),
        "presupuestos": transformar_presupuestos(datos["presupuestos"]),
        "gastos": transformar_gastos(datos["gastos"]),
        "empleados": transformar_empleados(datos["empleados"]),
        "proveedores": transformar_proveedores(datos["proveedores"]),
    }
