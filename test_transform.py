import sys
sys.path.insert(0, "src")
from extract.extract import extraer_todas_las_fuentes
from transform.transform import transformar_todas_las_fuentes

crudos = extraer_todas_las_fuentes()
limpios = transformar_todas_las_fuentes(crudos)

print("\n--- gastos ANTES ---")
print(crudos["gastos"][["id_proyecto", "fecha", "categoria", "importe"]].head(8))

print("\n--- gastos DESPUÉS ---")
print(limpios["gastos"][["id_proyecto", "fecha", "categoria", "importe"]].head(8))

print("\n--- tipos finales gastos ---")
print(limpios["gastos"].dtypes)

print(f"\nDuplicados gastos tras limpieza: {limpios['gastos'].duplicated().sum()}")
print(f"IDs de proyecto únicos en gastos: {sorted(limpios['gastos']['id_proyecto'].unique())}")
print(f"IDs de proyecto únicos en proyectos: {sorted(limpios['proyectos']['id_proyecto'].unique())}")
