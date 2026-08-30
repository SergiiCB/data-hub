"""
diagnostico.py
Diagnóstico rápido de los CSV de origen: tipos, nulos y duplicados.
No modifica nada, solo inspecciona.
"""
import pandas as pd

ARCHIVOS = ["proyectos", "presupuestos", "gastos", "empleados", "proveedores"]

for nombre in ARCHIVOS:
    df = pd.read_csv(f"data/{nombre}.csv")
    print(f"\n{'='*50}")
    print(f"  {nombre}.csv  ->  {df.shape[0]} filas, {df.shape[1]} columnas")
    print(f"{'='*50}")
    print(df.dtypes)
    print("\nNulos por columna:")
    print(df.isnull().sum())
    print(f"\nFilas duplicadas exactas: {df.duplicated().sum()}")
