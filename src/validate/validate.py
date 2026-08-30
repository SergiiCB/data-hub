"""
validate.py
Valida reglas de negocio sobre los datos ya limpios (Transform).
No modifica los datos: separa filas válidas de inválidas y genera un informe.
"""
import pandas as pd
import logging

logger = logging.getLogger(__name__)


def validar_gastos(gastos: pd.DataFrame, proyectos: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Devuelve (validos, invalidos). Reglas:
      - id_proyecto debe existir en proyectos
      - importe no nulo y > 0
      - fecha no nula
    """
    ids_proyecto_validos = set(proyectos["id_proyecto"])

    errores = []
    mask_proyecto_existe = gastos["id_proyecto"].isin(ids_proyecto_validos)
    mask_importe_valido = gastos["importe"].notna() & (gastos["importe"] > 0)
    mask_fecha_valida = gastos["fecha"].notna()

    gastos = gastos.copy()
    gastos["_error"] = ""
    gastos.loc[~mask_proyecto_existe, "_error"] += "id_proyecto no existe en proyectos; "
    gastos.loc[~mask_importe_valido, "_error"] += "importe invalido o negativo; "
    gastos.loc[~mask_fecha_valida, "_error"] += "fecha invalida; "

    validos = gastos[gastos["_error"] == ""].drop(columns="_error")
    invalidos = gastos[gastos["_error"] != ""]

    logger.info(f"Gastos: {len(validos)} validos, {len(invalidos)} invalidos")
    return validos, invalidos


def validar_presupuestos(presupuestos: pd.DataFrame, proyectos: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    ids_proyecto_validos = set(proyectos["id_proyecto"])

    presupuestos = presupuestos.copy()
    presupuestos["_error"] = ""
    mask_proyecto = presupuestos["id_proyecto"].isin(ids_proyecto_validos)
    mask_importe = presupuestos["importe_presupuestado"].notna() & (presupuestos["importe_presupuestado"] > 0)

    presupuestos.loc[~mask_proyecto, "_error"] += "id_proyecto no existe en proyectos; "
    presupuestos.loc[~mask_importe, "_error"] += "importe invalido; "

    validos = presupuestos[presupuestos["_error"] == ""].drop(columns="_error")
    invalidos = presupuestos[presupuestos["_error"] != ""]

    logger.info(f"Presupuestos: {len(validos)} validos, {len(invalidos)} invalidos")
    return validos, invalidos


def validar_empleados(empleados: pd.DataFrame, proyectos: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    ids_proyecto_validos = set(proyectos["id_proyecto"]) | {""}  # id_proyecto_asignado puede estar vacío

    empleados = empleados.copy()
    empleados["_error"] = ""
    mask_proyecto = empleados["id_proyecto_asignado"].fillna("").isin(ids_proyecto_validos)
    mask_coste = empleados["coste_mensual"].notna() & (empleados["coste_mensual"] > 0)

    empleados.loc[~mask_proyecto, "_error"] += "id_proyecto_asignado no existe; "
    empleados.loc[~mask_coste, "_error"] += "coste_mensual invalido; "

    validos = empleados[empleados["_error"] == ""].drop(columns="_error")
    invalidos = empleados[empleados["_error"] != ""]

    logger.info(f"Empleados: {len(validos)} validos, {len(invalidos)} invalidos")
    return validos, invalidos


def validar_todas_las_fuentes(datos: dict[str, pd.DataFrame]) -> dict[str, dict[str, pd.DataFrame]]:
    """Devuelve, por tabla, {'validos': df, 'invalidos': df}. proyectos y proveedores pasan directos."""
    gastos_v, gastos_i = validar_gastos(datos["gastos"], datos["proyectos"])
    presup_v, presup_i = validar_presupuestos(datos["presupuestos"], datos["proyectos"])
    emp_v, emp_i = validar_empleados(datos["empleados"], datos["proyectos"])

    return {
        "proyectos": {"validos": datos["proyectos"], "invalidos": datos["proyectos"].iloc[0:0]},
        "proveedores": {"validos": datos["proveedores"], "invalidos": datos["proveedores"].iloc[0:0]},
        "presupuestos": {"validos": presup_v, "invalidos": presup_i},
        "gastos": {"validos": gastos_v, "invalidos": gastos_i},
        "empleados": {"validos": emp_v, "invalidos": emp_i},
    }
