"""
load_to_postgres.py
Carga los CSV ya limpios y validados (data/processed/) a las tablas
de PostgreSQL creadas con sql/schema.sql.
Ejecutar: python3 load_to_postgres.py
"""
import pandas as pd
from sqlalchemy import create_engine

# Ajusta usuario si tu psql usa uno distinto al de tu usuario de Mac (por defecto no hace falta password en local)
ENGINE = create_engine("postgresql+psycopg2://localhost/reporting_economico")

PROCESSED_DIR = "data/processed"


def construir_dim_categoria():
    """Extrae categorias unicas de gastos + presupuestos para poblar dim_categoria."""
    gastos = pd.read_csv(f"{PROCESSED_DIR}/gastos.csv")
    presupuestos = pd.read_csv(f"{PROCESSED_DIR}/presupuestos.csv")
    categorias = pd.concat([gastos["categoria"], presupuestos["categoria_gasto"]]).dropna().unique()
    return pd.DataFrame({"nombre_categoria": sorted(categorias)})


def construir_dim_fecha():
    """Genera una fila por cada fecha distinta usada en gastos."""
    gastos = pd.read_csv(f"{PROCESSED_DIR}/gastos.csv", parse_dates=["fecha"])
    fechas = gastos["fecha"].dropna().unique()
    df = pd.DataFrame({"fecha": pd.to_datetime(fechas)})
    df["anio"] = df["fecha"].dt.year
    df["mes"] = df["fecha"].dt.month
    df["trimestre"] = df["fecha"].dt.quarter
    df["dia_semana"] = df["fecha"].dt.day_name()
    df["nombre_mes"] = df["fecha"].dt.month_name()
    return df.sort_values("fecha")


def main():
    print("Cargando dimensiones...")
    dim_proyecto = pd.read_csv(f"{PROCESSED_DIR}/proyectos.csv")
    dim_empleado = pd.read_csv(f"{PROCESSED_DIR}/empleados.csv")
    dim_proveedor = pd.read_csv(f"{PROCESSED_DIR}/proveedores.csv")
    dim_categoria = construir_dim_categoria()
    dim_fecha = construir_dim_fecha()

    dim_proyecto.to_sql("dim_proyecto", ENGINE, if_exists="append", index=False)
    dim_proveedor.to_sql("dim_proveedor", ENGINE, if_exists="append", index=False)
    dim_categoria.to_sql("dim_categoria", ENGINE, if_exists="append", index=False)
    dim_fecha.to_sql("dim_fecha", ENGINE, if_exists="append", index=False)
    dim_empleado.to_sql("dim_empleado", ENGINE, if_exists="append", index=False)
    print(f"  dim_proyecto: {len(dim_proyecto)} filas")
    print(f"  dim_proveedor: {len(dim_proveedor)} filas")
    print(f"  dim_categoria: {len(dim_categoria)} filas")
    print(f"  dim_fecha: {len(dim_fecha)} filas")
    print(f"  dim_empleado: {len(dim_empleado)} filas")

    print("Cargando hechos...")
    # Necesitamos el id_categoria real desde la BD para mapear el nombre -> id
    categorias_bd = pd.read_sql("SELECT id_categoria, nombre_categoria FROM dim_categoria", ENGINE)
    mapa_categoria = dict(zip(categorias_bd["nombre_categoria"], categorias_bd["id_categoria"]))

    gastos = pd.read_csv(f"{PROCESSED_DIR}/gastos.csv", parse_dates=["fecha"])
    gastos["id_categoria"] = gastos["categoria"].map(mapa_categoria)
    fact_gasto = gastos[["id_gasto", "id_proyecto", "proveedor", "id_categoria", "fecha", "importe", "descripcion"]].copy()
    # 'proveedor' en gastos.csv puede ser nombre o id_proveedor; para esta version simplificada
    # solo cargamos los que coinciden directamente con un id_proveedor valido, el resto queda NULL.
    proveedores_validos = set(dim_proveedor["id_proveedor"])
    fact_gasto["id_proveedor"] = fact_gasto["proveedor"].where(fact_gasto["proveedor"].isin(proveedores_validos))
    fact_gasto = fact_gasto.drop(columns="proveedor")
    fact_gasto.to_sql("fact_gasto", ENGINE, if_exists="append", index=False)
    print(f"  fact_gasto: {len(fact_gasto)} filas")

    presupuestos = pd.read_csv(f"{PROCESSED_DIR}/presupuestos.csv")
    presupuestos["id_categoria"] = presupuestos["categoria_gasto"].map(mapa_categoria)
    fact_presupuesto = presupuestos[["id_proyecto", "id_categoria", "anio", "importe_presupuestado"]].copy()
    fact_presupuesto.to_sql("fact_presupuesto", ENGINE, if_exists="append", index=False)
    print(f"  fact_presupuesto: {len(fact_presupuesto)} filas")

    empleados = pd.read_csv(f"{PROCESSED_DIR}/empleados.csv")
    fact_personal = empleados[empleados["id_proyecto_asignado"].notna()][
        ["id_empleado", "id_proyecto_asignado", "coste_mensual"]
    ].rename(columns={"id_proyecto_asignado": "id_proyecto"}).copy()
    fact_personal["anio"] = 2024
    fact_personal["mes"] = 1  # simplificado: un registro mensual de referencia por empleado
    fact_personal.to_sql("fact_personal", ENGINE, if_exists="append", index=False)
    print(f"  fact_personal: {len(fact_personal)} filas")

    print("Carga completada.")


if __name__ == "__main__":
    main()
